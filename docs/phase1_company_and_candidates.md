<!-- DRAFT - educational analysis, not advice. -->
# Phase 1: company and candidate markets

## The company: lululemon athletica inc.

lululemon is a premium athletic-apparel retailer that reports in US dollars and
is listed on Nasdaq (headquartered in Vancouver, Canada). It has said publicly
and repeatedly that growth outside the Americas is central to its plan, and it
has been entering new countries every year. That makes "which country next?" a
live question for this company rather than a hypothetical.

Facts used here (retrieved 2026-12-03):

- **Footprint.** The fiscal 2025 10-K (year ended 1 February 2026, filed
  2026-03-17) says the company operates in 30 countries. It lists 811
  company-operated stores: 476 Americas (US 379, Canada 71, Mexico 26), 172
  China Mainland, 114 APAC and 49 EMEA. Third parties ran 45 more locations in
  the UAE, Saudi Arabia, Israel, Kuwait, Qatar, Turkey, Belgium, Bahrain and
  Denmark. ([10-K](https://www.sec.gov/Archives/edgar/data/1397187/000139718726000020/lulu-20260201.htm))
- **Stated intent.** The 10-K says the company plans new retail locations
  "including new EMEA and APAC markets", and its risk factors say future
  growth "depends in part on our expansion efforts outside of the Americas".
- **Recent entries.** Italy (company-operated, 2025); Denmark, Turkey and
  Belgium through franchise partners (2025); Mexico bought back from its
  licensee on 10 September 2024 (10-K). On 18 December 2025 the company
  announced six franchise markets for 2026: Greece, Austria, Poland, Hungary,
  Romania (with Arion Retail Group) and India (with Tata CLiQ).
  ([press release](https://corporate.lululemon.com/media/press-releases/2025/12-18-2025-113011673),
  [Business Wire](https://www.businesswire.com/news/home/20251218623680/en/lululemon-to-Expand-International-Presence-in-2026-with-Stores-to-Open-in-Six-New-Markets),
  [Retail Dive](https://www.retaildive.com/news/lululemon-enters-six-international-markets-greece-austria-india-2026/808480/))
- **Supply chain.** The same 10-K reports 40 % of products made in Vietnam and
  11 % in Indonesia. These are sourcing countries, not retail markets.

**Home currency assumption.** The analysis uses USD as the home currency
because it is the reporting and shareholder currency. Part of the group's
cost base is in CAD, which this simplification ignores.

**Entry mode.** The 2025-26 entries mostly use franchise partners. Under a
franchise the company's FX exposure is mainly royalties and wholesale sales,
not store capital. The stylised investment in Phase 4 assumes a
company-operated entry (like Mexico and Italy), so it shows the full FX
exposure. Franchising is then treated as one way to reduce that risk.

## Candidate countries (8)

The rule: large or wealthy consumer markets where lululemon has no stores, no
third-party locations and no announced entry, with a currency we can measure.
The set deliberately spans currency regimes from free floats to a managed
currency, plus one low-risk control.

| Country | Currency | Why it is in |
|---------|----------|--------------|
| Brazil | BRL | Largest consumer market in Latin America without a lululemon presence. High carry and a volatile currency: the clearest growth-versus-FX trade-off |
| Chile | CLP | Highest income per head in South America and strong institutions. Copper-driven currency |
| Colombia | COP | Large, urbanising population and a growing middle class. Oil-linked, volatile currency |
| Indonesia | IDR | Fourth most populous country and high growth. The company already sources there |
| Philippines | PHP | English-speaking, mall-based retail and high growth. Close to existing APAC markets (Singapore, Malaysia) |
| Vietnam | VND | Among the fastest-growing in the set and the company's largest sourcing country. A managed currency with thin public rate data, which tests how the method handles data gaps |
| South Africa | ZAR | The most developed retail market in sub-Saharan Africa. A liquid, hedgeable but very volatile currency |
| Portugal | EUR | Low-risk control next to Spain. The only FX risk is EUR/USD, so it shows what the ranking does when currency risk is small |

## Notable exclusions

| Excluded | Reason |
|----------|--------|
| The 30 current countries and the 6 announced for 2026 | Already entered or committed |
| Argentina | Capital controls and multiple exchange rates for much of the sample, so the official rate does not measure the real conversion risk; repatriation risk is not captured by FX data |
| Russia | Sanctions |
| Egypt, Nigeria | Recurring FX shortages and parallel-market rates, so official quotes are not usable |
| Czech Republic, other central Europe | Likely next steps for the existing Arion franchise partnership, not a separate entry decision. CZK, PLN, HUF stay in the currency panel |
| Peru | Smaller market than the three Andean/Southern-Cone picks. PEN stays in the currency panel |
| Gulf states not yet open | USD-pegged currencies (no FX question to answer), and the region is already served through a licence partner |

## Currency panel for Phase 3 (24 currencies)

The 8 candidate currencies (EUR once) plus 16 others with deep data: AUD, CAD,
JPY, GBP, CHF, NZD, SEK, NOK, KRW, MXN, INR, PLN, HUF, CZK, THB, PEN. The
codes are defined in `data/universe.py`.

## To verify by hand

- Confirm on lululemon's store locator that none of the 8 candidates has a
  store, and that no entry was announced after this note was written
  (2026-12-03).
- Parts of the 10-K were read through a summary (Item 1A end, Item 2). Recheck
  them directly before quoting.
