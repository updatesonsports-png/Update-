# Quicksteel Daily Market Watch: runbook

Runs every day at 6:00 AM IST and on "update today's report/image", "update latest rates",
"refresh market data" or "create updated Quicksteel creative". The user's master prompt of
23 Dec 2026 governs; this file condenses it and records what works in practice.

## Every run
1. Take the time from `TZ=Asia/Kolkata date`. Research afresh; never reuse an old price as today's.
2. Collect sections A–G below plus steel news from the last 24 hours, and check each publication date.
3. Verify, then write `data/YYYY-MM-DD.json` (copy the latest file's structure; `edition` is
   "Morning Edition", or "Updated Edition" for intraday runs) and `reports/YYYY-MM-DD.md`.
4. `python3 automation/market_watch/render.py automation/market_watch/data/YYYY-MM-DD.json`.
   It calculates every change and fails on overflow. Open all three PNGs and compare each number,
   sign, unit, contract month, date and source with the report. Fix and re-render before delivery.
5. Send the PNGs and the report in this chat with SendUserFile, then a short summary against the
   previous session. Commit the data and report, and push the working branch.
6. Never send or publish anything outside this chat without the user's explicit permission.

## What to collect
- Crude: WTI and Brent (same contract month as the previous settlement), reasons, OPEC+, API/EIA stocks.
- Iron ore: SGX (USD/t) and Dalian (CNY/t), contract month; port stocks, restocking, hot metal, Australia/Brazil supply.
- Scrap, physical: Turkey HMS 80:20 (US, EU origin); India shredded and HMS 80:20 CFR Nhava Sheva;
  Bangladesh shredded and HMS CFR Chattogram; confirmed bookings. LME scrap futures in a separate table.
- Coking coal: Australian premium HCC FOB; Dalian coking coal and coke futures. Never thermal coal.
- Steel: Shanghai HRC and rebar futures; China billet and HRC FOB; Turkey rebar FOB; production, cuts.
  State whether each is an offer, bid, deal, assessment, futures or domestic price.
- Currency: USD/INR and EUR/INR only. Never compare a market rate with an RBI/FBIL reference rate.
- Gold and silver: spot (USD/oz) and MCX (gold per 10 g, silver per kg).

## Rules that must not slip
- Same contract, grade, origin, terms and unit for every comparison; check rollover.
- Verify by a dated primary source or two independent sources. Two copies of one agency story count once.
- A price seen only in a search excerpt is YELLOW, and the report says so. Conflicts are RED and explained.
- Missing data: "Latest verified data unavailable." Never estimate. Never invent a reason for a move.
- On weekends and holidays show the last session's date.
- Exclude Pakistan everywhere, freight rates, other currencies, domestic Indian iron ore prices from the
  iron ore section, forecasts of our own, politics, ads, contact details and buy/sell advice.
- Currency impact = scrap USD price x change in USD/INR, in INR/t; not full landed cost. If the scrap price
  also moved like for like, show the combined change separately.

## Report sections
1 Highlights (five) · 2 Crude · 3 Iron ore · 4 Scrap + LME table · 5 Coking coal · 6 Steel · 7 Currency ·
8 Gold and silver · 9 News (what happened, reported reason, relevance to India, what to watch, link) ·
10 Analysis (facts separate from implications: raw materials, domestic and imported scrap, sponge, billet,
finished steel, costs, trade, currency) · 11 Verification summary (green/yellow/red). Link every source.

## What worked on 23 Dec 2026
- Readable by curl: Yahoo Finance chart API (`CLG27.NYM`, `BZG27.NYM`, `GCG27.CMX`, `SIH27.CMX`, `INR=X`,
  `EURINR=X`; roll the month codes), TradingView symbol pages (`daily_bar` plus `data_update_time`), SMM
  (news.metal.com), SteelOrbis free news, mining.com, Kitco news, Upstox, worldsteel. Use `--compressed`.
- Refuse automated reading (403): BigMint, LME, MCX, Investing.com, Business Recorder. Do not work around
  this; use WebSearch excerpts and label them.
- TradingView's `change` field can belong to a different snapshot from `daily_bar`; do not pair them blindly.
  Yahoo's `BZ=F` jumps to the next contract: always use the dated contract symbol.
- Search summaries can assign a price to the wrong country. Open the article.
- Dalian % is measured against the previous settlement, not the close.
- Banners: put real photos at `banners/plant.png`, `scrap.png`, `metals.png` (1080x170 or larger, same
  shape) and the renderer uses them in place of the drawn ones.

## NCDEX Steel Scrap futures (on request)
- Source: www.ncdex.com, symbol STEELSCRAP, HMS 80:20 Mandi Gobindgarh, INR/t. Live: `/market-watch/live_quotes`. Daily history: POST
  `/futureprices/get_data` with the page's token and cookies, `instr_name=FUTCOM`, expiry written as `20-Jan-2027`. Spot: POST `/spotprices/price_graph`.
- Volume and open interest are in tonnes. Investing.com shows a robot check; do not bypass it.
- Chart: `python3 automation/market_watch/ncdex_scrap_chart.py <csv> "<time> IST"`.
