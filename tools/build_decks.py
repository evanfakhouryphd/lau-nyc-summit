#!/usr/bin/env python3
"""Builds the outreach decks: one self-contained HTML page per audience in public/decks/.
Usage: python3 tools/build_decks.py     (run from the repo root)
Edit the text in DECKS below, run again, commit public/decks/."""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = open(os.path.join(ROOT, "tools", "deck_template.html"), encoding="utf-8").read()
MAIL = "engine@lau.edu.lb"

def t(s):
    """Escape, then turn *word* into the italic accent."""
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", html.escape(s, quote=False))

def eyebrow(*parts):
    return '<div class="eyebrow" data-r><i></i>' + " · ".join(html.escape(p) for p in parts) + "</div>"

def track(cards, label="", n=None):
    return (f'<div class="cards" style="--n:{n or len(cards)}">' + "".join(cards) + "</div>"
            + (f'<div class="note" data-r style="--i:6">{label}</div>' if label else ""))

def card(n, h, p="", when="", items=None, hl=False, cls=""):
    body = f"<p>{t(p)}</p>" if p else ""
    if items: body += "<ul>" + "".join(f"<li>{t(x)}</li>" for x in items) + "</ul>"
    return (f'<div class="card{" hl" if hl else ""}{cls}" data-r style="--i:{2 + int(n[-1]) if n[-1].isdigit() else 2}"><div class="chead"><span class="n">{html.escape(n)}</span>'
            + (f'<span class="when">{html.escape(when)}</span>' if when else "")
            + f"</div><h3>{t(h)}</h3>{body}</div>")

WEEKS = [
    ("Week 1 · June 8 to 13", "Calibrate and open doors", ["pitch", "setup", "hosts", "lunch", "show", "campus"]),
    ("Week 2 · June 14 to 20", "Test the offer", ["buyer", "office", "ops", "visit"]),
    ("Week 3 · June 21 to 22", "Convert and commit", ["second", "dinner", "vel"]),
]
SESS = {
    "pitch": "June 8 · Pitch calibration with US investors", "setup": "June 8 · US setup briefing: legal, IP, banking",
    "hosts": "June 8 · Welcome dinner with New York hosts", "lunch": "June 9 · Founder lunch",
    "show": "June 10 · LAU showcase in New York Tech Week", "campus": "June 11 · Partner campus or lab visit",
    "buyer": "June 14 · Buyer afternoon", "office": "June 15 · Investor office hours",
    "ops": "June 16 · Operator roundtable", "visit": "June 17 · Visit to a scaled startup",
    "second": "June 21 · Second meetings", "dinner": "June 21 · Investor dinner", "vel": "June 22 · LAU Velocity",
}
DATES = [("Jan 2027", "Dates and program confirmed", "all"), ("Feb 26", "Hosts and partners confirmed", "host"),
         ("Apr 9", "Speakers, investors and guests confirmed", "guest"), ("Apr 15", "Cohort final. Company briefs released", "brief"),
         ("June 8", "First morning in New York", "all"), ("June 22", "LAU Velocity", "all")]

def build(d):
    S = []
    M = d.get("master")
    eb = (lambda x: eyebrow(x)) if M else (lambda x: eyebrow(d["tag"], x))
    def room():
        return (eyebrow("The room", "By invitation only") + f'<h2 data-r style="--i:1">{t(d.get("room_title", "And then there is *the room.*"))}</h2>'
                f'<p class="sub wide" data-r style="--i:2">{t(d.get("room_sub", ROOM_SUB))}</p>'
                + track([card(f"0{i+1}", h, p) for i, (h, p) in enumerate(d["room"])], d.get("room_note", ""), 3 if len(d["room"]) > 4 else None))
    # 1 cover
    S.append(eyebrow("LAU SUMMIT", "New York", "June 8 to 22, 2027", "By invitation") + f'<h1 data-r style="--i:1">{t(d["cover"])}</h1>'
             f'<p class="sub wide" data-r style="--i:2">{t(d["sub"])}</p>'
             '<div class="clocklabel" data-r style="--i:3">First morning in New York</div>'
             '<div class="clock" id="clock" data-r style="--i:3"><div><b>0</b><span>Days</span></div><div><b>00</b><span>Hours</span></div><div><b>00</b><span>Minutes</span></div><div><b>00</b><span>Seconds</span></div></div>')
    # LAU Engine: vision, pipeline, progress
    S.append(eyebrow("LAU Engine", "Where these companies come from") + '<h2 data-r style="--i:1">From the classroom to New York, <em>and back.</em></h2>'
             '<p class="sub wide" data-r style="--i:2">LAU Engine is the university\'s entrepreneurship platform: one pipeline across seven schools and three campuses.</p>'
             '<div class="points">'
             '<div data-r style="--i:3"><small>01</small><b>Ideas into action</b><p>Camps, courses and hackathons give every student, in every school, a first build.</p></div>'
             '<div data-r style="--i:4"><small>02</small><b>Talent into ventures</b><p>Incubators and accelerators turn teams into funded startups.</p></div>'
             '<div data-r style="--i:5"><small>03</small><b>Partnerships into impact</b><p>Industry, universities and alumni bring real problems, mentors and capital.</p></div></div>'
             '<div class="stats sm" data-r style="--i:6"><div><b data-count="7">0</b><span>schools on one track</span></div><div><b data-count="3">0</b><span>campuses, one in New York</span></div>'
             '<div><b data-count="1000">0<sup>+</sup></b><span>founder applications a year, target</span></div><div><b data-count="50">0</b><span>startups supported a year, target</span></div></div>')
    PIPE = [("Summer camps", "High-school students build a first idea in a week.", ""), ("In the schools", "Entrepreneurship courses across seven schools.", "gt"),
            ("Pre-incubators", "Six weeks on fundamentals and mindset.", "gt"), ("Hackathons", "Teams form and build against real problems.", "gt"),
            ("Sector incubators", "Food tech, health tech, fintech, vertical AI.", "gt"), ("LAUNCH accelerator", "16 weeks. 15 startups in the first cohort.", "gt"),
            ("Global Bridge", "Online, for Lebanese founders worldwide.", ""), ("SUMMIT New York", "Two weeks each June. This invitation.", "NEW YORK")]
    S.append(eyebrow("LAU Engine", "The Full Circle pipeline") + '<h2 data-r style="--i:1">Eight steps up. <em>The last one is New York.</em></h2>'
             '<div class="stair">' + "".join(
                 f'<div class="st{" gt" if g and i < 7 else ""}{" here" if i == 7 else ""}" style="--k:{i+1}"><i data-r style="--i:{i+2}">0{i+1}</i><b data-r style="--i:{i+2}">{h}</b><span data-r style="--i:{i+2}">{p}</span><u>{g if i == 7 else ''}</u></div>'
                 for i, (h, p, g) in enumerate(PIPE)) + "</div>"
             '<div class="gtx" data-r style="--i:9"><div><small>Built on the playbook of</small><strong>Georgia Tech <em>CREATE-X®</em></strong></div>'
             '<dl><div><dt>770+</dt><dd>startups launched</dd></div><div><dt>$2.8B+</dt><dd>combined startup valuation</dd></div><div><dt>$1B+</dt><dd>Stord, launched through it in 2015</dd></div></dl>'
             '<p><b>Only at LAU in the region</b>No other university in the Middle East and North Africa runs it.</p></div>'
             '<div class="loop" data-r style="--i:10"><svg viewBox="0 0 24 24"><path d="M20 12a8 8 0 1 1-2.6-5.9M20 4v5h-5"/></svg><span><b>Full Circle:</b> founders who make it to New York come back to the pipeline as mentors.</span></div>')
    # 2 what it is
    S.append(eyebrow("What SUMMIT is") + '<h2 data-r style="--i:1">Eight companies. Two weeks. <em>One city.</em></h2>'
             '<p class="sub wide" data-r style="--i:2">Each June, LAU takes eight of its strongest startups to New York. Every founder lands with meetings booked and one commercial goal.</p>'
             '<div class="stats" data-r style="--i:3"><div><b data-count="8">0</b><span>startups, selected</span></div><div><b data-count="2">0</b><span>working weeks in New York</span></div>'
             '<div><b data-count="48">0</b><span>meetings booked before travel</span></div><div><b data-count="9">0</b><span>months of follow-through</span></div></div>')
    if M: S.append(room())
    # why you
    S.append(eb(d.get("why_eyebrow", "Why you")) + f'<h2 data-r style="--i:1">{t(d["why_title"])}</h2><div class="points">'
             + "".join(f'<div data-r style="--i:{i+2}"><small>0{i+1}</small><b>{t(h)}</b><p>{t(p)}</p></div>' for i, (h, p) in enumerate(d["why"])) + "</div>")
    if not M:
        S.append(eb("What you get") + f'<h2 data-r style="--i:1">{t(d["gets_title"])}</h2>'
                 + track([card(f"0{i+1}", h, p) for i, (h, p) in enumerate(d["gets"])]))
        S.append(room())
    # 5 the standard
    S.append(eyebrow("The standard") + '<h2 data-r style="--i:1">Built to end in <em>signed deals.</em></h2>'
             '<p class="sub wide" data-r style="--i:2">Each company sets one goal before it flies. LAU reports progress at three months and at nine.</p>'
             '<div class="goals" data-r style="--i:3"><div><small>GOAL A</small>A paid pilot</div><div><small>GOAL B</small>A distribution deal</div><div><small>GOAL C</small>A technology agreement</div><div><small>GOAL D</small>A closed round</div></div>')
    # 6 the two weeks
    wk = []
    for k, (lab, title, keys) in enumerate(WEEKS):
        wk.append(card(lab, title, items=[("<b>" if x in d["mine"] else "") + SESS[x] + ("</b>" if x in d["mine"] else "") for x in keys], hl=any(x in d["mine"] for x in keys), cls=" wk"))
    # items above are pre-marked: bypass escaping for the <b> tags
    wk = [w.replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>") for w in wk]
    S.append(eyebrow("The two weeks") + '<h2 data-r style="--i:1">Every day has <em>a purpose.</em></h2>'
             f'<p class="sub wide" data-r style="--i:2">{t(d["weeks_note"])}</p>' + track(wk, "<b>Highlighted</b> · " + d.get("mine_note", "where you come in") if d["mine"] else ""))
    # 7 where you come in
    S.append(eb(d.get("ask_eyebrow", "Where you come in")) + f'<h2 data-r style="--i:1">{t(d["ask_title"])}</h2>'
             + track([card(f"0{i+1}", h, p, when=w) for i, (h, w, p) in enumerate(d["ask"])], "", 3 if len(d["ask"]) > 4 else None))
    # 8 the companies
    S.append(eyebrow("The companies") + '<h2 data-r style="--i:1">Selected, <em>not invited.</em></h2><div class="points">'
             '<div data-r style="--i:2"><small>Source 1</small><b>LAUNCH</b><p>LAU\'s accelerator. Its first cohort took 15 companies from more than 60 applicants.</p></div>'
             '<div data-r style="--i:3"><small>Source 2</small><b>Global Bridge</b><p>An online program for Lebanese founders worldwide who are already in market and ready to raise.</p></div>'
             '<div data-r style="--i:4"><small>Source 3</small><b>Alumni founders</b><p>Companies built by LAU graduates that are ready for the US market.</p></div></div>'
             '<p class="fine" data-r style="--i:5">Founders keep full ownership of their intellectual property.</p>')
    # the institution
    S.append(eyebrow("Who is behind it") + '<h2 data-r style="--i:1">A university with <em>a New York address.</em></h2><div class="points">'
             '<div data-r style="--i:2"><small>01</small><b>Chartered in New York</b><p>LAU holds its charter from the New York State Board of Regents.</p></div>'
             '<div data-r style="--i:3"><small>02</small><b>A Midtown Manhattan campus</b><p>The Debbane Enterprise Hub at LAU New York hosts the two weeks.</p></div>'
             '<div data-r style="--i:4"><small>03</small><b>Run by LAU Engine</b><p>The team that built the pipeline runs SUMMIT in New York, in person.</p></div></div>')
    # 10 velocity
    S.append(eyebrow("June 22", "The closing night") + '<h2 data-r style="--i:1">LAU <em>Velocity.</em></h2>'
             '<p class="sub wide" data-r style="--i:2">An invitation-only evening in New York with the President of LAU. Founders, investors, executives, alumni and partners in the same room, once a year.</p>'
             f'<div class="seats" data-r style="--i:3">{t(d["vel"])}</div>')
    # 11 the calendar
    rows = "".join(f'<div class="{"me" if k in d["dates"] else ""}" data-r style="--i:{i+2}"><b>{html.escape(a)}</b><span>{html.escape(b)}</span></div>' for i, (a, b, k) in enumerate(DATES))
    S.append(eyebrow("The calendar") + f'<h2 data-r style="--i:1">{t(d["urg_title"])}</h2><div class="dates">{rows}</div>'
             f'<div class="seats" data-r style="--i:8">{t(d["seats"])}</div>')
    # 12 close
    subj = "LAU SUMMIT New York: " + d["subject"]
    S.append(eyebrow("An invitation") + f'<h2 data-r style="--i:1">{t(d["close"])}</h2>'
             f'<p class="sub wide" data-r style="--i:2">{t(d["close_sub"])}</p>'
             f'<a class="cta" data-r style="--i:3" href="mailto:{MAIL}?subject={html.escape(subj).replace(" ", "%20")}">Start the conversation<span>→</span></a>'
             '<div class="sign" data-r style="--i:4"><b>Dr. Evan Fakhoury</b><span>Director, LAU Engine · Lebanese American University</span><span>In collaboration with the Debbane Enterprise Hub, New York</span></div>'
             '<div class="power" data-r style="--i:5">LAU Engine is powered by the Fouad Makhzoumi Innovation Center<span>Dates and sessions are subject to confirmation.</span></div>')
    body = "\n".join(f'<section class="slide">{s}</section>' for s in S)
    return TPL.replace("__LABEL__", html.escape(d["label"])).replace("__TAG__", html.escape(d["tag"])).replace("__SLIDES__", body)

ROOM_SUB = "Invitation only, once a year. The founders are the reason to come. The people beside you are the reason to stay."
COMMON_INVEST_WEEKS = "Investors come in at three points. Everything else prepares the founders for them."
DECKS = {
"summit": dict(master=True, label="The invitation", tag="By invitation",
    cover="New York, *by invitation.*", sub="LAU SUMMIT brings eight of Lebanon's strongest startups to New York for two weeks in June 2027, and gathers the people who can move them.",
    room_title="Six groups. *One room.*", room_note="At the center · <b>eight companies selected by LAU</b>",
    room=[("Investors", "Venture funds and angels from New York and the diaspora."),
          ("Industry and finance leaders", "Executives, buyers, banks and professional firms."),
          ("Founders who made the move", "Lebanese founders who built and scaled companies in the US."),
          ("Universities and innovation institutions", "Labs, research and innovation offices from LAU's US partners."),
          ("LAU alumni in New York", "Graduates across finance, technology, medicine and law."),
          ("Diaspora networks", "The organizations that connect Lebanese professionals abroad.")],
    why_eyebrow="Why be there", why_title="Why it is worth *being there.*", why=[
        ("Companies worth meeting", "Each one has come through an accelerator or is already selling, and arrives with a tested pitch and one commercial goal."),
        ("A room you cannot assemble yourself", "Investors, executives, founders, universities and alumni rarely share one room. For two weeks in June, they do."),
        ("An institution that follows through", "LAU follows every company for nine months after New York and reports what happened.")],
    mine=["show", "vel"], mine_note="the two evenings open to every guest", weeks_note="Each session has its own guests. Two evenings bring everyone together.",
    ask_title="Where *you* come in.", ask=[
        ("Investors", "June 8 · 15 · 21", "Sit on the pitch calibration panel, hold office hours, join the investor dinner."),
        ("Industry and finance", "June 8 · 14 · 16", "Brief the founders on US setup, join the buyer afternoon, take a table at the roundtable."),
        ("Founders", "June 9 · 10 · 16", "Host the founder lunch, speak at the showcase, take a table at the roundtable."),
        ("Universities", "June 10 · 11", "Host a campus or lab visit, and send a representative to the showcase."),
        ("LAU alumni", "June 10 · 22", "Come to the showcase and to LAU Velocity. Host a founder if you can."),
        ("Diaspora networks", "June 10", "Co-host the showcase, name hosts among your members, refer founders.")],
    vel="Everyone who takes part in SUMMIT is our guest on the night.",
    urg_title="The room is *small by design.*", dates=["host", "guest"], seats="Hosts and partners are confirmed by February 26. Guests by April 9.",
    close="Take your place *in the room.*", close_sub="Tell us which group you are in and which dates fit. We will send the details.", subject="invitation"),
}

if __name__ == "__main__":
    out = os.path.join(ROOT, "public", "decks"); os.makedirs(out, exist_ok=True)
    index = []
    for key, d in DECKS.items():
        open(os.path.join(out, key + ".html"), "w", encoding="utf-8").write(build(d))
        index.append({"key": key, "label": d["label"], "tag": d["tag"], "line": re.sub(r"\*", "", d["cover"])})
    json.dump(index, open(os.path.join(out, "index.json"), "w"), indent=1)
    print("built", len(index), "decks:", ", ".join(x["key"] for x in index))
