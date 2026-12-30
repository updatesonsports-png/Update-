#!/usr/bin/env python3
"""NCDEX Steel Scrap candlestick chart (two contracts, same price scale).

Usage: python3 ncdex_scrap_chart.py data/ncdex_steel_scrap_2026-12-23.csv "23 Dec 2026, 01:28 PM IST"
CSV columns: contract,date,open,high,low,close,prev_close,volume_t,open_interest_t,spot,status
status is "final" or "live" (live rows: close = last traded price, volume/OI blank).
"""
import csv, sys, subprocess
from datetime import date
from pathlib import Path
HERE = Path(__file__).resolve().parent
face = "".join(f"@font-face{{font-family:B;font-weight:{w};src:url('{(HERE/'fonts'/f'BarlowCondensed-{w}.ttf').as_uri()}')}}" for w in (500, 600, 700, 800))


def inr(n):
    s = f"{abs(int(round(n)))}"
    return s if len(s) < 4 else (s[:-5] + "," if len(s) > 5 else "") + s[-5:-3] + "," + s[-3:]


def js_shot(page, png, height):
    src = Path(png).with_suffix(".html")
    src.write_text(page)
    js = """const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:+process.argv[3]},deviceScaleFactor:2});
await p.goto('file://'+process.argv[1]);await p.evaluate(()=>document.fonts.ready);
const o=await p.evaluate(h=>[document.documentElement.scrollHeight-h,document.documentElement.scrollWidth-1080],+process.argv[3]);
await p.screenshot({path:process.argv[2]});await b.close();if(o[0]>0||o[1]>0){console.error('LAYOUT PROBLEM overflow',o);process.exit(1)}})()"""
    subprocess.run(["node", "-e", js, str(src), str(png), str(height)], check=True)
    print(png)


def main():
    src, asof = Path(sys.argv[1]), sys.argv[2]
    rows = list(csv.DictReader(src.open()))
    cons = list(dict.fromkeys(r["contract"] for r in rows))
    NAVY, GOLD, UP, DN, GREY = "#071B35", "#FFC400", "#008A35", "#D71920", "#666666"
    f = lambda r, k: float(r[k])
    day = lambda s: f"{date.fromisoformat(s):%-d %b}"
    lo = min(min(f(r, "low"), float(r["spot"] or 9e9)) for r in rows) // 500 * 500
    hi = -(-max(max(f(r, "high"), float(r["spot"] or 0)) for r in rows) // 500) * 500
    vmax = max(float(r["volume_t"] or 0) for r in rows)
    W, X0, X1, PH, VH = 1000, 10, 900, 330, 60

    def panel(c):
        rs = [r for r in rows if r["contract"] == c]
        step = (X1 - X0) / len(rs)
        x = lambda i: X0 + step * (i + .5)
        y = lambda p: 12 + (hi - p) / (hi - lo) * (PH - 24)
        s = []
        t = lo
        while t <= hi:
            s.append(f'<line x1="{X0}" x2="{X1}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="#E3E6EB"/>'
                     f'<text x="{X1+10}" y="{y(t)+7:.1f}" class="ax">{inr(t)}</text>')
            t += 1000
        vb = PH + 34 + VH
        for i, r in enumerate(rs):
            o, h, l, cl = (f(r, k) for k in ("open", "high", "low", "close"))
            col = UP if cl >= o else DN
            top, bot = y(max(o, cl)), y(min(o, cl))
            s.append(f'<line x1="{x(i):.1f}" x2="{x(i):.1f}" y1="{y(h):.1f}" y2="{y(l):.1f}" stroke="{col}" stroke-width="2.5"/>'
                     f'<rect x="{x(i)-13:.1f}" y="{top:.1f}" width="26" height="{max(bot-top,3):.1f}" rx="2" '
                     f'fill="{"#fff" if cl >= o else col}" stroke="{col}" stroke-width="2.5"/>')
            if r["status"] == "final":
                vh = f(r, "volume_t") / vmax * VH
                s.append(f'<rect x="{x(i)-13:.1f}" y="{vb-vh:.1f}" width="26" height="{vh:.1f}" rx="3" fill="#8A97A8"/>')
            else:
                s.append(f'<text x="{x(i):.1f}" y="{vb-6}" class="dt" text-anchor="middle">live</text>')
            s.append(f'<text x="{x(i):.1f}" y="{vb+24}" class="dt" text-anchor="middle">{day(r["date"])}</text>')
        sp = [(x(i), y(float(r["spot"]))) for i, r in enumerate(rs) if r["spot"]]
        s.append(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in sp)}" fill="none" stroke="{NAVY}" stroke-width="2.5" stroke-dasharray="7 5"/>')
        s.append(f'<line x1="{X0}" x2="{X1}" y1="{vb}" y2="{vb}" stroke="#B9C0CA"/><text x="{X0}" y="{PH+24}" class="dt">Volume, tonnes a day (highest {inr(max(float(r["volume_t"] or 0) for r in rs))})</text>')
        L = rs[-1]; last, prev = f(L, "close"), f(L, "prev_close"); d = last - prev
        fin = [r for r in rs if r["status"] == "final"][-1]
        cls, a, sg = ("up", "▲", "+") if d > 0 else ("dn", "▼", "−") if d < 0 else ("", "■", "")
        st = "".join(f"<div><b>{v}</b>{k}</div>" for k, v in [("Open", inr(f(L, "open"))), ("High", inr(f(L, "high"))), ("Low", inr(f(L, "low"))),
            ("Previous close", inr(prev)), (f"Open interest, {day(fin['date'])}", inr(f(fin, "open_interest_t")) + " t")])
        # A contract with no trade yet while another is live must not look like today's price.
        stale = "" if rs[-1]["status"] == "live" or not any(r["status"] == "live" for r in rows) else f' <span style="font-size:.6em;color:#D71920">{day(rs[-1]["date"])} close, no trade yet today</span>'
        return f'''<section><div class="h"><h2>{c}{stale}</h2><div class="p">₹{inr(last)}<i>/tonne</i></div>
    <div class="c {cls}">{a} {sg}{inr(d)} ({sg}{abs(d)/prev*100:.2f}%)</div></div>
    <svg viewBox="0 0 {W} {vb+32}" width="{W}">{"".join(s)}</svg><div class="st">{st}</div></section>'''

    note = ("Last candle is the live session at the time shown, not a close. " if any(r["status"] == "live" for r in rows)
            else f"No new session yet: latest prices are the {day(rows[-1]['date'])} close. ")
    page = f'''<meta charset="utf-8"><style>{face}*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1620px;background:#fff;font:500 24px B;color:{NAVY};display:flex;flex-direction:column}}
    header{{background:{NAVY};color:#fff;padding:26px 40px;border-bottom:8px solid {GOLD}}}header b{{font:800 34px B;color:{GOLD};letter-spacing:2px}}h1{{font:800 62px/1.05 B}}header p{{font-size:26px}}
    main{{flex:1;padding:12px 40px;display:flex;flex-direction:column;justify-content:space-evenly}}.h{{display:flex;align-items:baseline;gap:22px}}h2{{font:800 40px B;flex:1}}.p{{font:800 50px B}}.p i{{font:500 24px B;color:{GREY}}}
    .c{{font:700 32px B}}.up{{color:{UP}}}.dn{{color:{DN}}}.ax{{font:500 21px B;fill:{GREY}}}.dt{{font:500 19px B;fill:{GREY}}}
    .st{{display:flex;justify-content:space-between;border-top:2px solid #E3E6EB;padding-top:8px;color:{GREY};font-size:21px}}.st b{{display:block;font:700 28px B;color:{NAVY}}}
    .k{{display:flex;gap:30px;align-items:center;font-size:22px}}.k span{{display:flex;gap:9px;align-items:center}}footer{{background:#F2F4F7;padding:14px 40px;font-size:20px;color:{GREY}}}</style>
    <header><b>QUICKSTEEL</b><h1>NCDEX STEEL SCRAP FUTURES</h1><p>HMS 80:20, Mandi Gobindgarh | ₹ per tonne | {asof}</p></header>
    <main><div class="k"><span><svg width="18" height="24"><rect x="2" y="2" width="14" height="20" fill="#fff" stroke="{UP}" stroke-width="3"/></svg>Closed above open</span>
    <span><svg width="18" height="24"><rect x="2" y="2" width="14" height="20" fill="{DN}" stroke="{DN}" stroke-width="3"/></svg>Closed below open</span>
    <span><svg width="46" height="8"><line x2="46" y1="4" y2="4" stroke="{NAVY}" stroke-width="3" stroke-dasharray="7 5"/></svg>Spot price, Mandi Gobindgarh</span></div>{"".join(panel(c) for c in cons)}</main>
    <footer>Source: NCDEX futures prices, live quotes and spot prices. {note}Change is against the previous close.</footer>'''
    out = HERE / "output" / src.stem
    out.mkdir(parents=True, exist_ok=True)
    js_shot(page, out / "ncdex_steel_scrap.png", 1620)


if __name__ == "__main__":
    main()
