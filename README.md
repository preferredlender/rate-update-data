# rate-update-data

Data for the Daily Rate Update on thepreferredlender.com.

- `rate-data.json` — the current update (rewritten each weekday morning)
- `archive/` — dated copies of the last 30 days, plus `index.json`
- `market-detail.json` — rate gap tracker and jumbo vs. conforming history (updated each morning by `tools/market_detail.py`; FRED data)
- `local-market.json` — Realtor.com county listing data (monthly, via FRED)
- `socal-housing.json` — Realtor.com listing data for Orange, Los Angeles, Riverside, San Bernardino and Ventura counties (monthly, via FRED), for the local report
- `economy.json` — inflation, unemployment and jobs (monthly, via FRED)
- `market-closes.json` — each trading day's final rates, 10-year yield and mortgage bond price (`tools/market_closes.py`), for the Daily Market Brief
- `forecasts.json` — one locked 5-day range (and a trial next-day lean) per trading day, with grades (`tools/forecast.py`)
- `calendar.json` — every rate-moving release and market closure for the next 30 days, with forecasts (`tools/calendar_check.py`), for the Daily Market Brief
- `event-reactions.json` — how far rates moved around past CPI, jobs, PCE and Fed days, and the 2018–2026 test of the 5-day range
- `weekly-review.json`, `weekly-draft.json`, `weekly/` — the Friday Week in Review (13 weeks kept); numbers built by `tools/weekly.py` from `archive/`, instructions in `WEEKLY.md`
- `settings.json` — Stuart's on/off switches for page sections (the morning task never overwrites this file)

Public commentary only. Nothing private is stored here.
