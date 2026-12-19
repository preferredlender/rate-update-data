#!/usr/bin/env python3
"""Adds one trading day's final readings to market-closes.json (read by the Daily Market Brief).

Usage:
  python3 tools/market_closes.py --date 2026-12-21 --thirty 7.35 --jumbo 7.46 --arm 6.75 --ten 4.96 \
      --coupon 6.0 --mbs-price 99.52 --mbs-change 0.13 [--note "..."]

  --date        the trading day the readings are FOR (normally the prior trading day), never just today's date
  --thirty      Mortgage News Daily 30-year fixed for that day; --jumbo and --arm: its 30-year jumbo and 7/6 SOFR ARM
  --ten         10-year Treasury close
  --coupon, --mbs-price, --mbs-change   UMBS 30-year coupon, closing price and change in points from the prior close
  Leave out anything that could not be confirmed for that date. A later run can fill blanks; values already
  stored are kept. Exit 1 (nothing written) if a value is unrealistic or jumps too far from the prior day.
"""
import argparse, datetime, json, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    for k in ("thirty", "jumbo", "arm", "ten", "coupon", "mbs-price", "mbs-change"):
        ap.add_argument("--" + k, type=float)
    ap.add_argument("--note")
    ap.add_argument("--file", default="market-closes.json")
    a = ap.parse_args()
    day = datetime.date.fromisoformat(a.date)
    bad = []
    if day.weekday() > 4: bad.append("date is a weekend")
    if day > datetime.date.today() + datetime.timedelta(days=1): bad.append("date is in the future")
    d = json.load(open(a.file))
    prior = [x for x in d["days"] if x["date"] < a.date]
    prior = prior[-1] if prior else {}
    for k in ("thirty", "jumbo", "arm", "ten"):
        v = getattr(a, k)
        if v is None: continue
        if not (0.5 <= v <= 15): bad.append(f"{k} {v} is not realistic")
        elif prior.get(k) is not None and abs(v - prior[k]) > 0.5: bad.append(f"{k} moved {v - prior[k]:+.2f} since {prior['date']}")
    mbs = {"coupon": a.coupon, "price": a.mbs_price, "change": a.mbs_change}
    have_mbs = a.mbs_change is not None
    if have_mbs and a.coupon is None: bad.append("--mbs-change needs --coupon")
    if have_mbs and abs(a.mbs_change) > 3: bad.append("mbs change over 3 points")
    if a.mbs_price is not None and not (70 <= a.mbs_price <= 115): bad.append("mbs price not realistic")
    if bad:
        print("REFUSED: " + "; ".join(bad)); sys.exit(1)
    row = next((x for x in d["days"] if x["date"] == a.date), None)
    if row is None:
        row = {"date": a.date}; d["days"].append(row)
    for k in ("thirty", "jumbo", "arm", "ten"):
        v = getattr(a, k)
        if v is not None and row.get(k) is None: row[k] = v
    if have_mbs and not row.get("mbs"): row["mbs"] = {k: v for k, v in mbs.items() if v is not None}
    if a.note and not row.get("note"): row["note"] = a.note
    d["days"] = sorted(d["days"], key=lambda x: x["date"])[-400:]
    d["updated"] = d["days"][-1]["date"]
    json.dump(d, open(a.file, "w"), indent=2)
    missing = [k for k in ("thirty", "jumbo", "arm", "ten", "mbs") if not row.get(k)]
    print("OK " + a.date + (": still missing " + ", ".join(missing) if missing else ": complete"))

if __name__ == "__main__":
    main()
