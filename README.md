<!-- DRAFT - educational analysis, not advice. -->
# Landfall

*Where next? Choosing the next market once currency and rate risk are priced in.*

A risk-adjusted market-entry ranking that prices currency, rate and macro
differentials, worked through for lululemon athletica.

**This is an educational exercise, not investment, legal or tax advice.**

Status: Phase 1 (company, candidates, data) done. Later phases add the model,
the predictive tests, the ranking, a back-test and the deck.

## Setup

```
python -m venv .venv
.venv/Scripts/python -m pip install -e .
make all        # fetch, build, coverage, tests
# without make: python -m data.fetch; python -m data.build; python -m data.coverage; python -m pytest
```

`make fetch` downloads about 350 MB (mostly the World Bank bulk file) into
`data/raw/` (not committed). `data/manifest.csv` logs each file's URL,
retrieval time and SHA-256.

No third-party data is committed. Source data stays under each provider's terms
(listed in `data/sources.csv`); build it locally with the commands above.

## Where things are

| Path | What |
|------|------|
| `docs/phase1_company_and_candidates.md` | Company choice, candidates, exclusions, sources |
| `data/sources.csv` | Data plan: variable, source, code, frequency, coverage, release lag, licence |
| `data/GAPS.md` | Every gap and the substitute used |
| `data/universe.py` | Country and currency codes |
| `fx/convention.py` | Quoting-convention helper (all rates stored as foreign currency per USD) |
| `data/processed/` | Tidy CSVs built locally from raw files (not committed: source terms) |
| `results/phase1_coverage.md` | Last available period per variable and country |
