"""DRAFT - educational analysis, not advice.

Country and currency universe: the single place where codes live.

role: "candidate" = possible next lululemon market (scored and ranked);
      "panel"     = used only in the currency-prediction panel (Phase 3).
fx_area: BIS area code whose macro data describe the currency. Portugal uses
the euro, so its currency-level signals come from the euro area (XM) while its
market size and growth stay Portuguese.
"""

HOME_CCY = "USD"

# iso3, iso2 (BIS/WGI), currency, role, fx_area
UNIVERSE = [
    ("BRA", "BR", "BRL", "candidate", "BR"),
    ("CHL", "CL", "CLP", "candidate", "CL"),
    ("COL", "CO", "COP", "candidate", "CO"),
    ("IDN", "ID", "IDR", "candidate", "ID"),
    ("PHL", "PH", "PHP", "candidate", "PH"),
    ("VNM", "VN", "VND", "candidate", "VN"),
    ("ZAF", "ZA", "ZAR", "candidate", "ZA"),
    ("PRT", "PT", "EUR", "candidate", "XM"),
    ("AUS", "AU", "AUD", "panel", "AU"),
    ("CAN", "CA", "CAD", "panel", "CA"),
    ("JPN", "JP", "JPY", "panel", "JP"),
    ("GBR", "GB", "GBP", "panel", "GB"),
    ("CHE", "CH", "CHF", "panel", "CH"),
    ("NZL", "NZ", "NZD", "panel", "NZ"),
    ("SWE", "SE", "SEK", "panel", "SE"),
    ("NOR", "NO", "NOK", "panel", "NO"),
    ("KOR", "KR", "KRW", "panel", "KR"),
    ("MEX", "MX", "MXN", "panel", "MX"),
    ("IND", "IN", "INR", "panel", "IN"),
    ("POL", "PL", "PLN", "panel", "PL"),
    ("HUN", "HU", "HUF", "panel", "HU"),
    ("CZE", "CZ", "CZK", "panel", "CZ"),
    ("THA", "TH", "THB", "panel", "TH"),
    ("PER", "PE", "PEN", "panel", "PE"),
]

COLUMNS = ["iso3", "iso2", "ccy", "role", "fx_area"]


def rows(role=None):
    """Universe as list of dicts, optionally filtered by role."""
    out = [dict(zip(COLUMNS, r)) for r in UNIVERSE]
    return [r for r in out if role is None or r["role"] == role]


def currencies():
    """Unique foreign currencies in the panel (EUR once)."""
    return sorted({r[2] for r in UNIVERSE})
