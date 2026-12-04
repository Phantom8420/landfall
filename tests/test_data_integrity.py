"""DRAFT - educational analysis, not advice.

Checks on the processed data. The BIS-vs-FRED comparison is the
guard against inverted quotes: FRED quotes EUR, GBP, AUD, NZD as USD per unit,
BIS as units per USD, and after conversion they must agree.
"""

from pathlib import Path

import pandas as pd
import pytest

P = Path(__file__).parents[1] / "data" / "processed"
if not (P / "fx_monthly.csv").exists():
    pytest.skip("run data.fetch and data.build first", allow_module_level=True)


def read(name):
    return pd.read_csv(P / name, comment="#", parse_dates=["date"])


@pytest.fixture(scope="module")
def fx():
    return read("fx_monthly.csv")


@pytest.fixture(scope="module")
def fred():
    return read("fred_fx_daily.csv")


@pytest.mark.parametrize("ccy", ["BRL", "ZAR", "EUR", "GBP", "AUD", "NZD", "JPY", "MXN", "KRW"])
def test_bis_monthly_average_matches_fred_daily_mean(fx, fred, ccy):
    f = fred[fred.ccy == ccy].set_index("date").fc_per_usd.resample("ME").mean()
    b = fx[fx.ccy == ccy].set_index("date").fc_per_usd_avg
    j = pd.concat([b, f], axis=1, keys=["bis", "fred"]).dropna().loc["2000":]
    assert len(j) > 60
    rel = (j.bis / j.fred - 1).abs()
    # different fixing times (BIS uses ECB/central-bank refs, FRED NY noon): small gaps only
    assert rel.median() < 0.005, rel.describe()
    assert rel.quantile(0.99) < 0.03, rel.describe()


def test_rates_positive_and_plausible(fx):
    assert (fx[["fc_per_usd_eop", "fc_per_usd_avg"]].dropna() > 0).all().all()
    last = fx.dropna(subset=["fc_per_usd_eop"]).groupby("ccy").fc_per_usd_eop.last()
    # direction sanity: USD buys many IDR/VND/COP, less than one EUR/GBP
    assert last["IDR"] > 1000 and last["VND"] > 1000 and last["COP"] > 1000
    assert last["EUR"] < 1.5 and last["GBP"] < 1.5


def test_one_row_per_currency_month(fx):
    assert not fx.duplicated(["ccy", "date"]).any()


def test_month_end_stamps(fx):
    assert fx.date.dt.is_month_end.all()
