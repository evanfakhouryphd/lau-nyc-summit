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

def track(cards, label=""):
    return (f'<div class="cards" style="--n:{len(cards)}">' + "".join(cards) + "</div>"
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
    PIPE = [("Summer camps", "High-school students build a first idea in one week."), ("In the schools", "Entrepreneurship courses across the seven schools."),
            ("Pre-incubators", "Six weeks on fundamentals and mindset."), ("Hackathons", "Teams form and build against real problems."),
            ("Sector incubators", "Food tech, health tech, fintech and vertical AI."), ("LAUNCH accelerator", "16 weeks. 15 startups in the first cohort."),
            ("Global Bridge", "Online, for Lebanese founders worldwide."), ("SUMMIT New York", "Two weeks in New York each June. This invitation.")]
    S.append(eyebrow("LAU Engine", "The pipeline") + '<h2 data-r style="--i:1">Full Circle. Eight stages, <em>one track.</em></h2>'
             '<div class="pipe" data-r style="--i:2">' + "".join(f'<div class="{"here" if i == 7 else ""}"><i>0{i+1}</i><b>{h}</b><span>{p}</span></div>' for i, (h, p) in enumerate(PIPE)) + "</div>"
             '<div class="cx" data-r style="--i:3"><div style="grid-column:2/4">LEARN</div><div style="grid-column:4/6">MAKE</div><div style="grid-column:6/7">LAUNCH</div>'
             '<p><b>Georgia Tech CREATE-X®</b>, built in. Signed in November 2026.</p></div>')
    def rows(items, i0):
        return '<div class="dates">' + "".join(f'<div class="{"me" if hl else ""}" data-r style="--i:{i0+i}"><b>{a}</b><span>{b}<small>{c}</small></span></div>' for i, (a, b, c, hl) in enumerate(items)) + "</div>"
    DONE = [("May", "LAU Hacks", "University-wide hackathon", 0), ("June to Sept", "LAUNCH, LAU\'s first accelerator", "16 weeks, 15 startups", 0),
            ("July", "New investment framework", "Founders keep their intellectual property", 0), ("November", "Georgia Tech CREATE-X signed", "A three-year partnership", 0),
            ("December", "Invest Day", "The LAUNCH cohort pitches to investors", 0)]
    NEXT = [("February", "LAU Innovation Cup", "Open competition", 0), ("Feb to May", "Two incubators on CREATE-X", "AI for Real Economy and Fintech", 0),
            ("June", "SUMMIT New York", "Two weeks, by invitation", 1), ("Summer", "LAUNCH accelerator", "On the CREATE-X playbook", 0),
            ("September", "Startup Lab in all LAU schools", "The CREATE-X LEARN course", 0)]
    S.append(eyebrow("LAU Engine", "Progress and plans") + '<h2 data-r style="--i:1">What is in place, <em>and what comes next.</em></h2>'
             '<div class="two"><div><h4 data-r style="--i:2">In place · 2026</h4>' + rows(DONE, 2) + '</div><div><h4 data-r style="--i:2">Next · 2027</h4>' + rows(NEXT, 4) + "</div></div>")
    # 2 what it is
    S.append(eyebrow("What SUMMIT is") + '<h2 data-r style="--i:1">Eight companies. Two weeks. <em>One city.</em></h2>'
             '<p class="sub wide" data-r style="--i:2">Each June, LAU takes eight of its strongest startups to New York. Every founder lands with meetings booked and one commercial goal.</p>'
             '<div class="stats" data-r style="--i:3"><div><b data-count="8">0</b><span>startups, selected</span></div><div><b data-count="2">0</b><span>working weeks in New York</span></div>'
             '<div><b data-count="48">0</b><span>meetings booked before travel</span></div><div><b data-count="9">0</b><span>months of follow-through</span></div></div>')
    # 3 why you
    S.append(eyebrow(d["tag"], "Why you") + f'<h2 data-r style="--i:1">{t(d["why_title"])}</h2><div class="points">'
             + "".join(f'<div data-r style="--i:{i+2}"><small>0{i+1}</small><b>{t(h)}</b><p>{t(p)}</p></div>' for i, (h, p) in enumerate(d["why"])) + "</div>")
    # 4 what you get
    S.append(eyebrow(d["tag"], "What you get") + f'<h2 data-r style="--i:1">{t(d["gets_title"])}</h2>'
             + track([card(f"0{i+1}", h, p) for i, (h, p) in enumerate(d["gets"])]))
    # the room: who else is there
    S.append(eyebrow("The room", "By invitation only") + '<h2 data-r style="--i:1">And then there is <em>the room.</em></h2>'
             f'<p class="sub wide" data-r style="--i:2">{t(d.get("room_sub", ROOM_SUB))}</p>'
             + track([card(f"0{i+1}", h, p) for i, (h, p) in enumerate(d["room"])]))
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
             f'<p class="sub wide" data-r style="--i:2">{t(d["weeks_note"])}</p>' + track(wk, "<b>Highlighted</b> · where you come in"))
    # 7 where you come in
    S.append(eyebrow(d["tag"], d.get("ask_eyebrow", "Where you come in")) + f'<h2 data-r style="--i:1">{t(d["ask_title"])}</h2>'
             + track([card(f"0{i+1}", h, p, when=w) for i, (h, w, p) in enumerate(d["ask"])]))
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
"vc": dict(room=[('Co-investors', 'Funds and angels looking at the same companies. Rounds get built at this table.'), ('Operators who have scaled', 'Founders who built in the US. Your next CEO, board member or scout.'), ('Corporate leaders', 'Executives who become customers and partners for your portfolio.'), ("LAU's leadership", 'The President and leadership of a university with a campus in New York.')],
    label="For venture investors", tag="Venture investors",
    cover="See them *first.*", sub="Eight Lebanese-built companies, selected and prepared, in New York for two weeks in June 2027.",
    why_title="Why this is worth *your hour.*", why=[
        ("Filtered before you meet them", "Each company has come through an accelerator or is already in market, and has been through a pitch calibration with US investors."),
        ("Founders the market has not priced", "Technical teams from Lebanon and its diaspora, building for the US and the Gulf. Few New York funds have seen them."),
        ("An institution stays with them", "LAU follows every company for nine months after New York and reports what happened.")],
    gets_title="What a seat *gives you.*", gets=[
        ("First look", "Company briefs reach confirmed investors in April, before the cohort is public."),
        ("Twenty minutes each", "Office hours on June 15. You choose the founders. One to one, no audience."),
        ("The investor dinner", "June 21. Eight founders, six to eight investors, one table."),
        ("A standing channel", "A new cohort every June, with LAU's full pipeline behind it.")],
    mine=["pitch", "office", "dinner"], weeks_note=COMMON_INVEST_WEEKS,
    ask_title="Three ways *in.*", ask=[
        ("Hold office hours", "June 15 · 2 hours", "Meet the founders you select, twenty minutes each, at LAU New York."),
        ("Sit on the calibration panel", "June 8 · 2 hours", "Three investors hear every pitch on day one and say what a US investor needs to see."),
        ("Join the investor dinner", "June 21 · evening", "A seated dinner in the last week, when the founders know their numbers and their ask."),
        ("Give a straight answer", "After each meeting", "Every founder leaves with a next step or a clear no. That is the only thing we ask.")],
    vel="Investors who took part in SUMMIT are our guests of honor.",
    urg_title="The room is *small by design.*", dates=["guest", "brief"], seats="Six to eight investors at office hours. Eight seats at the dinner.",
    close="Take a seat at *the table.*", close_sub="Tell us which sessions fit your calendar. We will send the company briefs in April.", subject="venture investor"),

"angel": dict(room=[('Venture funds', 'The investors who lead the rounds you seed. Meet them before you need them.'), ('Other angels', 'People to share deals and diligence with, in New York and across the diaspora.'), ('Founders who have scaled', 'Operators worth backing again, or building with.'), ('Corporate leaders', 'Executives who can open a market for the companies you back.')],
    label="For angel investors", tag="Angel investors",
    cover="Back them *early.*", sub="Meet eight founders at the moment a first US cheque changes the company.",
    why_title="Why angels matter *most here.*", why=[
        ("Small rounds, real leverage", "These companies raise modest first rounds. One cheque and one introduction move them further now than at any later stage."),
        ("You know this road", "Many of you left Lebanon and built abroad. These founders are making the same move, with a university behind them."),
        ("Selected and prepared", "Each company has come through an accelerator or is already selling. You meet them after a pitch calibration, not before.")],
    gets_title="What you *walk away with.*", gets=[
        ("First look", "Company briefs reach confirmed angels in April, before the cohort is public."),
        ("Time with each founder", "Office hours on June 15. Twenty minutes, one to one, with the founders you choose."),
        ("The investor dinner", "June 21. Eight founders and a small group of investors at one table."),
        ("A founder to stay close to", "If one company fits, stay with it as a mentor for the nine months that follow.")],
    mine=["pitch", "office", "dinner"], weeks_note=COMMON_INVEST_WEEKS,
    ask_title="Three ways *in.*", ask=[
        ("Hold office hours", "June 15 · 2 hours", "Meet the founders you select, twenty minutes each, at LAU New York."),
        ("Sit on the calibration panel", "June 8 · 2 hours", "One angel sits with two investors on day one and hears every pitch."),
        ("Join the investor dinner", "June 21 · evening", "A seated dinner in the last week, when the founders know their numbers and their ask."),
        ("Give a straight answer", "After each meeting", "Every founder leaves with a next step or a clear no.")],
    vel="Angels who took part in SUMMIT are our guests of honor.",
    urg_title="A few seats, *by design.*", dates=["guest", "brief"], seats="Three angel seats at office hours. One on the calibration panel.",
    close="Be the first cheque *they remember.*", close_sub="Tell us which sessions fit your calendar. We will send the company briefs in April.", subject="angel investor"),

"finance": dict(room=[('Investors', 'Funds and angels whose portfolio companies need a bank and advisors.'), ('Founders who have scaled', 'Later-stage companies with larger needs than the cohort.'), ('Corporate leaders', 'Executives from industry, in a room small enough to talk.'), ("LAU's leadership and alumni", 'A New York community of professionals and decision makers.')],
    label="For banks, finance and professional firms", tag="Banking and finance",
    cover="Open the *US door.*", sub="Eight companies arrive in June needing an account, a structure and a first conversation with US finance.",
    why_title="Why it pays to be *in the room.*", why=[
        ("Clients on day one", "The cohort sets up US entities and accounts in the same two weeks. The firm in the room is the firm they call."),
        ("Founders who will raise", "Each company is preparing a round or a first US contract. Relationships made in June last."),
        ("A trusted introduction", "They come through a university chartered in New York, with a campus in Manhattan.")],
    gets_title="What your firm *gains.*", gets=[
        ("The setup briefing", "June 8. You brief all eight founders on banking and structure in their first hours in New York."),
        ("Eight first conversations", "A short one-to-one with every founder who needs your services."),
        ("A seat at the investor dinner", "June 21. Founders and investors at one table, with finance beside them."),
        ("Presence at LAU Velocity", "June 22. LAU's New York community, its President and its partners.")],
    mine=["setup", "ops", "dinner", "vel"], weeks_note="Finance comes in on the first day, then again when the founders compare notes with operators.",
    ask_title="Where your people *fit.*", ask=[
        ("Brief the founders", "June 8 · 30 minutes", "What a foreign-founded startup needs to open, bank and get paid in the US."),
        ("Name one contact", "May to July", "One person the cohort can reach directly while they set up."),
        ("Join the operator roundtable", "June 16 · 2 hours", "Take a table on finance and compliance. Founders rotate every twenty minutes."),
        ("Meet the founders who need you", "June 9 to 17", "Short one-to-one meetings, booked for you in advance.")],
    vel="Partner firms are recognized on the night.",
    urg_title="One partner *per role.*", dates=["host", "guest"], seats="One banking partner. Three finance seats at the roundtable.",
    close="Be their first call *in New York.*", close_sub="Tell us who should lead for your firm and we will fix the dates.", subject="banking and finance"),

"sponsor": dict(room=[('Investors', 'Venture funds and angels from New York and the diaspora.'), ('Executives', 'Corporate and finance leaders who came for the founders and stay for the room.'), ('Founders who have scaled', 'The names the diaspora follows.'), ("LAU's leadership", 'The President, the leadership and the alumni community in New York.')],
    label="For partners and sponsors", tag="Partners and sponsors",
    cover="Put your name on *the room.*", sub="In June 2027, LAU gathers New York's Lebanese founders, investors and alumni around eight companies.",
    why_title="Why partners *choose this.*", why=[
        ("The audience", "Founders, investors, executives and LAU's leadership, at the showcase during New York Tech Week and again at LAU Velocity."),
        ("The association", "Your name beside founders who are building, in front of a diaspora that notices who helped."),
        ("The first edition", "A small number of partners, each with a clear role and a visible place in the program.")],
    gets_title="What partnership *looks like.*", gets=[
        ("A moment that is yours", "Host the welcome dinner, the founder lunch, the investor dinner or the showcase reception."),
        ("Presence at LAU Velocity", "June 22, with the President of LAU and more than 300 guests."),
        ("Time with the founders", "Meet the eight companies in private, before and during the two weeks."),
        ("A place in the record", "The program is filmed. Partners are part of how the first SUMMIT is told.")],
    mine=["hosts", "lunch", "show", "dinner", "vel"], weeks_note="Five moments in the program can carry a partner's name.",
    ask_eyebrow="How to take part", ask_title="Choose *your part.*", ask=[
        ("Host an evening", "June 8, 10, 21 or 22", "One partner per event. Your people, your welcome, our founders."),
        ("Offer what you do best", "May to June", "A venue, professional services, travel, technology credits or media."),
        ("Bring your network", "June 10 and 22", "Invite your clients and colleagues to the showcase and to Velocity."),
        ("Stay for year two", "After June", "SUMMIT runs every June. The partners of the first edition shape the next.")],
    vel="Partners stand with LAU's leadership on the night.",
    urg_title="Roles are agreed *by February.*", dates=["host"], seats="One partner per event. Partnership terms are set with LAU.",
    close="Stand behind *the founders.*", close_sub="Tell us which part of SUMMIT you want to make yours. We will bring the right people from LAU to the conversation.", subject="partnership"),

"founder": dict(room=[('Investors', 'Funds and angels, in a setting where nobody is pitching you.'), ('Other founders', 'Peers at your stage and beyond. Partnerships and hires start here.'), ('Corporate leaders', 'Buyers and partners for your own company.'), ('Talent', 'Eight teams and a community of alumni engineers and operators.')],
    label="For founders who made the move", tag="Founders",
    cover="You made the move. *Show them how.*", sub="Eight founders from LAU are attempting what you did. Two hours of your time changes their two weeks.",
    why_title="Why it has to be *you.*", why=[
        ("You are the proof", "A founder from Lebanon who built in the US is the one person they will believe."),
        ("They ask what advisors cannot answer", "The first US customer. The first hire. The first round. You have done each one."),
        ("A cohort worth knowing", "Eight companies a few years behind you. Some will become your partners, customers or hires.")],
    gets_title="What *you* get.", gets=[
        ("A stage in Tech Week", "Speak or moderate at LAU's showcase on June 10, in front of New York's tech community."),
        ("The founder lunch", "June 9. One table, eight founders, no slides."),
        ("First look at eight companies", "Briefs in April. Meet the ones in your sector before anyone else."),
        ("LAU Velocity", "June 22, with LAU's President and the diaspora's founders and investors.")],
    mine=["lunch", "show", "ops", "visit", "vel"], weeks_note="Founders who made the move appear four times across the two weeks.",
    ask_title="Pick *one.*", ask=[
        ("Host the founder lunch", "June 9 · 90 minutes", "Tell the story as it happened, then take questions."),
        ("Speak or moderate", "June 10 · evening", "LAU's showcase during New York Tech Week. One moderator, three panel seats."),
        ("Take a table at the roundtable", "June 16 · 2 hours", "Founders rotate every twenty minutes with one question each."),
        ("Open your office", "June 17 · 90 minutes", "Show the cohort how a company at your stage runs.")],
    vel="Founders who gave their time are our guests of honor.",
    urg_title="A few seats, *each one visible.*", dates=["host", "guest"], seats="One lunch host. One moderator. Three panel seats.",
    close="Be the founder *you needed.*", close_sub="Tell us which one fits. We will work around your calendar.", subject="founder"),

"industry": dict(room=[('Other industry leaders', 'Peers from adjacent sectors, in a room built for conversation.'), ('Investors', 'Funds that know where your sector is going and who is building it.'), ('Founders who have scaled', 'Suppliers, partners and future executives for your own organization.'), ('Universities', 'Research and talent, through LAU and its partner institutions.')],
    label="For industry and corporate leaders", tag="Industry",
    cover="See it *before your competitors.*", sub="Eight startups come to New York in June 2027 with products ready for a pilot.",
    why_title="Why give it *an afternoon.*", why=[
        ("Pilots, not pitches", "Each company arrives with a defined offer and a pilot it can start within weeks."),
        ("Quick to test", "A paid pilot with a small team answers a question fast, at a cost that needs no committee."),
        ("Matched to you", "We send you only the companies that fit your sector, before you give any time.")],
    gets_title="What your team *gets.*", gets=[
        ("A matched shortlist", "Briefs on the companies relevant to you, in April."),
        ("The buyer afternoon", "June 14. Live demonstrations for four to five buyers, then one-to-one conversations."),
        ("Private meetings", "Forty-five minutes with the founders you choose, at your office or ours."),
        ("Follow-through", "LAU follows every pilot for nine months and keeps both sides moving.")],
    mine=["buyer", "ops", "visit", "show"], weeks_note="Buyers come in at the start of week two, when the offers have been tested and sharpened.",
    ask_title="Three ways *in.*", ask=[
        ("Join the buyer afternoon", "June 14 · 3 hours", "See the products live and tell the founders what would make you buy."),
        ("Take a meeting", "June 9 to 22 · 45 minutes", "One founder, one problem of yours, one next step."),
        ("Host the cohort", "June 14 or 17", "Bring the eight founders to your premises and show them how you buy."),
        ("Bring a challenge", "Before June", "Tell us a problem you want solved. We match it to a company.")],
    vel="Companies that opened a door are recognized on the night.",
    urg_title="The shortlist goes out *in April.*", dates=["host", "brief"], seats="Four to five buyers. One host company.",
    close="Find the product *you would have built.*", close_sub="Tell us your sector and the problems on your desk. We will match the companies.", subject="industry"),

"academic": dict(room=[('Investors', 'Funds and angels who back research that reaches the market.'), ('Industry leaders', 'Companies looking for research partners and graduates.'), ('Founders', 'People who turned university work into companies.'), ('Other institutions', "Innovation and research leaders from LAU's partner universities.")],
    label="For universities and innovation institutions", tag="Universities",
    cover="Two institutions. *One room.*", sub="LAU's startup cohort is in New York for two weeks in June 2027. Your innovation office and ours should meet.",
    why_title="Why open *your doors.*", why=[
        ("A partner on the ground", "LAU is chartered by the New York State Board of Regents and has a campus in Manhattan."),
        ("Founders who need your labs", "Technical teams looking for research partners, facilities and specialist knowledge."),
        ("The start of joint work", "Shared programs, founder exchange and research that reaches the market.")],
    gets_title="What the visit *opens.*", gets=[
        ("Eight companies on your campus", "A two-hour visit on June 11: a tour, then a working meeting with your innovation office."),
        ("LAU Engine's leadership", "A direct conversation on programs we can build together."),
        ("Seats at the showcase and Velocity", "June 10 and June 22, with LAU's President and its New York community."),
        ("A route to joint programs", "Hackathons, incubators and exchanges between your founders and ours.")],
    mine=["campus", "show", "vel"], weeks_note="Partner institutions come in at the end of week one, and return for the two public events.",
    ask_title="Three ways *in.*", ask=[
        ("Host a visit", "June 11 · 2 hours", "Show the cohort one lab or facility, and introduce your innovation or research office."),
        ("Send one person", "June 10 · evening", "A representative at LAU's showcase during New York Tech Week."),
        ("Name a contact", "Before April", "One person we can work with on what comes after June."),
        ("Join us at Velocity", "June 22 · evening", "The closing night, with LAU's President.")],
    vel="Partner institutions are welcomed by LAU's President on the night.",
    urg_title="One host campus. *Decided by February.*", dates=["host", "guest"], seats="One host institution. Three guest institutions.",
    close="Let our founders *meet yours.*", close_sub="Tell us who leads innovation at your institution. We will propose a visit and a first joint step.", subject="university partnership"),

"network": dict(room=[('Investors', 'Funds and angels your members want to meet.'), ('Industry and finance leaders', 'Executives who rarely share one room with founders.'), ('Founders who have scaled', 'The members you most want active in your network.'), ('Other networks', 'Diaspora and ecosystem organizations working toward the same end.')],
    label="For diaspora networks and ecosystem organizations", tag="Networks",
    cover="Your members. *Our founders.*", sub="Eight companies come to New York in June 2027. Your network decides how far they get.",
    why_title="Why we come *to you first.*", why=[
        ("You hold the introductions", "Every meeting that matters starts with someone your members already trust."),
        ("A reason to gather in June", "A showcase in New York Tech Week and a closing night your members will want to attend."),
        ("Shared credit", "Your organization is named beside LAU wherever SUMMIT appears.")],
    gets_title="What your network *gains.*", gets=[
        ("Co-host the showcase", "June 10, during New York Tech Week. Your name on the event with LAU."),
        ("A role for your members", "Eight New York hosts, one per founder. One coffee, two introductions."),
        ("A route for your founders", "Refer members' companies to Global Bridge, the online program that feeds SUMMIT."),
        ("LAU Velocity", "June 22. A block of seats for your leadership and members.")],
    mine=["hosts", "show", "vel"], weeks_note="Networks open the program on day one and close it on the last night.",
    ask_title="Three ways *in.*", ask=[
        ("Name eight hosts", "By February 26", "Members in New York who will each take one founder under their wing."),
        ("Co-host June 10", "June 10 · evening", "Invite your members to the showcase and stand with us on stage."),
        ("Refer founders", "From January", "Send us the companies in your network that are ready for the US."),
        ("Open your list", "March to April", "Introduce the investors and buyers our founders should meet.")],
    vel="Partner networks are named from the stage.",
    urg_title="Hosts are named *by February.*", dates=["host", "guest"], seats="Eight hosts, one per founder. One co-host for the showcase.",
    close="Bring your network *to the table.*", close_sub="Tell us who should speak for your organization. We will share the plan and the names we need.", subject="network partnership"),

"alumni": dict(room=[('Fellow alumni', "LAU graduates across New York's finance, technology, medicine and law."), ('Investors and executives', 'They came for the founders. You are in the same room.'), ('Founders', 'Alumni who built companies here, and the eight who are about to.'), ("LAU's leadership", "The President and the university's New York team.")],
    label="For LAU alumni in New York", tag="LAU alumni",
    cover="Your university is *coming to New York.*", sub="Eight LAU founders. Two weeks in June 2027. Be the person they know in the city.",
    why_title="Why it starts *with you.*", why=[
        ("One introduction", "The right name from the right person is worth more than a month of cold emails."),
        ("You sat where they sit", "Same classrooms, same country, same decision to build something."),
        ("LAU in New York, at full strength", "The President, the founders and the alumni community in one city for one week.")],
    gets_title="What *you* get.", gets=[
        ("A founder of your own", "Host one company for two weeks. You will know how it ends before anyone else."),
        ("The welcome dinner", "June 8. Founders and hosts at one table on their first night."),
        ("LAU Velocity", "June 22, with the President of LAU and the alumni community."),
        ("A place in what comes next", "Hosts are the first people we call for next June.")],
    mine=["hosts", "lunch", "show", "vel"], weeks_note="Hosts meet their founder on the first night and stand with them on the last.",
    ask_title="It takes *very little.*", ask=[
        ("Host one founder", "June 8 to 22", "One coffee and two introductions. That is the whole commitment."),
        ("Come to the welcome dinner", "June 8 · evening", "Meet your founder and the other hosts."),
        ("Open one door", "Before June", "Name one person in your company or network our founders should meet."),
        ("Bring a guest to Velocity", "June 22 · evening", "Someone who should know what LAU is building.")],
    vel="Hosts sit with their founders.",
    urg_title="Eight hosts. *One each.*", dates=["host"], seats="Eight hosts, one per founder. Named by February 26.",
    close="Be the person they *know in New York.*", close_sub="Tell us your field and where you work. We will match you with a founder.", subject="alumni host"),

"startups": dict(room=[('Investors', 'Venture funds and angels who came to meet you.'), ('Buyers', 'Corporate and industry leaders with budgets and problems to solve.'), ('Founders who made the move', 'People who did it before you and will take your call.'), ("LAU's New York community", 'Alumni and leadership who open doors long after June.')],
    room_sub="Invitation only, once a year. Everyone in the room came to meet companies like yours.",
    label="For founders who want a place in the cohort", tag="Apply",
    cover="Your company, *in New York.*", sub="Two weeks in June 2027. Meetings booked before you land. One goal: a signed deal.",
    why_title="Why founders *want this.*", why=[
        ("Meetings, not a tour", "Six meetings booked for you before you fly, with buyers, investors and experts chosen for your company."),
        ("Ready before you land", "Your pitch is tested and your target list is built months before June."),
        ("Nine months of follow-through", "LAU stays with you after New York until the deal is signed or closed.")],
    gets_title="What a place *includes.*", gets=[
        ("Six meetings, booked", "Each with a stated goal, set up by LAU's team in New York."),
        ("US setup", "Legal, intellectual property and banking, handled in your first days."),
        ("Investors and buyers", "Office hours, a buyer afternoon and a seated investor dinner."),
        ("A New York host", "An LAU alumnus or diaspora founder who opens their network to you."),
        ("The stage", "Tech Week on June 10 and LAU Velocity on June 22.")],
    mine=["pitch", "setup", "hosts", "lunch", "show", "campus", "buyer", "office", "ops", "visit", "second", "dinner", "vel"],
    weeks_note="This is your two weeks, day by day.",
    ask_eyebrow="What we look for", ask_title="Eight places. *Earn one.*", ask=[
        ("A company in market", "Now", "A product people use or pay for. Not an idea."),
        ("One goal for New York", "By April", "A paid pilot, a distribution deal, a technology agreement or a round."),
        ("Two full weeks", "June 8 to 22", "Both founders' full attention, in New York."),
        ("A route in", "From January", "Through LAUNCH, through Global Bridge, or as an LAU alumni founder.")],
    vel="You are the reason the room is full.",
    urg_title="Selection closes *in April.*", dates=["brief"], seats="Eight places. Six to ten at most.",
    close="Take your company *to New York.*", close_sub="Tell us what you have built and what you want from New York. We will tell you the fastest route in.", subject="application"),
}

if __name__ == "__main__":
    out = os.path.join(ROOT, "public", "decks"); os.makedirs(out, exist_ok=True)
    index = []
    for key, d in DECKS.items():
        open(os.path.join(out, key + ".html"), "w", encoding="utf-8").write(build(d))
        index.append({"key": key, "label": d["label"], "tag": d["tag"], "line": re.sub(r"\*", "", d["cover"])})
    json.dump(index, open(os.path.join(out, "index.json"), "w"), indent=1)
    print("built", len(index), "decks:", ", ".join(x["key"] for x in index))
