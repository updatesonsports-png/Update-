#!/usr/bin/env python3
"""Fill a text message template with today's rates from the "Message Formate" sheet.

Usage:
    python3 tools/fill_message.py <sheet.xlsx> "<message name>"

The message name can be typed loosely, e.g. "TMT of 02 PM", "tmt 2pm" or
"give me text message of TMT of 02 PM".

Rates come from the TEXT MSG tab, in row order for that message. Rules:
  * blank, negative or 0 rates are left empty (only the product code is written)
  * small positive rates (< 5000, outside MCX) are kept but listed as warnings,
    because they usually mean only the change or premium was entered
"""
import re
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates" / "text_message_templates.md"
VAR = "{#var#}"


def norm(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()


def time_key(text):
    """'11:45 AM' / '02 PM' / '2pm' -> ('11:45', 'am') / ('2', 'pm')."""
    m = re.search(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)", text, re.I)
    if not m:
        return None
    h = str(int(m.group(1)))
    return (f"{h}:{m.group(2)}" if m.group(2) else h, m.group(3).lower())


def words(text):
    text = re.sub(r"(\d{1,2})(?::\d{2})?\s*(am|pm)", " ", text, flags=re.I)
    stop = {"give", "me", "text", "message", "of", "and", "msg"}
    return {w for w in re.findall(r"[a-z]+", text.lower()) if w not in stop}


def load_templates():
    out, name = {}, None
    lines = TEMPLATES.read_text().splitlines()
    i = 0
    while i < len(lines):
        if lines[i].startswith("## "):
            name = lines[i][3:].strip()
        elif lines[i].startswith("```") and name:
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            out[name] = lines[i + 1:j]
            name, i = None, j
        i += 1
    return out


def find_template(query, templates):
    qt, qw = time_key(query), words(query)
    best, score = None, -1
    for name in templates:
        if qt and time_key(name) != qt:
            continue
        s = len(qw & words(name))
        if s > score:
            best, score = name, s
    if best is None or (not qt and score == 0):
        raise SystemExit(f"No template matches '{query}'. Known: " + "; ".join(templates))
    return best


def sheet_rows(wb, template_name):
    ws = wb["TEXT MSG"]
    key = norm(template_name)
    rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[1] and norm(r[1]) == key:
            rows.append((str(r[2] or "").strip(), str(r[3] or "").strip(), r[4]))
    return rows


def sheet_date(wb):
    """Today's date as written in the source tab header (column H, e.g. 11-12-2026)."""
    v = wb["IngotScrapBilletData"]["H1"].value
    if hasattr(v, "strftime"):
        return v.strftime("%d/%m")
    m = re.match(r"(\d{1,2})[-/](\d{1,2})", str(v or ""))
    return f"{int(m.group(1)):02d}/{int(m.group(2)):02d}" if m else None


def mcx_second_silver(wb):
    """Today's rate from the second SILVER row of the MCX tab.

    The TEXT MSG sheet links SIL to the first Silver row, but GLD comes from
    the second block of MCX rows; the user chose the second Silver row too.
    """
    seen = 0
    for r in wb["MCX"].iter_rows(min_row=2, values_only=True):
        if str(r[2] or "").strip().upper() == "SILVER":
            seen += 1
            if seen == 2:
                return r[3]
    return None


def fmt(v, decimals=False):
    if isinstance(v, (int, float)) and decimals:
        return f"{v:.2f}"
    if isinstance(v, float):
        return f"{v:.2f}" if v != int(v) else str(int(v))
    return str(v)


def fill(xlsx, query):
    wb = openpyxl.load_workbook(xlsx, data_only=True)
    templates = load_templates()
    name = find_template(query, templates)
    lines = templates[name]
    rows = sheet_rows(wb, name)

    h, ap = time_key(name)
    header = f"{sheet_date(wb)} {h}{ap.upper()}"

    out, empty, warn = [], [], []
    k = 0
    section = ""
    for idx, line in enumerate(lines):
        if VAR not in line:
            if line.strip():
                section = line.strip()
            out.append(line)
            continue
        if idx == 0:
            out.append(line.replace(VAR, header))
            continue
        code = line.replace(VAR, "").strip()
        if k >= len(rows):
            warn.append(f"{section} {code}: no row in TEXT MSG")
            out.append(code)
            continue
        loc, prod, val = rows[k]
        k += 1
        if loc.upper() == "MCX" and norm(code) == "sil":
            val = mcx_second_silver(wb)
        if norm(prod) != norm(code):
            warn.append(f"{section} {code}: sheet row is '{loc} {prod}', check the order")
        num = val if isinstance(val, (int, float)) else None
        if num is None and val not in (None, ""):
            try:
                num = float(str(val).replace(",", ""))
            except ValueError:
                num = None
        if num is None or num <= 0:
            out.append(code)
            empty.append(f"{section} {code}")
            continue
        if num < 5000 and loc.upper() != "MCX":
            warn.append(f"{section} {code} = {fmt(val)} looks like only the change/premium")
        out.append(f"{code}{fmt(val, loc.upper() == 'MCX' and code not in ('GLD', 'SIL'))}")
    return name, "\n".join(out).rstrip(), empty, warn


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    name, msg, empty, warn = fill(sys.argv[1], sys.argv[2])
    print(f"# {name}\n")
    print(msg)
    if empty:
        print("\n# Left empty (blank, 0 or negative): " + ", ".join(empty))
    if warn:
        print("# Check: " + "; ".join(warn))


if __name__ == "__main__":
    main()
