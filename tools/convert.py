#!/usr/bin/env python3
"""Convert a Claude Docs prose read (the saved tool-result JSON, or raw <doc> XML) to an HTML fragment.
Usage: convert.py <input> > out.html ; prints the doc rev to stderr."""
import sys, json, html
import xml.etree.ElementTree as ET

def load(path):
    raw = open(path, encoding="utf-8").read()
    rev = None
    if raw.lstrip().startswith("["):
        text = json.loads(raw)[0]["text"]
        inner, _ = json.JSONDecoder().raw_decode(text)
        raw, rev = inner["data"]["xml"], inner["data"]["rev"]
    elif raw.lstrip().startswith("{"):
        inner, _ = json.JSONDecoder().raw_decode(raw)
        raw, rev = inner["data"]["xml"], inner["data"]["rev"]
    return ET.fromstring(raw), rev

INLINE = {"bold": "strong", "italic": "em", "code": "code", "strike": "s", "underline": "u"}

def inline(e):
    out = html.escape(e.text or "")
    for c in e:
        if c.tag == "link":
            href = c.get("href", "")
            ok = href.startswith(("http://", "https://", "mailto:"))
            body = inline(c)
            out += f'<a href="{html.escape(href, True)}" target="_blank" rel="noopener">{body}</a>' if ok else body
        elif c.tag in INLINE:
            out += f"<{INLINE[c.tag]}>{inline(c)}</{INLINE[c.tag]}>"
        elif c.tag == "date":
            out += html.escape(c.get("value", ""))
        elif c.tag == "mention":
            out += html.escape(c.get("name", ""))
        else:
            out += inline(c)
        out += html.escape(c.tail or "")
    return out

def block(e):
    t = e.tag
    if t == "paragraph":
        h = e.get("heading")
        body = inline(e)
        if h:
            lvl = min(int(h), 5)
            return f"<h{lvl}>{body}</h{lvl}>"
        return f"<p>{body}</p>" if body.strip() else ""
    if t == "list":
        kind = e.get("kind", "bullet")
        tag = "ol" if kind == "ordered" else "ul"
        cls = ' class="check"' if kind == "check" else ""
        items = ""
        for li in e:
            done = ' class="done"' if li.get("checked") == "true" else ""
            items += f"<li{done}>" + "".join(block(c) for c in li) + "</li>"
        return f"<{tag}{cls}>{items}</{tag}>"
    if t == "table":
        rows = ""
        for r in e:
            cells = ""
            for c in r:
                ct = "th" if c.get("header") == "true" else "td"
                cells += f"<{ct}>" + "".join(block(x) for x in c) + f"</{ct}>"
            rows += f"<tr>{cells}</tr>"
        return f'<div class="tw"><table>{rows}</table></div>'
    if t == "blockquote":
        return "<blockquote>" + "".join(block(c) for c in e) + "</blockquote>"
    return "".join(block(c) for c in e) if len(e) else (f"<p>{inline(e)}</p>" if (e.text or "").strip() else "")

root, rev = load(sys.argv[1])
blocks = list(root)
title = ""
if blocks and blocks[0].get("heading") == "1":
    title = "".join(blocks[0].itertext())
    blocks = blocks[1:]
    if blocks and blocks[0].find("date") is not None:
        blocks = blocks[1:]
print(json.dumps({"title": title, "rev": rev, "html": "".join(block(b) for b in blocks)}, ensure_ascii=False))
