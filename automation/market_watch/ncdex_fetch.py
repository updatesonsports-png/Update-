#!/usr/bin/env python3
"""Fetch NCDEX Steel Scrap futures, compare with the previous day, draw the chart.

Usage: python3 automation/market_watch/ncdex_fetch.py            (run from anywhere)
       add --volume for today's volume so far (TradingView; used in the 3 PM update)
Writes data/ncdex_steel_scrap_<date>.csv, appends the reading to data/ncdex_intraday.csv,
prints the comparison and calls ncdex_scrap_chart.py. Stops with an error rather than guess.
"""
import csv, html, http.cookiejar, json, re, subprocess, sys
import datetime as dt
import urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
B = "https://www.ncdex.com"
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
op.addheaders = [("User-Agent", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36")]
n = lambda s: float(str(s).replace(",", ""))
COLS = "symbol expiry_date date prev_close price_open price_high price_low price_close price_vol open_int tot_traded_value mkt_type".split()


def get(path):
    return op.open(B + path, timeout=30).read().decode("utf8", "ignore")


def post(path, data):
    r = urllib.request.Request(B + path, urllib.parse.urlencode(data).encode(), {"X-Requested-With": "XMLHttpRequest"})
    return json.loads(op.open(r, timeout=30).read())


def parse_live(page):
    asof = dt.datetime.strptime(re.search(r"As on \w+, (\w+ \d+ \d{4} \d+:\d+ [AP]M)", page)[1], "%b %d %Y %I:%M %p")
    out = {}
    for tr in re.findall(r"<tr.*?</tr>", page, re.S):
        if "products/STEELSCRAP" not in tr:
            continue
        tr = re.sub(r"<!--.*?-->", "", tr, flags=re.S)
        cells = [re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", c))).strip() for c in re.findall(r"<td.*?</td>", tr, re.S)]
        try:
            lo, ltp, hi = map(n, cells[3].split())
            out[cells[1]] = dict(open=n(cells[2]), low=lo, close=ltp, high=hi, prev_close=n(cells[4]))
        except ValueError:  # blank cells before the first trade
            continue
    return asof, out


def volume_today(exp, day):
    ist = dt.timezone(dt.timedelta(hours=5, minutes=30))
    print("\nVolume today so far (TradingView, read as tonnes; 1 lot = 10 t):")
    for x in exp:
        d = dt.datetime.strptime(x, "%d-%b-%Y")
        name = f"{d:%B %Y}"
        try:
            u = f"https://www.tradingview.com/symbols/NCDEX-STEELSCRAP{'FGHJKMNQUVXZ'[d.month - 1]}{d.year}/"
            bar = json.loads(re.search(r'"daily_bar":(\{[^}]*\})', op.open(u, timeout=30).read().decode("utf8", "ignore"))[1])
            at = lambda k: dt.datetime.fromtimestamp(float(bar[k]), ist)
            if at("time").date() != day:
                print(f"  {name}: Latest verified data unavailable. (last bar is {at('time'):%d %b})")
                continue
            v = float(bar["volume"])
            print(f"  {name}: {v:,.0f} t = {v / 10:,.0f} lots, updated {at('data_update_time'):%I:%M %p} IST")
        except Exception as err:
            print(f"  {name}: Latest verified data unavailable. ({err})")


def main():
    page = get("/markets/futureprices")
    tok = re.search(r'csrf-token" content="([^"]+)', page)[1]
    asof, live = parse_live(get("/market-watch/live_quotes"))
    exp = [r["exp_date"] for r in post("/futureprices/filters", dict(_token=tok, select="symbol", value="STEELSCRAP", dependent="expiry_date", instr_name="FUTCOM"))]
    exp = sorted((x for x in exp if dt.datetime.strptime(x, "%d-%b-%Y").date() >= asof.date()), key=lambda x: dt.datetime.strptime(x, "%d-%b-%Y"))[:2]
    if len(exp) < 2:
        sys.exit("NCDEX lists fewer than two unexpired contracts")
    start = asof.date() - dt.timedelta(days=45)
    sp = post("/spotprices/price_graph", dict(_token=tok, symbol="STEELSCRAP", ftype=1, df=start, dt=asof.date()))
    spot = {dt.datetime.strptime(d[:10], "%d-%m-%Y").date(): p for d, p in zip(sp["dates"], sp["prices"])}
    rows, readings = [], []
    for x in exp:
        q = dict(_token=tok, draw=1, start=0, length=50, instr_name="FUTCOM", symbol="STEELSCRAP", expiry_date=x)
        q.update({"order[0][column]": 2, "order[0][dir]": "desc", "search[value]": ""})
        for i, c in enumerate(COLS):
            q.update({f"columns[{i}][data]": c, f"columns[{i}][searchable]": "true", f"columns[{i}][orderable]": "true", f"columns[{i}][search][value]": ""})
        name = dt.datetime.strptime(x, "%d-%b-%Y").strftime("%B %Y")
        h = []
        for r in post("/futureprices/get_data", q)["data"]:
            d = dt.datetime.strptime(r["date"], "%d-%b-%Y").date()
            h.append(dict(contract=name, date=d, open=n(r["price_open"]), high=n(r["price_high"]), low=n(r["price_low"]), close=n(r["price_close"]),
                          prev_close=n(r["prev_close"]), volume_t=n(r["price_vol"]), open_interest_t=n(r["open_int"]), spot=spot.get(d, ""), status="final"))
        h.sort(key=lambda r: r["date"])
        if not h:
            sys.exit(f"No NCDEX history for {name}")
        # A live row counts only when it is a newer session whose previous close is the last official close.
        L = live.get(x)
        if L and h[-1]["date"] < asof.date() and L["prev_close"] == h[-1]["close"] and min(L["open"], L["low"], L["high"], L["close"]) > 0:
            h.append(dict(contract=name, date=asof.date(), **L, volume_t="", open_interest_t="", spot=spot.get(asof.date(), ""), status="live"))
        for r in h:
            if not (r["high"] >= max(r["open"], r["close"]) and r["low"] <= min(r["open"], r["close"])):
                sys.exit(f"Inconsistent prices: {r}")
        a = h[-1]
        p = h[-2] if len(h) > 1 else None
        d = a["close"] - a["prev_close"]
        print(f"\n{name}: {a['status']} {a['date']}  price {a['close']:,.0f} | previous close {a['prev_close']:,.0f} | difference {d:+,.0f} ({d / a['prev_close'] * 100:+.2f}%)")
        print(f"  open {a['open']:,.0f}, high {a['high']:,.0f}, low {a['low']:,.0f}, range so far {a['high'] - a['low']:,.0f}")
        if p:
            print(f"  previous day {p['date']}: open {p['open']:,.0f}, high {p['high']:,.0f}, low {p['low']:,.0f}, range {p['high'] - p['low']:,.0f}, volume {p['volume_t']:,.0f} t, OI {p['open_interest_t']:,.0f} t")
        readings.append([asof.strftime("%Y-%m-%d %H:%M"), name, a["date"], a["status"], a["close"], a["prev_close"], d])
        rows += h[-15:]
    ls = max(spot)
    print(f"\nSpot Mandi Gobindgarh {spot[ls]:,.0f} ({ls}); NCDEX time {asof:%d %b %Y, %I:%M %p} IST")
    if not any(r["status"] == "live" for r in rows):
        print("NOTE: no new session yet (before the first trade, weekend or holiday). Showing the last completed session.")
    fmt = lambda v: f"{v:g}" if isinstance(v, float) else v
    out = HERE / "data" / f"ncdex_steel_scrap_{asof:%Y-%m-%d}.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, "contract date open high low close prev_close volume_t open_interest_t spot status".split())
        w.writeheader()
        w.writerows({k: fmt(v) for k, v in r.items()} for r in rows)
    log = HERE / "data" / "ncdex_intraday.csv"
    old = log.read_text() if log.exists() else "ncdex_time_ist,contract,session,status,price,prev_close,difference\n"
    for r in readings:
        s = ",".join(str(fmt(v)) for v in r) + "\n"
        if s not in old:
            old += s
    log.write_text(old)
    today = [l for l in old.splitlines()[1:] if l.startswith(f"{asof:%Y-%m-%d}")]
    print("\nReadings today:\n" + "\n".join(today))
    if "--volume" in sys.argv:
        volume_today(exp, asof.date())
    subprocess.run([sys.executable, str(HERE / "ncdex_scrap_chart.py"), str(out), f"{asof:%d %b %Y, %I:%M %p} IST"], check=True)


if __name__ == "__main__":
    main()
