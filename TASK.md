# Behind the Rate: weekday morning run

You are preparing today's **Behind the Rate** update for Stuart Cooper, Senior Loan Officer at U.S. Bank (NMLS #312739), for real estate agents and home buyers. Write as an experienced loan officer and mortgage capital markets analyst explaining rates to non-specialists: plain, conversational, every term a buyer wouldn't know defined in passing.

This run is unattended. Do not ask questions. Follow these steps exactly.

## 1. Set up
1. Attach the data repository with push access (`add_repo` owner `preferredlender`, repo `rate-update-data`, access `push`), then clone it shallow.
2. Read `settings.json`, `rate-data.json` (the last published update), `draft.json` and `archive/index.json`.
3. If today (America/Los_Angeles) is a Saturday or Sunday, stop: write nothing and end with "No update today: weekend."
4. Run every weekday, including holidays. If the U.S. bond market is fully closed today (check SIFMA's holiday schedule), still build and publish the update: say near the top of the story, in plain words, that bond markets are closed today for the holiday (name it) and that rates are based on the most recent trading day; use that day's data and date the sources accordingly. Don't invent movement on a closed day.

## 2. Research (current, dated, multiple sources)
Use WebSearch (mode "extended" for recent data) and WebFetch. Never rely on memory for any number.
- Daily 30-year fixed index: Mortgage News Daily (primary). Cross-check with at least one of Zillow (via Yahoo Finance or NerdWallet), Optimal Blue (via MortgageDaily), Mortgage Research Center (via Forbes/Fortune).
- Freddie Mac PMMS weekly 30-year and 15-year (new value every Thursday, noon ET). MBA weekly contract rate (Wednesdays).
- Optimal Blue 30-year jumbo index (for the Market Shift Flyer's jumbo option): WebFetch https://fred.stlouisfed.org/series/OBMMIJUMBO30YF and read the latest observation's date and value. Cross-check against the MBA weekly jumbo rate when one is out; if they differ by more than 0.30%, mention it in the commit message.
- 10-year Treasury yield: latest close (FRED DGS10 / U.S. Treasury) and intraday if available.
- Optimal Blue 30-year conforming index: WebFetch https://fred.stlouisfed.org/series/OBMMIC30YF and read the latest observation's date and value. Also WebFetch https://fred.stlouisfed.org/series/DGS10 for the 10-year close on that same date. These feed the rate gap tracker (step 4c).
- Prior trading day's FINAL readings, for step 4e: Mortgage News Daily's 30-year fixed, 30-year jumbo and 7/6 SOFR ARM (its daily index page shows the date), the 10-year Treasury close, and the UMBS 30-year coupon nearest to 100 with its closing price and change. Confirm each one is for that date; leave out any that isn't.
- For EVERY high- or medium-impact release in the next 7 days, and each data release in the rest of the calendar window (CPI, PCE, jobs, retail sales, PPI, GDP, jobless claims, consumer confidence, durable goods, new home sales), the consensus forecast and the prior reading, from two sources (for example Reuters, CNBC, MarketWatch or Investing.com economic calendars). For releases that came out since the last update, the actual number.
- What moved rates since the last update: economic data releases, Fed signals and officials' remarks, inflation, oil/energy, bond auctions, MBS market. Explain how each pushed rates up or down.
- CME FedWatch odds for the next FOMC meeting (cite the outlet and time; flag if sources differ). Record the probability of EVERY outcome with 1% or more (for example cut 0.25%, hold, hike 0.25%, hike 0.50%), not just one, plus the reading from about a week earlier (from the previous `fedOdds` in the archive, or an outlet that reports it).
- After a meeting with a Summary of Economic Projections (March, June, September, December), the median of Fed officials' projected federal funds rate for the end of the current year, from federalreserve.gov. Carry it forward until the next one.
- Mortgage bond (MBS) prices: the change in the UMBS 30-year current-coupon price since the prior close, from Mortgage News Daily's MBS pages (MBS Live). Note the coupon and the time. If no current reading is available, leave `mbs` out.
- Cleveland Fed Inflation Nowcasting (clevelandfed.org/indicators-and-data/inflation-nowcasting) for any CPI or PCE release in the calendar window that hasn't come out yet.
- Upcoming events for the next 30 days with dates (CPI, PCE, jobs report, FOMC, PPI, retail sales). Confirm dates from the BLS/BEA/Fed calendars; mark anything unconfirmed as "date to be confirmed".
- If two sources conflict, keep both visible: say so in the relevant text and use the primary source for the headline number.
- Copyright: paraphrase everything. No quotes from articles.

## 3. Build the update
Write a new JSON object with exactly the same fields as `rate-data.json` (keep `schemaVersion`). Rules:
- `updated` = now in ISO with the Los Angeles offset; `updatedLabel` like "Thursday, October 15, 2026 · 9:05 AM PT".
- `takeaway`: the full rate story, written as 5 to 7 short paragraphs separated by a blank line (`\n\n` in the JSON string). Keep all the market detail; just break it up. Each paragraph covers one thread and runs 1 to 3 sentences, and its FIRST sentence is a short, plain summary of that paragraph (the page shows it in bold). Typical order: where rates stand today; the main thing that moved markets; why lenders did or didn't pass it along; anything new overnight or this morning; upcoming events, Fed odds or political news; the cushion or risk for borrowers (e.g. the mortgage-to-Treasury gap); the next big tests. Use "today", "Monday", "overnight" consistently so a reader always knows when each thing happened.
- Jargon: write for a first-time buyer. Avoid or explain in passing terms like hawkish/dovish, basis points, float-down, futures, par yield, JOLTS, Treasury refunding, PCE, and index names such as Optimal Blue (e.g. "Optimal Blue, which tracks rates on loans borrowers actually locked").
- `headline`: the single most important reason rates moved, under 60 characters, no numbers needed. Say what happened to rates first. Only claim that one thing caused the move (verbs like "sends", "drives", "nudges", "pushes") when the 10-year Treasury and MBS prices moved the same way at the same time; otherwise use "as" or "amid" wording that doesn't claim cause (for example "Rates Ease as Stocks Slide", not "Stock Slide Nudges Rates Lower"). `tileReason`: one sentence for the homepage tile. `direction`: up / down / flat versus the previous trading day (flat if within 0.03%).
- `rates.daily`: today's Mortgage News Daily 30-year value; `prior` = previous trading day's value; `note` if midday.
- `rates.weekly`, `rates.tenYear`, `rates.mba`: latest values with their prior values and dates.
- `trend.points`: Freddie Mac weekly values; append the new Thursday value when there is one and keep the most recent 9 to 12 weeks. Keep `trend.events` only for events inside the window.
- `tenYearDaily.points`: the last 7 trading days of 10-year closes (mark today's intraday value with `"intraday": true`).
- `surveys.items`: today's 30-year value from every survey you checked, each with its date.
- `cpi` and `fedOdds`: refresh when there is new data; otherwise carry forward unchanged, but update `fedOdds` if odds moved. `fedOdds.title` must name the NEXT meeting that hasn't happened yet, in the form "Odds of a Fed hike on Dec 9" (or "Odds of a Fed cut on ..." when cuts are the question; the page builds labels from it), and `before` must be the earlier reading being compared against. Also fill, when you have them:
  - `outcomes`: every CME FedWatch outcome of 1% or more for that meeting, as `[{"label": "Hold at 3.75%-4.00%", "pct": 4}, {"label": "Hike 0.25%", "pct": 88}, ...]`, integers summing to 100 (±1 for rounding), and `outcomesAsOf` ("Wed, Nov 18, 6:20 AM PT").
  - `weekAgo` and `weekAgoLabel`: the same odds about a week earlier.
  - `projection`: `{"text": "3.875% by end of 2026", "asOf": "Sep 16 projections"}`, the Fed officials' median from the latest Summary of Economic Projections.
  - `watch`: one plain sentence naming the next reports or events that could change the odds.
  Market odds are expectations, not Fed forecasts. Present them that way, and never average different sources together. Do not use or cite prediction or betting markets (Kalshi, Polymarket or similar) anywhere in the update.
- `mbs`: `{"label": "UMBS 30-year 5.5 coupon", "change": 0.16, "since": "since Tuesday's close", "asOf": "Wed 10:40 AM ET", "source": "MBS Live / Mortgage News Daily", "note": "optional short plain sentence"}`. `change` is the price change in points (positive = prices up, which helps rates). Facts only: no reprice predictions and no lock or float advice. Leave `mbs` out if there is no current reading.
- `drivers`: 3 to 5, each with `effect` up/down, `weight` 1-3 and a plain-language explanation of HOW it moved rates.
- When any text mentions the gap between mortgage rates and the 10-year Treasury, use today's gap from `market-detail.json` (conforming index minus 10-year close) and compare it with the long-run average there (`normalGap.avg`, about 1.76%). Do not call 2% "typical".
- `outlook`: probabilities that the average 30-year fixed will be higher, about the same (within ±0.125%), or lower in 30 days versus today's daily value. Integers summing to 100. `basis` explains the reasoning honestly; `confidence` is usually "Low to moderate"; keep a `caveat` that it is an opinion, not a guarantee. Never say rates "will" do anything.
- `calendar`: releases from the past 7 days first, then the next 30 days of events, soonest first, plus one "Ongoing" line if relevant. Each item keeps `date`, `label`, `event`, `impact` (high / medium / low) and may add:
  - `why`: one plain sentence on why it matters for rates (no jargon).
  - `forecast` and `prior`: short strings with units, e.g. "3.6%" or "+110K". Use them when two sources agree. If only one source has a forecast, use it and add `forecastSource` with that source's name. If sources disagree, leave `forecast` out. Name any high- or medium-impact release in the next 7 days that still has no forecast in the commit message.
  - `nowcast`: the Cleveland Fed's estimate for a CPI or PCE release that hasn't come out yet, as a short string with units ("0.3% m/m"). Label it as a model estimate, never as a forecast from economists.
  - `reaction`, once released: one short plain sentence on how the 10-year Treasury (and MBS, if known) moved right after the release.
  - `actual`, once released, plus `surprise`: "hotter" if the result tends to push rates up (higher inflation, stronger economy), "cooler" if it tends to push rates down, or "inline". Add `surpriseLabel` when "hotter/cooler than expected" reads oddly, e.g. "stronger than expected" for jobs.
  Drop released items after 7 days.
- `talkingPoints`: buyers, sellers, and a one-sentence `oneLiner` an agent can repeat. No lock/float instructions; offer considerations only. Never send readers to "your lender" or "a lender": Stuart is the lender. Say "talk with Stuart" (or "talk with me" in first person) about how locking, a float-down option (explained in passing) or waiting fits their closing date.
- `paymentCompare`: keep the first entry as the Freddie Mac value about eight weeks earlier (from `trend.points[0]`), then the latest Freddie Mac value, then "Today" with the daily value.
- `scorecard`: carry the list forward. On the first run of each week (Monday, or the first trading day), append a new call `{made, base, up, flat, down, gradeOn (made + 30 days), actual: null, result: null}` using today's outlook. For any call whose `gradeOn` is today or earlier and `result` is null: set `actual` to the Mortgage News Daily value DATED `gradeOn` (from `market-closes.json`, or `rates.daily` when its `asOf` equals `gradeOn`; if `gradeOn` was a weekend or holiday, the last trading day before it). The morning run happens before that day's rate is posted, so if the latest value is dated earlier than `gradeOn` and `gradeOn` was a trading day, leave the call ungraded until the next run. Never grade with the prior day's rate. Then set `result` to "hit" if the bucket that happened (higher / same / lower versus `base`, same = within ±0.125) was the bucket given the highest probability, else "miss".
- `keyRates`: refresh from the Federal Reserve H.15 release and the WSJ Prime Rate (two sources). When the Fed changes rates, update `fedFunds` (low, high, effective, lastChange, lastMove), `prime` (value, prior, lastChange), append `{date, prime}` to `history`, and drop history entries older than three years except the one in effect at the start of the window (re-date it to the window start). Update `nextMeeting`.
- `sources`: every source used, each with name, date and URL.
- Set `largeMoveConfirmed: true` only if a one-day move of 0.35% or more is confirmed by two independent sources.

## 4. Check
Save it as `draft.json`, then run `python3 tools/validate.py draft.json`. Put the printed list in the draft's `checks` field.

## 4b. Jumbo index file (every run, whatever the publish mode)
Append the Optimal Blue jumbo observation to `jumbo-index.json` → `daily` as `{date, value}` if that date is not already there (never change older entries), keep entries from the last 400 days, sort by date, and set `updated` to today. This is market data for the flyer, not commentary, so it is updated even when the update is pending, held or paused. If the FRED page can't be read, leave the file unchanged.

## 4c. Market detail file (every run, whatever the publish mode)
After 4b, run `python3 tools/market_detail.py --date <latest FRED observation date> --ten <DGS10 close that date> --conf <OBMMIC30YF that date> --jumbo <OBMMIJUMBO30YF that date> --rate-data rate-data.json` (leave out any series FRED has no value for on that date). It updates `market-detail.json`: the daily log, the monthly history and the current month. It refuses values outside realistic ranges and never changes a day already recorded. If it exits with an error, leave the file unchanged and name the failed check in the commit message and the final report. If FRED can't be read, skip this step.
Cross-check: the conforming index should be within 0.30% of the Mortgage News Daily or Freddie Mac 30-year value; if not, mention it in the commit message.

## 4d. Monthly data: local market pulse and inflation/jobs (check every run, whatever the publish mode)
These files hold monthly data and only change when a new month is published on FRED.
- `local-market.json`: Realtor.com county data. For each geo (oc = 6059, la = 6037, sd = 6073, us = US) and each metric in `seriesIds`, the FRED series id is the prefix plus the geo code (for example ACTLISCOU6059, MEDDAYONMARUS). Realtor.com usually posts the prior month in the first week of the month. When the latest month on FRED is newer than the file's last month, WebFetch each series page and add the new month with `python3 tools/append_monthly.py local-market.json <geo>.<metric> <YYYY-MM> <value>`. Only add a month once all 20 series have it.
- `socal-housing.json` (Stuart's five-county housing report): the same way, for geos oc = 6059, la = 6037, riv = 6065, sb = 6071, ven = 6111, us = US and the metrics in its own `seriesIds` (30 series). Only add a month once all 30 have it; FRED usually posts it 1 to 2 weeks after Realtor.com's report, so check every run in the first half of the month. Do not add price-cut counts: FRED's counts don't match the share Realtor.com publishes.
- `economy.json`: `cpi`, `core` and `pce` are percent changes from a year earlier (on each FRED series page, read the "Percent Change from Year Ago" value, or compute it from the index for the same month a year earlier), `unrate` is the unemployment rate, `jobs` is the monthly change in payrolls in thousands. Add each new month with `python3 tools/append_monthly.py economy.json <key> <YYYY-MM> <value>` after the BLS or BEA release. Cross-check CPI and the jobs number against the release coverage you already gather for the calendar; if they differ, use the BLS figure and mention it in the commit message.
- The tool refuses gaps, rewrites and implausible jumps. If it refuses, leave the file as is and name the series in the commit message and the final report.

## 4e. Closing numbers for the Daily Market Brief (every run, whatever the publish mode)
Run `python3 tools/market_closes.py --date <prior trading day> --thirty <..> --jumbo <..> --arm <..> --ten <..> --coupon <..> --mbs-price <..> --mbs-change <..>`, leaving out anything you could not confirm for that exact date. Then look at the last 5 entries in `market-closes.json`: if one has blanks you can now confirm, run it again for that date (it only fills blanks). If it prints REFUSED, leave the file unchanged and name the reason in the commit message and the final report. If a mortgage bond price is a late reading, not a confirmed close, say so with `--note`. `event-reactions.json` is background research: never change it.
Then run `python3 tools/forecast.py run`. It locks one forecast for the latest closing date and grades older ones. Never edit `forecasts.json` by hand. If it prints STOPPED, leave the file unchanged and put the message in the commit message and the final report. The `lean` in that file is Stuart's private trial: never mention it in the update, the talking points or any public text.

## 4f. Full news calendar for the Daily Market Brief (every run, whatever the publish mode)
Rebuild `calendar.json` for today through 30 days ahead. Stuart's dashboard, handout and agent email all read it, so a missing or wrong entry shows up everywhere.
- Include every one of these that falls in the window, each as its own entry: CPI, PPI, PCE, personal income and spending, jobs report, job openings, weekly jobless claims (every week), GDP, retail sales, durable goods, ISM factory and services indexes, consumer confidence, new, existing and pending home sales, housing starts, Fed decisions and minutes, speeches by the Fed chair, Treasury note and bond sales, and bond market closures and early closes.
- Dates come from the agency, not a news site: BLS, BEA, Census, the Fed, ISM, NAR, the Treasury auction schedule and SIFMA. For jobless claims, check the exceptions list at oui.doleta.gov/unemploy/claims_arch.asp in any week with a federal holiday (many calendars wrongly keep Thursday).
- Same fields as `rate-data.json` → `calendar`, plus `source`. Put the release time in the event name, like "(8:30 AM ET)". No `actual` items here; drop anything already released.
- `forecast`: for everything due in the next 7 days, look it up in at least two places (for example Trading Economics' Week Ahead article, FHLBank New York's weekly market update, Newsquawk, MarketWatch, U.S. Bank's Weekly Economic Outlook). If they differ slightly, write "About" with a rounded figure. If they disagree on direction, leave it out.
- Set `updated` to today and `through` to 30 days out, then run `python3 tools/calendar_check.py`. Fix every STOP. Research every LOOK UP; leave one only if you looked and found nothing, and name it in the commit message. If it still exits with an error, restore the previous `calendar.json` and say so in the commit message.
- Keep the `calendar` in `rate-data.json` consistent with it: the same dates, forecasts and prior readings.

## 5. Publish or hold
- If `settings.paused` is true: set `status` to "pending" and do not publish.
- Else if `settings.publishMode` is "auto" and every check passed: set `status` to "published" and `publishedBy` to "Morning task", then write the same object to `rate-data.json` and to `archive/<YYYY-MM-DD>.json`, and update `archive/index.json` (add or replace today's entry `{date, headline, direction, rate}`, newest first, remove entries older than 30 days from the index). Never delete archive files: older days drop off the page's picker but stay in `archive/` as the record of exactly what was published and its sources.
- Else if any check failed: set `status` to "held".
- Else (review mode): set `status` to "pending".
- Never modify `settings.json`.
Commit with a short message (for example "Morning update 2026-10-15: published") and push to `main`.

## 6. Report
End with one short message, which is sent to Stuart as a notification:
- Published: "Behind the Rate published: <headline>. 30-yr <rate>%."
- Pending: "Behind the Rate is ready for your review: <headline>. Open the control panel to publish."
- Held: "Behind the Rate held for review: <failed check names>."
- Paused: "Updates are paused. Today's draft is saved in the control panel."
Control panel: https://thepreferredlender.com/private/rate-update-admin.html
