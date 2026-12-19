#!/usr/bin/env python3
"""Locks one forecast per trading day for the Daily Market Brief, and grades the old ones.

  python3 tools/forecast.py run [--made YYYY-MM-DD]   lock a forecast from the latest closing numbers, then grade
  python3 tools/forecast.py verify                    prove no locked forecast was changed (exit 1 if one was)

Run it after tools/market_closes.py and tools/market_detail.py. Rules:
  - One forecast per closing date ("basis"). Once locked it is NEVER edited: each carries a checksum, chained to the
    one before it. If an input was wrong, add a line to `corrections` ({basis, note}); leave the forecast alone.
  - Range: 70th percentile of the last 60 five-trading-day moves, the larger of Mortgage News Daily and the Optimal Blue
    index, both ends rounded to 0.05%. Same math as private/market-brief.html.
  - Lean (private trial): expected next change in the Optimal Blue index from the last Treasury move and how far
    mortgage rates lag it. "up"/"down" only when the expected change is 0.02% or more. Coefficients are fixed here.
  - Grades are written once, only from readings dated on the target day. A range whose target day never gets a reading
    is marked "no reading" after 3 later trading days, so nothing stays pending forever.
"""
import argparse, datetime, glob, hashlib, json, math, sys
from zoneinfo import ZoneInfo

F = "forecasts.json"; HZ = 5; WIN = 60; NEED = 15
MODEL = {"id": "lean-1", "b": [0.0006, 0.1334, 0.1138], "min": 0.02}
HOL = {"2026-12-25","2027-01-01","2027-01-18","2027-02-15","2027-03-26","2027-05-31","2027-06-18","2027-07-05","2027-09-06",
       "2027-10-11","2027-11-11","2027-11-25","2027-12-24","2028-01-17","2028-02-21","2028-04-14","2028-05-29","2028-06-19",
       "2028-07-04","2028-09-04","2028-10-09","2028-11-10","2028-11-23","2028-12-25"}

def day(s): return datetime.date.fromisoformat(s)
def nxt(s, n=1):
    d = day(s)
    while n:
        d += datetime.timedelta(1)
        if d.weekday() < 5 and d.isoformat() not in HOL: n -= 1
    return d.isoformat()
def r05(x): return round(math.floor(x * 20 + 0.5) / 20, 2)

def load():
    mnd, ten, ob = {}, {}, {}
    for f in sorted(glob.glob("archive/20*.json")):
        r = json.load(open(f))["rates"]["daily"]
        if r.get("asOf") and r.get("value"): mnd[r["asOf"]] = r["value"]
    for f in sorted(glob.glob("weekly/20*.json")) + ["weekly-review.json"]:
        for q in json.load(open(f)).get("closes") or []: mnd[q["date"]] = q["value"]
    for r in json.load(open("market-detail.json"))["daily"]:
        if r.get("ten"): ten[r["date"]] = r["ten"]
        if r.get("conf"): ob[r["date"]] = r["conf"]
    for r in json.load(open("market-closes.json"))["days"]:
        if r.get("thirty"): mnd[r["date"]] = r["thirty"]
        if r.get("ten"): ten.setdefault(r["date"], r["ten"])
    return mnd, ten, ob

def q70(S, upto):
    k = sorted(d for d in S if d <= upto); u = len(k) - 1
    m = sorted(abs(S[k[i + HZ]] - S[k[i]]) for i in range(max(0, u - HZ - WIN + 1), u - HZ + 1))
    return m[math.ceil(len(m) * .7) - 1] if len(m) >= NEED else None

def lean(ten, ob):
    D = [d for d in sorted(ob) if d in ten]
    if len(D) < 4: return None
    a, c, g = D[-1], D[-2], D[-4]; b = MODEL["b"]
    p = b[0] + b[1] * (ten[a] - ten[c]) + b[2] * ((ten[a] - ten[g]) - (ob[a] - ob[g]))
    return {"model": MODEL["id"], "from": a, "target": nxt(a), "base": ob[a], "expected": round(p, 3),
            "call": "up" if p >= MODEL["min"] else "down" if p <= -MODEL["min"] else "none"}

def seal(x, prev):
    body = {k: v for k, v in x.items() if k != "seal"}
    return hashlib.sha256((prev + json.dumps(body, sort_keys=True)).encode()).hexdigest()[:16]
def broken(d):
    p = ""
    for x in d["forecasts"]:
        if x["seal"] != seal(x, p): return x["basis"]
        p = x["seal"]
    return None

def run(made):
    d = json.load(open(F)); bad = broken(d)
    if bad: print("STOPPED: the locked forecast for " + bad + " was changed. Nothing written."); sys.exit(1)
    mnd, ten, ob = load(); basis = max(mnd)
    if basis > made: print("STOPPED: closing date is after --made"); sys.exit(1)
    if not any(x["basis"] == basis for x in d["forecasts"]):
        hs = [h for h in (q70(mnd, basis), q70(ob, basis)) if h is not None]
        if not hs: print("STOPPED: not enough history"); sys.exit(1)
        h = max(hs); b = mnd[basis]; L = lean(ten, ob)
        if L and (L["target"] < made or any((x.get("lean") or {}).get("from") == L["from"] for x in d["forecasts"])): L = None
        x = {"basis": basis, "made": made, "base": b, "lo": r05(b - h), "hi": r05(b + h), "target": nxt(basis, HZ), "lean": L}
        x["seal"] = seal(x, d["forecasts"][-1]["seal"] if d["forecasts"] else ""); d["forecasts"].append(x); print("LOCKED", json.dumps(x))
    else: print("Already locked for " + basis + "; left as is")
    G = d["grades"]; last = max(mnd)
    for x in d["forecasts"]:
        g = G.setdefault(x["basis"], {})
        if "range" not in g:
            if x["target"] in mnd:
                a = mnd[x["target"]]; g["range"] = {"actual": a, "inside": x["lo"] - 1e-9 <= a <= x["hi"] + 1e-9}
            elif len([k for k in mnd if k > x["target"]]) >= 3: g["range"] = {"actual": None, "inside": None, "note": "no reading"}
        L = x.get("lean")
        if L and "lean" not in g:
            if L["target"] in ob:
                a = round(ob[L["target"]] - L["base"], 3)
                g["lean"] = {"change": a, "right": None if L["call"] == "none" or a == 0 else (a > 0) == (L["call"] == "up"),
                             "err": round(abs(a - L["expected"]), 3), "noChangeErr": round(abs(a), 3)}
            elif len([k for k in ob if k > L["target"]]) >= 3: g["lean"] = {"change": None, "right": None, "note": "no reading"}
    d["updated"] = made; json.dump(d, open(F, "w"), indent=1)
    rg = [g["range"] for g in G.values() if g.get("range", {}).get("inside") is not None]
    print(f"{len(d['forecasts'])} locked, {len(rg)} ranges graded, {sum(r['inside'] for r in rg)} inside")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run", "verify"]); ap.add_argument("--made")
    a = ap.parse_args()
    if a.cmd == "verify":
        b = broken(json.load(open(F))); print("CHANGED: " + b if b else "OK: no locked forecast has been changed"); sys.exit(1 if b else 0)
    run(a.made or datetime.datetime.now(ZoneInfo("America/Los_Angeles")).date().isoformat())
