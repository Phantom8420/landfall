"""DRAFT - educational analysis, not advice.

Sign and direction tests for the quoting convention (the classic FX bug)."""

import numpy as np
import pandas as pd
import pytest

from fx.convention import (FC_PER_USD, USD_PER_FC, fc_log_return, fc_return,
                           to_fc_per_usd, usd_value)


def test_brl_depreciation_is_a_loss_for_usd_investor():
    # USD buys more BRL at the end: BRL weakened, holding BRL lost money.
    assert fc_return(5.0, 5.5) == pytest.approx(5.0 / 5.5 - 1)
    assert fc_return(5.0, 5.5) < 0


def test_appreciation_is_a_gain():
    assert fc_return(5.5, 5.0) > 0


def test_usd_per_fc_quote_is_inverted():
    # FRED DEXUSEU = 1.10 USD per EUR -> 0.909 EUR per USD
    assert to_fc_per_usd(1.10, USD_PER_FC) == pytest.approx(1 / 1.10)
    assert to_fc_per_usd(5.4, FC_PER_USD) == 5.4


def test_eur_strengthening_seen_through_both_quotes():
    # EUR goes 1.00 -> 1.10 USD per EUR: EUR appreciated 10 %.
    s0, s1 = to_fc_per_usd(1.00, USD_PER_FC), to_fc_per_usd(1.10, USD_PER_FC)
    assert fc_return(s0, s1) == pytest.approx(0.10)


def test_usd_value():
    assert usd_value(550.0, 5.5) == pytest.approx(100.0)


def test_log_return_matches_simple_and_adds_up():
    s = np.array([5.0, 5.3, 4.9])
    assert np.exp(fc_log_return(s[0], s[1])) - 1 == pytest.approx(fc_return(s[0], s[1]))
    assert fc_log_return(s[0], s[1]) + fc_log_return(s[1], s[2]) == pytest.approx(
        fc_log_return(s[0], s[2]))


def test_works_on_series():
    s = pd.Series([5.0, 5.5])
    r = fc_return(s.shift(1), s).dropna()
    assert r.iloc[0] == pytest.approx(5.0 / 5.5 - 1)


@pytest.mark.parametrize("bad", [0.0, -1.0])
def test_rejects_non_positive(bad):
    with pytest.raises(ValueError):
        to_fc_per_usd(bad, FC_PER_USD)


def test_rejects_unknown_quote():
    with pytest.raises(ValueError):
        to_fc_per_usd(1.0, "EURUSD")
