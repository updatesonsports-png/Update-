#!/usr/bin/env python3
"""Social post (1080x1350) for NCDEX Steel Scrap futures.

Usage: python3 ncdex_post.py data/ncdex_steel_scrap_<date>.csv "23 Dec 2026" "01:45 PM" "HEADLINE"
All numbers come from the CSV written by ncdex_fetch.py; the caller must check the headline against them.
"""
import csv, subprocess, sys
from datetime import date
from html import escape
from pathlib import Path
from ncdex_scrap_chart import inr, face, js_shot

HERE = Path(__file__).resolve().parent


def main():
    src, day, time, head = Path(sys.argv[1]), *sys.argv[2:5]
    rows = list(csv.DictReader(src.open()))
    names = list(dict.fromkeys(r["contract"] for r in rows))
    by = {c: [r for r in rows if r["contract"] == c] for c in names}
    d8 = lambda s: f"{date.fromisoformat(s):%-d %b}"
    live = rows[-1]["status"] == "live"
    cards = ""
    for c in names:
        a = by[c][-1]
        now, prev, lo, hi = (float(a[k]) for k in ("close", "prev_close", "low", "high"))
        d = now - prev
        cls, ar, sg = ("up", "▲", "+") if d > 0 else ("dn", "▼", "−") if d < 0 else ("eq", "■", "")
        cards += f'''<div class="card"><h2>{c.upper()}</h2><div class="p">₹{inr(now)}</div>
<div class="c {cls}">{ar} {sg}₹{inr(d)} ({sg}{abs(d) / prev * 100:.2f}%)</div>
<dl><dt>Previous close</dt><dd>₹{inr(prev)}</dd><dt>Day low</dt><dd>₹{inr(lo)}</dd><dt>Day high</dt><dd>₹{inr(hi)}</dd></dl></div>'''
    rs = by[names[0]]
    v = [float(r["close"]) for r in rs]
    lo, hi = min(v), max(v)
    x = lambda i: 40 + i * 900 / (len(v) - 1)
    y = lambda p: 150 - (p - lo) / (hi - lo) * 100
    pts = " ".join(f"{x(i):.1f},{y(p):.1f}" for i, p in enumerate(v))
    # First label: above the point, or to its right when the line rises and would cross it.
    lx, ly = (x(0) + 30, y(v[0]) + 12) if v[1] > v[0] else (x(0) - 10, y(v[0]) - 34)
    svg = f'''<svg viewBox="0 0 1000 196" width="1000"><polyline points="{pts}" fill="none" stroke="#071B35" stroke-width="5" stroke-linejoin="round"/>
<circle cx="{x(0):.1f}" cy="{y(v[0]):.1f}" r="7" fill="#071B35"/><circle cx="{x(len(v)-1):.1f}" cy="{y(v[-1]):.1f}" r="10" fill="#FFC400" stroke="#071B35" stroke-width="4"/>
<text x="{lx:.1f}" y="{ly:.1f}">₹{inr(v[0])}</text><text x="{x(len(v)-1)+10:.1f}" y="{y(v[-1])-20:.1f}" text-anchor="end">₹{inr(v[-1])}</text>
<text class="d" x="{x(0)-10:.1f}" y="190">{d8(rs[0]["date"])}</text><text class="d" x="{x(len(v)-1)+10:.1f}" y="190" text-anchor="end">{d8(rs[-1]["date"])}{" (live)" if live else ""}</text></svg>'''
    s = [r for r in rs if r["spot"]][-1]
    page = f'''<meta charset="utf-8"><style>{face}*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1350px;font:500 26px B;color:#071B35;background:#fff;display:flex;flex-direction:column}}
header{{background:#071B35;color:#fff;padding:34px 40px 30px;border-bottom:10px solid #FFC400}}.t{{display:flex;justify-content:space-between;align-items:center;font:700 28px B}}.t b{{font:800 42px B;color:#FFC400;letter-spacing:2px}}
h1{{font:800 98px/1 B;margin:22px 0 12px;text-wrap:balance}}header p{{font-size:32px}}main{{flex:1;padding:0 40px;display:flex;flex-direction:column;justify-content:space-evenly}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:24px}}.card{{background:#F2F4F7;border-radius:10px;padding:24px 28px}}h2{{font:700 34px B}}.p{{font:800 96px/1.1 B}}.c{{font:700 40px B}}
.up{{color:#008A35}}.dn{{color:#D71920}}.eq{{color:#666}}dl{{display:grid;grid-template-columns:1fr auto;gap:4px;margin-top:16px;border-top:2px solid #D5DAE1;padding-top:12px;font-size:28px}}dt{{color:#666}}dd{{font-weight:700;text-align:right}}
h3{{font:700 32px B}}svg text{{font:700 30px B;fill:#071B35}}svg .d{{font:500 24px B;fill:#666}}.s{{display:flex;justify-content:space-between;align-items:baseline;background:#FFC400;border-radius:10px;padding:14px 28px;font:600 32px B}}.s b{{font:800 44px B}}
footer{{background:#071B35;color:#fff;padding:18px 40px;font-size:23px}}</style>
<header><div class="t"><b>QUICKSTEEL</b><span>{day} | {time} IST</span></div><h1>{escape(head)}</h1><p>NCDEX Steel Scrap Futures | HMS 80:20, Mandi Gobindgarh | per tonne</p></header>
<main><div class="g">{cards}</div><div><h3>{names[0]} contract, daily close since {d8(rs[0]["date"])}</h3>{svg}</div>
<div class="s"><span>Spot price, Mandi Gobindgarh ({d8(s["date"])})</span><b>₹{inr(float(s["spot"]))}</b></div></main>
<footer>Source: NCDEX. {"Live prices at the time shown, not closing prices. " if live else ""}Change is against the previous close. For information only.</footer>'''
    out = HERE / "output" / src.stem
    out.mkdir(parents=True, exist_ok=True)
    js_shot(page, out / "ncdex_post.png", 1350)


if __name__ == "__main__":
    main()
