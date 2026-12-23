#!/usr/bin/env python3
"""Render Quicksteel Market Watch PNGs from a verified data file.

Usage: python3 automation/market_watch/render.py automation/market_watch/data/2026-12-23.json

Each row holds `price` and `prev`; change and % are calculated here, never typed in.
`pct` is allowed only when the source publishes a % but no previous price.
`text` replaces the price for ranges or unavailable data.
"""
import html, json, subprocess, sys
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
e = html.escape


def q(v, dp):
    return D(str(v)).quantize(D(1).scaleb(-dp), ROUND_HALF_UP)


def inr(n):  # Indian digit grouping
    s = str(n)
    if len(s) <= 3:
        return s
    h, t = s[:-3], s[-3:]
    parts = []
    while h:
        parts.insert(0, h[-2:])
        h = h[:-2]
    return ",".join(parts + [t])


def money(v, r):
    dp = r.get("dp", 2)
    s = inr(q(v, 0)) if r.get("indian") else f"{q(v, dp):,}"
    return f'{r.get("cur", "")}{s}'


def move(r):
    if "prev" in r:
        ch = D(str(r["price"])) - D(str(r["prev"]))
        pct = q(ch / D(str(r["prev"])) * 100, 2)
        dp = r.get("chdp", r.get("dp", 2))
        a = inr(q(abs(ch), 0)) if r.get("indian") else f"{q(abs(ch), dp):,}"
        sign = "+" if ch > 0 else "−" if ch < 0 else ""
        label = f"{sign}{a} ({sign}{abs(pct)}%)"
    elif "pct" in r:
        ch = pct = D(str(r["pct"]))
        sign = "+" if ch > 0 else "−"
        label = f'{sign}{abs(pct)}%'
    else:
        return "", None
    cls, arrow = ("up", "▲") if ch > 0 else ("dn", "▼") if ch < 0 else ("eq", "■")
    return f'<div class="ch {cls}">{arrow} {label}{" " + e(r["chnote"]) if r.get("chnote") else ""}</div>', label


def row(r, log):
    price = e(r["text"]) if "text" in r else money(r["price"], r)
    m, label = move(r)
    log.append(f'  {r["name"]:<30} {price:<22} {label or "-":<24} {r.get("asof", "")}')
    return (f'<div class="row"><div class="l"><b>{e(r["name"])}</b><span>{e(r.get("sub", ""))}</span>'
            f'<span class="asof">{e(r.get("asof", ""))}</span></div>'
            f'<div class="r"><div class="p{" na" if r.get("na") else ""}">{price}</div>{m}</div></div>')


def section(s, log):
    log.append(f'[{s["title"]}]')
    return (f'<section style="flex:{s.get("flex", "0 0 auto")}"><h2>{e(s["title"])}<i>{e(s.get("unit", ""))}</i></h2>'
            + "".join(row(r, log) for r in s.get("rows", []))
            + "".join(f'<p class="why">{t}</p>' for t in s.get("why", [])) + "</section>")


def banner(kind):
    """Drawn industrial banner; used when no photograph is available."""
    p = HERE / "banners" / f"{kind}.png"
    if p.exists():
        return f'<img class="bn" src="{p.as_uri()}">'
    o = ['<svg class="bn" viewBox="0 0 1080 190" preserveAspectRatio="xMidYMid slice"><defs>'
         '<linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d2a50"/><stop offset=".62" stop-color="#b5631c"/><stop offset="1" stop-color="#ffc85a"/></linearGradient>'
         '<radialGradient id="c"><stop offset="0" stop-color="#0a1626"/><stop offset=".28" stop-color="#0a1626"/><stop offset=".32" stop-color="#8fa3b8"/><stop offset=".6" stop-color="#4f6277"/><stop offset=".64" stop-color="#a9bacb"/><stop offset="1" stop-color="#3b4c60"/></radialGradient>'
         '<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe38a"/><stop offset="1" stop-color="#b57a10"/></linearGradient>'
         '<linearGradient id="v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2f5f8"/><stop offset="1" stop-color="#7d8a98"/></linearGradient></defs>'
         '<rect width="1080" height="190" fill="url(#s)"/>']
    a = o.append
    if kind == "metals":
        a('<rect width="1080" height="190" fill="#0a1f3c"/><path d="M0 150L120 120 230 135 360 80 480 100 610 50 740 78 880 30 1080 55" fill="none" stroke="#ffc400" stroke-opacity=".35" stroke-width="4"/>')
        for x0, f in ((150, "g"), (610, "v")):
            for r_, n in ((0, 4), (1, 3), (2, 2)):
                for k in range(n):
                    x, y = x0 + r_ * 42 + k * 84, 138 - r_ * 40
                    a(f'<path d="M{x+10} {y}h60l12 36h-84z" fill="url(#{f})" stroke="#0a1f3c" stroke-width="2"/>')
        a('<rect y="174" width="1080" height="16" fill="#06142a"/>')
        return "".join(o) + "</svg>"
    dark = "#0a1a30"
    for x, h in ((40, 95), (85, 120), (130, 80)):
        a(f'<rect x="{x}" y="{170-h}" width="18" height="{h}" fill="{dark}"/><ellipse cx="{x+26}" cy="{160-h}" rx="30" ry="9" fill="#fff" opacity=".18"/><ellipse cx="{x+58}" cy="{148-h}" rx="44" ry="11" fill="#fff" opacity=".12"/>')
    a(f'<path d="M200 170V70l14-28h34l14 28v100zM170 170V110h30v60zM262 95l70 75h-14l-56-60z" fill="{dark}"/><path d="M290 170V120l30-16v16l30-16v16l30-16v16l30-16v66z" fill="{dark}"/><g fill="#ffc400" opacity=".85"><rect x="304" y="134" width="14" height="9"/><rect x="334" y="134" width="14" height="9"/><rect x="364" y="134" width="14" height="9"/></g>')
    if kind == "scrap":
        pts = " ".join(f"{430+i*17},{170-min(i,23-i)*8-(i*7%13)}" for i in range(24))
        a(f'<polygon points="430,175 {pts} 830,175" fill="#22344b"/>')
        for i in range(70):
            x, y = 470 + (i * 53) % 310, 0
            y = 168 - (i * 29) % max(8, int(85 - abs(x - 625) * .5))
            a(f'<rect x="{x}" y="{y}" width="{8+i%4*5}" height="5" fill="{("#8fa3b8","#b5631c","#5b6f86","#d08a3c")[i%4]}" transform="rotate({i*41%180} {x} {y})"/>')
        a(f'<path d="M860 170v-22h56v22zM880 148l-96-104 6-6 106 106zM786 40v26m-12 14l12-14 12 14" stroke="{dark}" stroke-width="7" fill="{dark}"/>')
        for r_ in range(3):
            for k in range(5 - r_):
                a(f'<rect x="{940+k*26+r_*13}" y="{152-r_*22}" width="22" height="20" fill="#e2701d" stroke="#6b2b08" stroke-width="2"/>')
    else:
        for x, r_ in ((470, 38), (548, 38), (626, 38), (509, 34), (587, 34)):
            y = 132 if r_ == 38 else 72
            a(f'<circle cx="{x}" cy="{y}" r="{r_}" fill="url(#c)"/>')
        a(f'<path d="M690 172l60-52 34 24 44-40 70 68z" fill="#5a2714"/><path d="M850 140h210l-22 34H872z" fill="{dark}"/><rect x="1000" y="106" width="32" height="34" fill="#e8edf3"/><path d="M880 140V84h8v56M880 88l70-22M930 140V84h8v56" stroke="{dark}" stroke-width="6" fill="none"/>')
    a('<rect y="172" width="1080" height="18" fill="#071B35"/>')
    return "".join(o) + "</svg>"


CSS = "".join(f'@font-face{{font-family:B;font-weight:{w};src:url({(HERE/"fonts"/f"BarlowCondensed-{w}.ttf").as_uri()})}}' for w in (500, 600, 700, 800)) + """
*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;font-family:B;font-weight:500;color:#0c1a2c;background:#FFFDF6}
#pg{width:1080px;display:flex;flex-direction:column;overflow:hidden}
header{background:#071B35;color:#fff;padding:22px 36px 18px;display:flex;justify-content:space-between;align-items:center;border-bottom:8px solid #FFC400}
.br{font-weight:800;font-size:40px;color:#FFC400;letter-spacing:5px;line-height:1}.mt{font-weight:800;font-size:72px;line-height:.98}
.dt{text-align:right;font-weight:600;font-size:27px;line-height:1.25}.dt b{font-size:42px;font-weight:800;color:#FFC400;display:block}
.bn{display:block;width:1080px;height:170px;object-fit:cover}
.hl{padding:16px 36px 12px}.hl h1{font-weight:800;font-size:52px;line-height:1.02}.hl p{font-size:28px;line-height:1.16;margin-top:6px;color:#33445a}
.cols{flex:1;display:flex;gap:26px;padding:4px 36px 10px}.col{flex:1;min-width:0;display:flex;flex-direction:column;gap:12px}
h2{background:#FFC400;color:#071B35;font-weight:800;font-size:32px;padding:4px 14px;display:flex;justify-content:space-between;align-items:center;text-transform:uppercase;line-height:1.2}h2 i{font-style:normal;font-weight:600;font-size:23px;text-transform:none}
.row{display:flex;justify-content:space-between;gap:8px;padding:8px 4px;border-bottom:2px solid #d9dde2}.l{min-width:0}
.l b{font-weight:700;font-size:32px;line-height:1.05;display:block}.l span{display:block;font-size:23px;line-height:1.12;color:#4a596b}.l .asof{color:#666}
.r{text-align:right;white-space:nowrap}.p{font-weight:800;font-size:41px;line-height:1.02}.p.na{font-size:27px;color:#666;font-weight:700}
.ch{font-weight:700;font-size:26px;line-height:1.15}.up{color:#008A35}.dn{color:#D71920}.eq{color:#666}
.why{font-size:26px;line-height:1.17;padding:8px 4px 0}.why b,.w li b{font-weight:700}
.w{margin:0 36px 14px;background:#071B35;color:#fff;border-left:12px solid #FFC400;padding:14px 22px}.w h3{color:#FFC400;font-weight:800;font-size:35px;line-height:1.1;margin-bottom:5px}
.w li{list-style:none;font-size:27px;line-height:1.17;padding:4px 0 4px 24px;position:relative}.w li:before{content:"";position:absolute;left:0;top:15px;width:11px;height:11px;background:#FFC400}
footer{background:#071B35;color:#dfe6ee;padding:13px 36px 15px;font-size:22px;line-height:1.2}footer b{color:#FFC400;font-weight:700}
"""


def main():
    data = json.loads(Path(sys.argv[1]).read_text())
    out = HERE / "output" / data["date_iso"]
    out.mkdir(parents=True, exist_ok=True)
    jobs = []
    for pg in data["pages"]:
        log = [f'== {pg["file"]}']
        cols = "".join(f'<div class="col">{"".join(section(s, log) for s in c)}</div>' for c in pg["columns"])
        doc = (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div id="pg" style="height:{pg["height"]}px">'
               f'<header><div><div class="br">QUICKSTEEL</div><div class="mt">MARKET WATCH</div></div><div class="dt"><b>{e(data["date"])}</b>{e(data["edition"])}<br>{e(pg["tag"])}</div></header>'
               f'{banner(pg["banner"])}<div class="hl"><h1>{e(pg["headline"])}</h1><p>{e(pg["sub"])}</p></div><div class="cols">{cols}</div>'
               f'<div class="w"><h3>{e(pg["watch_title"])}</h3><ul>{"".join(f"<li>{t}</li>" for t in pg["watch"])}</ul></div>'
               f'<footer>{pg["footer"]}<br><b>{e(data["company"])}</b></footer></div>')
        h = out / (pg["file"] + ".html")
        h.write_text(doc)
        jobs.append([str(h), str(out / (pg["file"] + ".png")), pg["height"]])
        print("\n".join(log))
    js = """const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();let bad=0;
for(const[h,o,H]of JSON.parse(process.argv[1])){for(const[s,x]of[[1,''],[2,'_2x']]){const p=await b.newPage({viewport:{width:1080,height:H},deviceScaleFactor:s});
await p.goto('file://'+h);await p.evaluate(()=>document.fonts.ready);
if(s==1){const r=await p.evaluate(()=>{const g=document.querySelector('#pg'),f=document.querySelector('footer').getBoundingClientRect(),c=document.querySelector('.cols').getBoundingClientRect(),w=document.querySelector('.w').getBoundingClientRect();
const cb=Math.max(...[...document.querySelectorAll('.col>section:last-child')].map(x=>x.getBoundingClientRect().bottom));
const wide=[...document.querySelectorAll('.row')].filter(x=>x.scrollWidth>x.clientWidth+1||x.querySelector('.l').getBoundingClientRect().right>x.querySelector('.r').getBoundingClientRect().left).map(x=>x.innerText);
return{over:g.scrollHeight-g.clientHeight,footer:f.bottom,spare:Math.round(w.top-cb),wide}});console.log(o.split('/').pop(),JSON.stringify(r));if(r.over>0||r.spare<0||r.wide.length)bad=1}
await p.screenshot({path:o.replace('.png',x+'.png')});await p.close()}}await b.close();process.exit(bad)})()"""
    r = subprocess.run(["node", "-e", js, json.dumps(jobs)])
    for h, *_ in jobs:
        Path(h).unlink()
    sys.exit(r.returncode and "LAYOUT PROBLEM: text overflows or overlaps; shorten it and re-render")


if __name__ == "__main__":
    main()
