"""DRAFT - educational analysis, not advice.

Exchange-rate quoting conventions. Home currency is USD.

The project stores every rate as S = foreign-currency units per 1 USD
(FC_PER_USD), the BIS WS_XRU convention: BRL 5.4 means 1 USD buys 5.4 BRL.
A *rise* in S is a *depreciation* of the foreign currency.

Some sources quote the other way (FRED DEXUSEU, DEXUSUK, DEXUSAL, DEXUSNZ are
USD per 1 unit of foreign currency). Convert at load time with to_fc_per_usd and
never mix the two inside the model.
"""

import numpy as np

FC_PER_USD = "FC_PER_USD"  # e.g. 5.4 BRL per USD (BIS WS_XRU, FRED DEXBZUS)
USD_PER_FC = "USD_PER_FC"  # e.g. 1.08 USD per EUR (FRED DEXUSEU)


def _positive(x):
    if np.any(np.asarray(x, dtype=float) <= 0):
        raise ValueError("exchange rates must be strictly positive")
    return x


def to_fc_per_usd(rate, quote):
    """Return the rate in FC_PER_USD whatever it was quoted in."""
    _positive(rate)
    if quote == FC_PER_USD:
        return rate
    if quote == USD_PER_FC:
        return 1.0 / rate
    raise ValueError(f"unknown quote convention: {quote!r}")


def usd_value(amount_fc, s):
    """USD value of an amount of foreign currency at S = FC per USD."""
    return amount_fc / _positive(s)


def fc_return(s0, s1):
    """Simple USD return of holding one unit of foreign currency from S0 to S1.

    Positive = the foreign currency appreciated against the USD.
    """
    return _positive(s0) / _positive(s1) - 1.0


def fc_log_return(s0, s1):
    """Log USD return of holding foreign currency: log(S0) - log(S1)."""
    return np.log(_positive(s0)) - np.log(_positive(s1))
