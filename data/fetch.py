"""DRAFT - educational analysis, not advice.

Download every raw input into data/raw/ and log url, UTC retrieval time,
size and SHA-256 in data/manifest.csv. Raw files are not committed (some are
hundreds of MB); the manifest is, so a rerun can be checked against it.

Usage: python -m data.fetch [--only bis,imf,fred,wb]
"""

import argparse
import csv
import hashlib
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from data.universe import rows

RAW = Path(__file__).parent / "raw"
MANIFEST = Path(__file__).parent / "manifest.csv"
START = "1990"
IMF = "https://api.imf.org/external/sdmx/2.1/data"
IMF_CSV = {"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}
EURO_AREA_IMF = "G163"

BIS_FLOWS = ["WS_XRU", "WS_CBPOL", "WS_LONG_CPI"]

WEO_INDICATORS = ["NGDP_RPCH", "NGDPD", "PPPPC", "PCPIPCH", "BCA_NGDPD", "LP",
                  "GGXWDG_NGDP", "LUR"]

# FRED series -> quote convention (H.10 noon buying rates in New York).
FRED_FX = {
    "DEXBZUS": "FC_PER_USD", "DEXSFUS": "FC_PER_USD", "DEXCAUS": "FC_PER_USD",
    "DEXJPUS": "FC_PER_USD", "DEXSZUS": "FC_PER_USD", "DEXSDUS": "FC_PER_USD",
    "DEXNOUS": "FC_PER_USD", "DEXKOUS": "FC_PER_USD", "DEXMXUS": "FC_PER_USD",
    "DEXINUS": "FC_PER_USD", "DEXTHUS": "FC_PER_USD",
    "DEXUSEU": "USD_PER_FC", "DEXUSUK": "USD_PER_FC", "DEXUSAL": "USD_PER_FC",
    "DEXUSNZ": "USD_PER_FC",
}
FRED_FX_CCY = {
    "DEXBZUS": "BRL", "DEXSFUS": "ZAR", "DEXCAUS": "CAD", "DEXJPUS": "JPY",
    "DEXSZUS": "CHF", "DEXSDUS": "SEK", "DEXNOUS": "NOK", "DEXKOUS": "KRW",
    "DEXMXUS": "MXN", "DEXINUS": "INR", "DEXTHUS": "THB", "DEXUSEU": "EUR",
    "DEXUSUK": "GBP", "DEXUSAL": "AUD", "DEXUSNZ": "NZD",
}
# USD rates and prices. DTB3/TB3MS are on a discount basis, not money-market yield.
# IR3TIB01GBM156N: OECD 3m GBP interbank, fallback because IMF MFS_IR has no GBR rows.
FRED_OTHER = ["DTB3", "TB3MS", "FEDFUNDS", "CPIAUCSL", "IR3TIB01GBM156N"]

WB_URLS = {
    # WDI bulk also carries the Worldwide Governance Indicators (GOV_WGI_*).
    "WDI_CSV.zip": "https://databank.worldbank.org/data/download/WDI_CSV.zip",
}


def _get(url, headers=None, tries=3):
    for i in range(tries):
        try:
            r = requests.get(url, headers=headers, timeout=300)
            r.raise_for_status()
            return r.content
        except requests.RequestException:
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def save(url, rel, headers=None):
    """Download url to data/raw/rel and append a manifest row."""
    body = _get(url, headers)
    path = RAW / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)
    row = {"file": rel, "url": url,
           "retrieved_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}
    _manifest_upsert(row)
    print(f"{rel}: {len(body):,} bytes")


def _manifest_upsert(row):
    old = []
    if MANIFEST.exists():
        with MANIFEST.open(newline="") as f:
            old = [r for r in csv.DictReader(_data_lines(f)) if r["file"] != row["file"]]
    with MANIFEST.open("w", newline="") as f:
        f.write("# DRAFT - educational analysis, not advice.\n")
        w = csv.DictWriter(f, fieldnames=list(row))
        w.writeheader()
        w.writerows(sorted(old + [row], key=lambda r: r["file"]))


def _data_lines(f):
    return (line for line in f if not line.startswith("#"))


def fetch_bis():
    for flow in BIS_FLOWS:
        save(f"https://data.bis.org/static/bulk/{flow}_csv_flat.zip", f"bis/{flow}.zip")


def fetch_imf():
    iso3 = [r["iso3"] for r in rows()] + [EURO_AREA_IMF]
    keys = "+".join(iso3)
    save(f"{IMF}/IMF.RES,WEO/{keys}.{'+'.join(WEO_INDICATORS)}.A?startPeriod={START}",
         "imf/weo_latest.csv", IMF_CSV)
    save(f"{IMF}/IMF.RES,CTOT/{keys}.CEMPI_CTOTXM_GDP.R_RW_IX.M?startPeriod={START}",
         "imf/ctot.csv", IMF_CSV)
    # one call per country keeps responses small and failures local
    for c in iso3:
        save(f"{IMF}/IMF.STA,MFS_IR/{c}..M?startPeriod={START}", f"imf/mfs_ir/{c}.csv", IMF_CSV)
    # monthly CPI from IMF for areas BIS does not cover (checked in coverage)
    save(f"{IMF}/IMF.STA,CPI/VNM+PER+PHL+COL.CPI._T.IX.M?startPeriod={START}",
         "imf/cpi_fallback.csv", IMF_CSV)


def fetch_fred():
    for s in list(FRED_FX) + FRED_OTHER:
        save(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}", f"fred/{s}.csv")


def fetch_wb():
    for name, url in WB_URLS.items():
        save(url, f"worldbank/{name}")


SOURCES = {"bis": fetch_bis, "imf": fetch_imf, "fred": fetch_fred, "wb": fetch_wb}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=",".join(SOURCES))
    for name in ap.parse_args().only.split(","):
        SOURCES[name]()
