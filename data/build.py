"""DRAFT - educational analysis, not advice.

Turn data/raw/ into tidy CSVs in data/processed/. Every row keeps
its source; nothing is interpolated or filled here (gaps stay NaN/absent and
are reported by data.coverage).

Conventions
- Dates: monthly data are stamped at the calendar month end (the date the value
  is complete), not the release date. Release lags are in data/sources.csv and
  are applied in Phase 3, not here.
- FX: every rate is foreign currency per 1 USD (fx.convention.FC_PER_USD).

Usage: python -m data.build
"""

import zipfile
from pathlib import Path

import pandas as pd

from data.fetch import EURO_AREA_IMF, FRED_FX, FRED_FX_CCY, RAW
from data.universe import rows
from fx.convention import to_fc_per_usd

OUT = Path(__file__).parent / "processed"
HEADER = "# DRAFT - educational analysis, not advice.\n"
START = "1990-01-01"

WDI_CODES = {
    "NE.CON.PRVT.CD": "household_consumption_usd",
    "NY.GDP.MKTP.CD": "gdp_usd",
    "NY.GDP.PCAP.PP.CD": "gdp_pc_ppp",
    "SP.POP.TOTL": "population",
    "SP.URB.TOTL.IN.ZS": "urban_pct",
    "SI.DST.10TH.10": "top10_income_share",
    "SI.DST.05TH.20": "top20_income_share",
    "SI.POV.GINI": "gini",
    "NE.TRD.GNFS.ZS": "trade_pct_gdp",
    "TT.PRI.MRCH.XD.WD": "terms_of_trade_idx",
    "IT.NET.USER.ZS": "internet_users_pct",
    "GOV_WGI_RQ_EST": "wgi_regulatory_quality",
    "GOV_WGI_RL_EST": "wgi_rule_of_law",
    "GOV_WGI_PV_EST": "wgi_political_stability",
    "GOV_WGI_GE_EST": "wgi_gov_effectiveness",
    "GOV_WGI_CC_EST": "wgi_control_corruption",
}


def write(df, name):
    OUT.mkdir(exist_ok=True)
    with (OUT / name).open("w", newline="") as f:
        f.write(HEADER)
        df.to_csv(f, index=False, lineterminator="\n")
    print(f"{name}: {len(df):,} rows")


def month_end(s):
    """'2025-01' or '2025-M01' -> Timestamp at month end."""
    s = s.astype(str).str.replace("-M", "-", regex=False)
    return pd.to_datetime(s, format="%Y-%m") + pd.offsets.MonthEnd(0)


def _code(col):
    return col.astype(str).str.split(":").str[0]


def _bis(flow):
    z = zipfile.ZipFile(RAW / "bis" / f"{flow}.zip")
    df = pd.read_csv(z.open(z.namelist()[0]), low_memory=False)
    df.columns = [c.split(":")[0] for c in df.columns]
    return df


def build_fx():
    areas = {r["fx_area"]: r["ccy"] for r in rows()}
    d = _bis("WS_XRU")
    d = d[(_code(d.FREQ) == "M") & _code(d.REF_AREA).isin(areas)]
    d = d.assign(area=_code(d.REF_AREA), coll=_code(d.COLLECTION),
                 date=month_end(d.TIME_PERIOD), value=pd.to_numeric(d.OBS_VALUE, errors="coerce"))
    d = d[(d.date >= START) & d.value.notna()]
    out = (d.pivot_table(index=["date", "area"], columns="coll", values="value")
            .rename(columns={"E": "fc_per_usd_eop", "A": "fc_per_usd_avg"}).reset_index())
    out.insert(1, "ccy", out.area.map(areas))
    out["source"] = "BIS WS_XRU"
    write(out.sort_values(["ccy", "date"]), "fx_monthly.csv")


def build_fred_fx():
    frames = []
    for sid, quote in FRED_FX.items():
        d = pd.read_csv(RAW / "fred" / f"{sid}.csv", na_values=["."])
        d.columns = ["date", "raw"]
        d = d.dropna()
        d = d[d.raw > 0]
        d["fc_per_usd"] = to_fc_per_usd(d.raw, quote)
        frames.append(d.assign(ccy=FRED_FX_CCY[sid], series=sid, quote=quote))
    out = pd.concat(frames)
    out = out[out.date >= START][["date", "ccy", "series", "quote", "raw", "fc_per_usd"]]
    write(out, "fred_fx_daily.csv")


def build_policy_rates():
    areas = {r["fx_area"] for r in rows()} | {"US"}
    d = _bis("WS_CBPOL")
    d = d[(_code(d.FREQ) == "M") & _code(d.REF_AREA).isin(areas)]
    out = pd.DataFrame({"date": month_end(d.TIME_PERIOD), "area": _code(d.REF_AREA),
                        "policy_rate": pd.to_numeric(d.OBS_VALUE, errors="coerce")})
    out = out[(out.date >= START) & out.policy_rate.notna()]
    out["source"] = "BIS WS_CBPOL"
    write(out.sort_values(["area", "date"]), "policy_rates.csv")


def build_cpi():
    areas = {r["fx_area"]: r["iso3"] for r in rows()} | {"US": "USA"}
    d = _bis("WS_LONG_CPI")
    d = d[(_code(d.FREQ) == "M") & (_code(d.UNIT_MEASURE) == "628") & _code(d.REF_AREA).isin(areas)]
    bis = pd.DataFrame({"date": month_end(d.TIME_PERIOD), "area": _code(d.REF_AREA),
                        "cpi_index": pd.to_numeric(d.OBS_VALUE, errors="coerce"),
                        "source": "BIS WS_LONG_CPI (2010=100)"})
    have = set(bis.dropna().area)
    # IMF fallback only for areas BIS lacks; never spliced onto a BIS series.
    imf = pd.read_csv(RAW / "imf" / "cpi_fallback.csv", low_memory=False)
    iso3_to_area = {v: k for k, v in areas.items()}
    imf = pd.DataFrame({"date": month_end(imf.TIME_PERIOD), "area": imf.COUNTRY.map(iso3_to_area),
                        "cpi_index": pd.to_numeric(imf.OBS_VALUE, errors="coerce"),
                        "source": "IMF CPI (_T, IX)"})
    imf = imf[~imf.area.isin(have)]
    out = pd.concat([bis, imf]).dropna(subset=["cpi_index"])
    write(out[out.date >= START].sort_values(["area", "date"]), "cpi.csv")


def build_short_rates():
    frames = []
    for c in [r["iso3"] for r in rows()] + [EURO_AREA_IMF]:
        d = pd.read_csv(RAW / "imf" / "mfs_ir" / f"{c}.csv", low_memory=False)
        d = d.dropna(subset=["INDICATOR", "OBS_VALUE"])
        if d.empty:  # IMF returns a header-only file for GBR, IND, VNM
            continue
        # domestic-currency rates only (drop _FC_, _USD_, _EUR_ variants)
        d = d[~d.INDICATOR.str.contains("_FC_|_USD_|_EUR_")]
        frames.append(pd.DataFrame({"date": month_end(d.TIME_PERIOD), "iso3": c,
                                    "indicator": d.INDICATOR, "rate": d.OBS_VALUE,
                                    "source": "IMF MFS_IR"}))
    fred = {"TB3MS": ("USA", "UST_3M_DISCOUNT_BASIS"), "FEDFUNDS": ("USA", "FEDFUNDS"),
            "IR3TIB01GBM156N": ("GBR", "OECD_3M_INTERBANK")}
    for sid, (iso3, ind) in fred.items():
        d = pd.read_csv(RAW / "fred" / f"{sid}.csv", na_values=["."]).dropna()
        d.columns = ["date", "rate"]
        frames.append(pd.DataFrame({"date": pd.to_datetime(d.date) + pd.offsets.MonthEnd(0),
                                    "iso3": iso3, "indicator": ind, "rate": d.rate,
                                    "source": f"FRED {sid}"}))
    out = pd.concat(frames)
    write(out[out.date >= START].sort_values(["iso3", "indicator", "date"]), "short_rates.csv")


def build_ctot():
    d = pd.read_csv(RAW / "imf" / "ctot.csv", low_memory=False)
    out = pd.DataFrame({"date": month_end(d.TIME_PERIOD), "iso3": d.COUNTRY,
                        "ctot_index": d.OBS_VALUE,
                        "source": "IMF CTOT CEMPI_CTOTXM_GDP rolling weights"}).dropna()
    write(out.sort_values(["iso3", "date"]), "ctot.csv")


def build_weo():
    d = pd.read_csv(RAW / "imf" / "weo_latest.csv", low_memory=False)
    out = pd.DataFrame({"iso3": d.COUNTRY, "indicator": d.INDICATOR,
                        "year": d.TIME_PERIOD.astype(int), "value": d.OBS_VALUE,
                        "last_actual_year": pd.to_numeric(d.LATEST_ACTUAL_ANNUAL_DATA, errors="coerce"),
                        "vintage_published": d.PUBLICATION_DATE.str[:10]}).dropna(subset=["value"])
    out["is_forecast"] = out.year > out.last_actual_year
    write(out.sort_values(["iso3", "indicator", "year"]), "weo.csv")


def build_wdi():
    iso3 = {r["iso3"] for r in rows()} | {"USA"}
    z = zipfile.ZipFile(RAW / "worldbank" / "WDI_CSV.zip")
    d = pd.read_csv(z.open("WDICSV.csv"))
    d = d[d["Country Code"].isin(iso3) & d["Indicator Code"].isin(WDI_CODES)]
    years = [c for c in d.columns if c.isdigit() and int(c) >= 1990]
    out = d.melt(id_vars=["Country Code", "Indicator Code"], value_vars=years,
                 var_name="year", value_name="value").dropna()
    out = pd.DataFrame({"iso3": out["Country Code"], "indicator": out["Indicator Code"].map(WDI_CODES),
                        "wdi_code": out["Indicator Code"], "year": out.year.astype(int),
                        "value": out.value, "source": "World Bank WDI bulk"})
    write(out.sort_values(["iso3", "indicator", "year"]), "wdi.csv")


if __name__ == "__main__":
    for f in [build_fx, build_fred_fx, build_policy_rates, build_cpi, build_short_rates,
              build_ctot, build_weo, build_wdi]:
        f()
