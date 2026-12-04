<!-- DRAFT - educational analysis, not advice. -->
# Data gaps, inconsistencies and substitutes

Nothing in `data/processed/` is interpolated or gap-filled. Each gap below is
listed with the substitute that later phases will use. The full grid of last
available periods is in `results/phase1_coverage.md`.

| # | Gap | Affects | Substitute / handling | Status |
|---|-----|---------|-----------------------|--------|
| 1 | World Bank API (`api.worldbank.org`) returned HTTP 502 from a web firewall on 2026-12-03 | all WDI series | Bulk file `WDI_CSV.zip` (same database, 282 MB) | resolved |
| 2 | Standalone WGI workbook at the old URL is the 2023 update (data to 2022) | governance proxies | WGI series `GOV_WGI_*` inside the WDI bulk file (1996-2025) | resolved |
| 3 | Doing Business index discontinued by the World Bank in 2021 after data irregularities | ease-of-doing-business proxy | WGI regulatory quality and rule of law, trade openness, internet use. These measure perceptions and macro openness, not retail licensing or store-opening friction | limitation, stated in the model |
| 4 | Vietnam has no policy rate in BIS WS_CBPOL and no rows in IMF MFS_IR | VND rate differential, VND CIP and hedge cost | Phase 2: try the State Bank of Vietnam refinancing rate from sbv.gov.vn (manual, documented). Until then VND is excluded from rate-based signals and its hedge cost is reported as not estimable from public data | open |
| 5 | Vietnam CPI not in BIS long CPI | VND inflation differential | IMF CPI dataset (all items, index), from 2001-12. Not spliced onto any BIS series | resolved |
| 6 | IMF MFS_IR has no rows for GBR and IND | 3m rates for GBP, INR | GBR: OECD 3m interbank via FRED `IR3TIB01GBM156N` (to 2026-01). IND: policy rate only (panel currency, not a candidate) | partly resolved |
| 7 | 3m market rates stale in IMF MFS_IR: IDN 2017-02, euro area 2017-06, AUS 2019-11, CAN 2017-04, JPN 2017-04, SWE 2017-05, PER 2023-04, CHL 2025-05; CHE none | rate differentials, CIP | Phase 3 uses the BIS policy rate (current for 23/24) as one uniform rate-differential definition. Phase 2 CIP for candidates uses the best available tenor rate per country and says which; IDN and EUR need an extra pull (e.g. FRED `IR3TIB01EZM156N`, ECB data portal) | open, Phase 2 |
| 8 | USD 3m T-bill (`TB3MS`, `DTB3`) is quoted on a discount basis | CIP | Convert to money-market/investment yield before use (Phase 2), and test the conversion | open, Phase 2 |
| 9 | NZL has no income-distribution data in WDI | addressable-segment proxy | NZL is a panel currency only; not needed | no action |
| 10 | Income-share and Gini years differ by country (2017 HUN to 2025 IDN) | addressable-segment proxy | Use the latest year per country and report that year next to the value | limitation |
| 11 | VND fx ends 2026-08, others 2026-10; CTOT ends 2026-07 | latest observations | Use a common cut-off date per analysis; never forward-fill to it | rule |
| 12 | WEO data are one vintage (October 2026). Past forecasts are revised | back-test look-ahead | Phase 5 must use the WEO vintage available at each decision date (IMF SDMX keeps `WEO_<yyyy>_<mon>_VINTAGE` flows; older vintages are on imf.org) | open, Phase 5 |
| 13 | Portugal uses the euro | candidate PRT | Market size/growth from Portugal; currency-level signals (rates, CPI, current account) from the euro area (BIS `XM`, IMF `G163`) | rule |
| 14 | No public forward-rate quotes downloaded yet | CIP cross-check | Phase 2: look for central-bank published forwards/forward premia (e.g. RBI forward premia for INR) and report what was found | open, Phase 2 |
