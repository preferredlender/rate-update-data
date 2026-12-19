#!/usr/bin/env python3
"""Checks calendar.json (the full news calendar for the Daily Market Brief).
Usage: python3 tools/calendar_check.py [--today YYYY-MM-DD]
STOP lines must be fixed before the file is committed. LOOK UP lines name gaps to research; leave one only after looking."""
import json,datetime as D,re,sys,argparse
from zoneinfo import ZoneInfo
a=argparse.ArgumentParser();a.add_argument("--today");a=a.parse_args()
now=D.date.fromisoformat(a.today) if a.today else D.datetime.now(ZoneInfo("America/Los_Angeles")).date()
d=json.load(open("calendar.json"));E=d["events"];stop=[];look=[]
day=D.date.fromisoformat
if d["updated"]!=now.isoformat():stop.append("updated is "+d["updated"]+", not "+now.isoformat())
if (day(d["through"])-now).days<21:stop.append("through must be at least 21 days ahead")
if [e["date"] for e in E]!=sorted(e["date"] for e in E):stop.append("events are not in date order")
seen=set()
for e in E:
    n=e["date"]+" "+e["event"][:50];t=day(e["date"])
    if t.weekday()>4:stop.append(n+": falls on a weekend")
    if t<now:stop.append(n+": already past, remove it")
    if e["date"]>d["through"]:stop.append(n+": after the through date")
    if e["impact"] not in("high","medium","low"):stop.append(n+": impact must be high, medium or low")
    for k in("label","why","source"):
        if not e.get(k):stop.append(n+": missing "+k)
    if e.get("label")!=t.strftime("%a, %b ")+str(t.day):stop.append(n+": label does not match the date")
    if (e["date"],e["event"]) in seen:stop.append(n+": listed twice")
    seen.add((e["date"],e["event"]))
    nofc=re.search(r"closed|close for|note sale|bond sale|minutes|speaks|decision",e["event"],re.I)
    if not nofc and (t-now).days<=7 and not e.get("forecast"):look.append(n+": no forecast")
    if not nofc and not e.get("prior") and (t-now).days<=7:look.append(n+": no last reading")
    if not re.search(r"\d (AM|PM) ET|closed",e["event"]):look.append(n+": no release time")
def has(p,lo,hi):return any(re.search(p,e["event"],re.I) and lo<=day(e["date"])<=hi for e in E)
w=now if now.weekday()<4 else now+D.timedelta(days=7-now.weekday())
while w+D.timedelta(days=6)<=day(d["through"]):
    m=w-D.timedelta(days=w.weekday());f=m+D.timedelta(days=4)
    if not has("jobless claims",max(m,now),f) and not (m<=now<=f and now.weekday()>=2):stop.append(f"no jobless claims in the week of {m}")
    w=m+D.timedelta(days=7)
thr=day(d["through"])
for p,n in[(r"\bCPI\b","CPI"),(r"jobs report","jobs report"),(r"\bPCE\b","PCE"),(r"\bPPI\b","PPI"),(r"retail sales","retail sales"),(r"new home sales","new home sales"),(r"existing home sales","existing home sales"),(r"durable goods","durable goods"),(r"consumer confidence","consumer confidence"),(r"factory activity","ISM factory index"),(r"services activity","ISM services index"),(r"note sale|bond sale","Treasury sale")]:
    if not has(p,now,thr):look.append(f"{n} is not listed through {thr}: confirm it has no date in that window")
for x in stop:print("STOP",x)
for x in look:print("LOOK UP",x)
print(f"{len(E)} events through {d['through']}; {len(stop)} to fix, {len(look)} to look up");sys.exit(1 if stop else 0)
