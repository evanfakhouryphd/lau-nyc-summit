#!/usr/bin/env python3
"""Usage: xlsx2lists.py <workbook.xlsx> <out lists.json>
Reads the 'Guest list' and 'Global Bridge pipeline' sheets of the master Excel workbook and writes the hub's lists.json.
sheetRevision is the file's sha256, so a changed file is detected by comparing it with meta.json."""
import sys, json, hashlib, datetime
from openpyxl import load_workbook
src, out = sys.argv[1], sys.argv[2]
wb = load_workbook(src, data_only=True, read_only=True)
def val(v):
    if v is None: return None
    if isinstance(v, (datetime.datetime, datetime.date)): return v.strftime("%Y-%m-%d")
    if isinstance(v, float) and v.is_integer(): v = int(v)
    s = str(v).strip()
    return s or None
def table(name):
    rows = [[val(c) for c in r] for r in wb[name].iter_rows(values_only=True)]
    head = rows[0]
    n = max(i for i, h in enumerate(head) if h) + 1
    cols = [h or f"Column {i+1}" for i, h in enumerate(head[:n])]
    body = [r[:n] + [None] * (n - len(r[:n])) for r in rows[1:]]
    body = [r for r in body if any(r)]
    return {"cols": cols, "rows": body}
def choices(name):
    """Dropdown lists set on the sheet's columns, keyed by column header."""
    from openpyxl.utils import range_boundaries
    ws = load_workbook(src)[name]
    out = {}
    for dv in ws.data_validations.dataValidation:
        f = dv.formula1 or ""
        if dv.type != "list" or not (f.startswith('"') and f.endswith('"')): continue
        for rng in str(dv.sqref).split():
            head = ws.cell(row=1, column=range_boundaries(rng)[0]).value
            if head: out[str(head).strip()] = [x.strip() for x in f[1:-1].split(",") if x.strip()]
    return out
d = {"sheetRevision": hashlib.sha256(open(src, "rb").read()).hexdigest(),
     "guests": table("Guest list"), "pipeline": table("Global Bridge pipeline")}
try: d["choices"] = {"guests": choices("Guest list"), "pipeline": choices("Global Bridge pipeline")}
except Exception as e: print("dropdown lists not read:", e)
json.dump(d, open(out, "w"), ensure_ascii=False)
print("guests", len(d["guests"]["rows"]), "x", len(d["guests"]["cols"]), "| pipeline", len(d["pipeline"]["rows"]), "x", len(d["pipeline"]["cols"]), "|", d["sheetRevision"][:12])
