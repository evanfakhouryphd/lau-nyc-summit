#!/usr/bin/env python3
"""Usage: apply_edits.py <workbook.xlsx> <edits.json> <out.xlsx>

Writes row edits made by the admin on the website into the master workbook.
edits.json is a list of {"id","list","k1","k2","data"}; list is "guests" or "pipeline".
k1 and k2 are the row's values when it was edited: Name + "Organization and role" for guests,
Company + "Founder(s)" for the pipeline. Only the cells named in "data" are changed, in the first
row that matches both keys. No row is added, moved or deleted. Values are written as plain text
(a YYYY-MM-DD value in a date cell stays a date), never as formulas.
Prints one JSON line: {"applied":[ids],"not_found":[ids],"cells":n}.
"""
import sys, json, datetime
from openpyxl import load_workbook

src, edits_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
SHEET = {"guests": ("Guest list", "Name", "Organization and role"), "pipeline": ("Global Bridge pipeline", "Company", "Founder(s)")}
edits = json.load(open(edits_path))
wb = load_workbook(src)
res = {"applied": [], "not_found": [], "cells": 0}
norm = lambda v: "" if v is None else str(v).strip()

for e in edits:
    spec = SHEET.get(e.get("list"))
    if not spec or not isinstance(e.get("data"), dict):
        res["not_found"].append(e.get("id")); continue
    ws = wb[spec[0]]
    head = {str(c.value).strip(): c.column for c in ws[1] if c.value}
    k1, k2 = norm(e.get("k1")), norm(e.get("k2"))
    row = next((r for r in range(2, ws.max_row + 1)
                if norm(ws.cell(row=r, column=head[spec[1]]).value) == k1 and norm(ws.cell(row=r, column=head[spec[2]]).value) == k2), None)
    if row is None or not k1:
        res["not_found"].append(e.get("id")); continue
    for k, v in e["data"].items():
        k = str(k).strip()
        if k not in head or k.startswith("_"): continue
        c = ws.cell(row=row, column=head[k]); v = norm(v)[:4000]
        if v == "":
            c.value = None
        elif isinstance(c.value, (datetime.date, datetime.datetime)):
            try: c.value = datetime.datetime.fromisoformat(v[:10])
            except ValueError: c.value = v; c.data_type = "s"
        else:
            c.value = v; c.data_type = "s"
        res["cells"] += 1
    res["applied"].append(e.get("id"))

wb.save(out)
print(json.dumps(res))
