#!/usr/bin/env python3
"""Usage: append_rows.py <workbook.xlsx> <pending.json> <out.xlsx>

Appends entries added on the website to the master workbook as new rows.
pending.json is a list of {"id","list","data","added_by","created_at"}; list is "guests" or "pipeline".
Only appends: no existing cell is changed. Values are written as plain text, never as formulas.
An entry already written by an earlier run (same name and same "Added on the site" stamp) is skipped.
Prints one JSON line: {"appended":[ids],"skipped":[ids],"rows":{"guests":n,"pipeline":n}}.
"""
import sys, json, copy, datetime
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter, range_boundaries

src, pend, out = sys.argv[1], sys.argv[2], sys.argv[3]
SHEET = {"guests": ("Guest list", "Name", "Source of name"), "pipeline": ("Global Bridge pipeline", "Company", "Notes")}
entries = json.load(open(pend))
wb = load_workbook(src)
res = {"appended": [], "skipped": [], "rows": {}}

def stamp(e):
    d = str(e.get("created_at") or "")[:10]
    try: d = datetime.date.fromisoformat(d).strftime("%-d %b %Y")
    except ValueError: d = ""
    return "Added on the site by " + str(e.get("added_by") or "someone").strip() + (", " + d if d else "")

def last_data_row(ws):
    r = ws.max_row
    while r > 1 and not any(c.value not in (None, "") for c in ws[r]): r -= 1
    return r

for key, (name, first, stampcol) in SHEET.items():
    ws = wb[name]
    head = {str(c.value).strip(): c.column for c in ws[1] if c.value}
    ncol = max(head.values())
    last = last_data_row(ws)
    for e in [x for x in entries if x.get("list") == key]:
        data = {str(k).strip(): str(v).strip() for k, v in (e.get("data") or {}).items() if str(v).strip()}
        title = data.get(first)
        if not title:
            res["skipped"].append(e.get("id")); continue
        st = stamp(e)
        dup = any(str(ws.cell(row=r, column=head[first]).value or "").strip().lower() == title.lower()
                  and st in str(ws.cell(row=r, column=head[stampcol]).value or "") for r in range(2, last + 1))
        if dup:
            res["skipped"].append(e.get("id")); continue
        if key == "guests": data[stampcol] = st
        else: data[stampcol] = (data.get(stampcol, "") + " (" + st + ".)").strip()
        row = last + 1
        for col in range(1, ncol + 1):                       # same look as the row above
            a, b = ws.cell(row=last, column=col), ws.cell(row=row, column=col)
            if last > 1 and a.has_style: b._style = copy.copy(a._style)
        if last > 1 and ws.row_dimensions[last].height: ws.row_dimensions[row].height = ws.row_dimensions[last].height
        for k, v in data.items():
            if k in head:
                c = ws.cell(row=row, column=head[k]); c.value = v[:2000]; c.data_type = "s"
        last = row
        res["appended"].append(e.get("id"))
    # keep the filter and the dropdowns covering the new rows
    if ws.auto_filter.ref:
        c1, r1, c2, r2 = range_boundaries(ws.auto_filter.ref)
        if last > r2: ws.auto_filter.ref = f"{get_column_letter(c1)}{r1}:{get_column_letter(c2)}{last}"
    for dv in ws.data_validations.dataValidation:
        parts = []
        for rng in str(dv.sqref).split():
            c1, r1, c2, r2 = range_boundaries(rng)
            parts.append(f"{get_column_letter(c1)}{r1}:{get_column_letter(c2)}{max(r2, last + 50)}" if r2 < last + 10 else rng)
        dv.sqref = type(dv.sqref)(" ".join(parts))
    res["rows"][key] = last - 1

wb.save(out)
print(json.dumps(res))
