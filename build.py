#!/usr/bin/env python3
"""Builds the site into public/. Edit data/*.json or the text below, then run: python3 build.py"""
import json, html, pathlib, datetime, urllib.parse as U

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "public"
S = json.loads((ROOT / "data/salon.json").read_text("utf-8"))
M = json.loads((ROOT / "data/services.json").read_text("utf-8"))
X = json.loads((ROOT / "data/extras.json").read_text("utf-8"))
E = lambda s: html.escape(str(s), quote=True)

BASE = S["base_url"]
TEL = "tel:+91" + S["phone"]
ADDRESS = f'{S["street"]}, {S["city"]} {S["pin"]}'
HELLO = "Hello, I would like to book an appointment at The Lush Theory."
WA = f'https://wa.me/91{S["phone"]}?text=' + U.quote(HELLO)
MAPS = "https://www.google.com/maps/search/?api=1&query=" + U.quote(S["name"]) + "&query_place_id=" + S["place_id"]
DIRECTIONS = f'https://www.google.com/maps/dir/?api=1&destination={S["lat"]},{S["lng"]}&destination_place_id={S["place_id"]}'
EMBED = f'https://www.google.com/maps?q={S["lat"]},{S["lng"]}&z=17&hl=en&output=embed'

ICONS = {
 "wa": '<path d="M12 3a9 9 0 0 0-7.7 13.6L3 21l4.5-1.2A9 9 0 1 0 12 3z"/><path d="M9 8.5c0 3 3.5 6.5 6.5 6.5l1-1.6-2-1-1 .8c-1-.4-2-1.4-2.4-2.4l.8-1-1-2z"/>',
 "call": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
 "pin": '<path d="M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>',
 "plus": '<path d="M12 5v14M5 12h14"/>', "check": '<path d="M5 12l5 5 9-10"/>',
 "search": '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/>',
 "x": '<path d="M6 6l12 12M18 6L6 18"/>', "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
 "flip": '<path d="M4 9a8 8 0 0 1 14-3l2 2M20 4v4h-4M20 15a8 8 0 0 1-14 3l-2-2M4 20v-4h4"/>',
}
def ic(n): return f'<svg class="i" aria-hidden="true"><use href="#{n}"/></svg>'
SPRITE = '<svg width="0" height="0" style="position:absolute" aria-hidden="true">' + "".join(
    f'<symbol id="{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICONS.items()) + "</svg>"

def wa_btn(label="Book on WhatsApp", cls="btn solid"):
    return f'<a class="{cls}" href="{E(WA)}" data-wa data-track="whatsapp" target="_blank" rel="noopener">{ic("wa")}{label}</a>'
def call_btn(label="Call the salon", cls="btn"):
    return f'<a class="{cls}" href="{TEL}" data-track="call">{ic("call")}{label}</a>'
def dir_btn(label="Get directions", cls="btn"):
    return f'<a class="{cls}" href="{E(DIRECTIONS)}" data-track="directions" target="_blank" rel="noopener">{ic("pin")}{label}</a>'

# ---------- menu ----------
def items(names, suffix):
    return [(n, f"{n} ({suffix})" if suffix else n) for n in names]
W = {g["name"]: g["items"] for g in M["women"]}
MEN = {g["name"]: g["items"] for g in M["men"]}
LAS = {g["name"]: g["items"] for g in M["laser"]}
SCALP = "Hair Spa & Scalp Care"
HAIR_W = W["Hair care and styling"] + [SCALP]
BEAUTY = [n for n in W["Beauty and grooming"] if n != SCALP]
AES = M["aesthetics"][0]["items"]
PACK = M["packages"][0]["items"]

TABS = {
 "women": ("Women", [("Hair care and styling", items(HAIR_W, "Women")),
                     ("Skin care and facials", items(W["Skin care and facials"], "Women")),
                     ("Beauty and grooming", items(BEAUTY, "Women")),
                     ("Bridal and makeup", items(W["Bridal and makeup"], "Women"))]),
 "men": ("Men", [(k, items(v, "Men")) for k, v in MEN.items()]),
 "laser": ("Laser", [("Laser for women", items(LAS["Women"], "Laser, Women")),
                     ("Laser for men", items(LAS["Men"], "Laser, Men"))]),
 "aesthetics": ("Aesthetics", [("Aesthetic treatments", items(AES, ""))]),
 "packages": ("Packages", [("Packages", items(PACK, ""))]),
}

def menu(groups, level=2):
    out = []
    for title, rows in groups:
        lis = []
        for label, value in rows:
            price = X["prices"].get(value)
            p = f'<em>from ₹{int(price):,}</em>' if price else ""
            lis.append(f'<li><button type="button" class="sv" aria-pressed="false" data-v="{E(value)}">'
                       f'<span>{E(label)}</span>{p}<svg class="i pl" aria-hidden="true"><use href="#plus"/></svg>'
                       f'<svg class="i ck" aria-hidden="true"><use href="#check"/></svg></button></li>')
        out.append(f'<section class="group" data-group="{E(title)}"><h{level}>{E(title)}</h{level}><ul class="menu">{"".join(lis)}</ul></section>')
    return "".join(out)

# ---------- shared layout ----------
NAV = [("services.html", "All services"), ("bridal.html", "Bridal"), ("laser-skin.html", "Laser and skin"),
       ("hair.html", "Hair"), ("nails-beauty.html", "Nails and beauty"), ("men.html", "Men"), ("visit.html", "Visit")]

def schema(slug, title):
    biz = {"@type": "BeautySalon", "@id": BASE + "#salon", "name": S["name"], "url": BASE,
        "description": "Unisex salon and academy by Yogeshweri for hair, skin, laser, aesthetics, makeup and nails in Mahavir Enclave, New Delhi.",
        "image": BASE + "assets/og.jpg", "logo": BASE + "assets/icon-512.png",
        "telephone": "+91" + S["phone"], "email": S["email"],
        "address": {"@type": "PostalAddress", "streetAddress": S["street"] + ", Mahavir Enclave", "addressLocality": S["city"],
                    "addressRegion": "Delhi", "postalCode": S["pin"], "addressCountry": "IN"},
        "geo": {"@type": "GeoCoordinates", "latitude": S["lat"], "longitude": S["lng"]}, "hasMap": MAPS,
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],
            "opens": S["opens"], "closes": S["closes"]}],
        "founder": {"@type": "Person", "name": S["owner"]}, "sameAs": [S["instagram"]]}
    graph = [biz]
    if slug:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE},
            {"@type": "ListItem", "position": 2, "name": title, "item": BASE + slug}]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", "\\u003c")

def page(file, title, desc, body, crumb="", cls=""):
    slug = "" if file == "index.html" else file[:-5]
    nf = file == "404.html"
    p = "/" if nf else ""          # the error page is served from any depth
    home = "/" if nf else "index.html"
    cur = lambda h: ' aria-current="page"' if h == file else ""
    nav = "".join(f'<a href="{p}{h}"{cur(h)}>{t}</a>' for h, t in NAV)
    seo = '<meta name="robots" content="noindex">' if nf else (
        f'<link rel="canonical" href="{BASE}{slug}">'
        f'<meta property="og:type" content="website"><meta property="og:site_name" content="{E(S["name"])}">'
        f'<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">'
        f'<meta property="og:url" content="{BASE}{slug}"><meta property="og:image" content="{BASE}assets/og.jpg">'
        f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        f'<meta property="og:locale" content="en_IN"><meta name="twitter:card" content="summary_large_image">'
        f'<script type="application/ld+json">{schema(slug, crumb)}</script>')
    doc = f'''<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#0B1426">
<link rel="icon" href="{p}favicon.ico" sizes="32x32"><link rel="icon" type="image/png" sizes="192x192" href="{p}assets/icon-192.png">
<link rel="apple-touch-icon" href="{p}assets/apple-touch-icon.png"><link rel="manifest" href="{p}site.webmanifest">
<link rel="preload" href="{p}assets/fonts/marcellus.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p}styles.css">
<script>document.documentElement.classList.add('js')</script>
<script src="{p}app.js" defer></script>
{seo}
</head>
<body class="{cls}" data-phone="91{S["phone"]}" data-opens="{S["opens"]}" data-closes="{S["closes"]}">
{SPRITE}
<a class="skip" href="#main">Skip to content</a>
<header class="bar"><div class="wrap">
<a class="brand" href="{home}"><img src="{p}assets/logo-sm.webp" width="44" height="42" alt=""><span>The Lush Theory</span></a>
<nav id="nav" aria-label="Main">{nav}</nav>
{wa_btn("Book", "btn solid sm")}
<button class="menu-btn" type="button" aria-controls="nav" aria-expanded="false" aria-label="Menu">{ic("menu")}</button>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap">
<div><p class="motto">Your beauty, our priority!</p><p>{E(ADDRESS)}</p><p>Open every day, 10 am to 9 pm</p></div>
<ul><li><a href="{TEL}" data-track="call">{S["phone_display"]}</a></li><li><a href="mailto:{S["email"]}">{S["email"]}</a></li>
<li><a href="{S["instagram"]}" target="_blank" rel="me noopener">Instagram</a></li><li><a href="{E(MAPS)}" target="_blank" rel="noopener">Google Maps</a></li></ul>
<p class="copy">© <span data-year>{datetime.date.today().year}</span> The Lush Theory</p>
</div></footer>
<div class="tray" hidden><p role="status"><b class="count">0</b> selected</p><button type="button" class="link" data-clear>Clear</button><a class="btn solid sm" href="{p}book.html">Choose a time</a></div>
<div class="dock" role="navigation" aria-label="Quick actions"><a href="{p}services.html">{ic("search")}Services</a><a href="{TEL}" data-track="call">{ic("call")}Call</a><a class="solid" href="{p}book.html">{ic("wa")}Book</a></div>
</body></html>
'''
    (OUT / file).write_text(doc, "utf-8")

# ---------- blocks ----------
def head(h1, intro):
    return f'<div class="wrap head"><h1>{h1}</h1><p>{intro}</p><p class="status" data-status></p></div>'
def faq(rows):
    return '<div class="wrap faq"><h2>Before you come</h2>' + "".join(
        f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in rows) + "</div>"
def closer(text="Tell us what you have in mind."):
    return f'<div class="wrap"><div class="card closer"><p>{text}</p><div class="actions">{wa_btn()}{call_btn()}</div></div></div>'
def service_page(file, crumb, title, desc, h1, intro, groups, faqs):
    body = head(h1, intro) + f'<div class="wrap"><p class="hint">Tap a service to add it to your booking.</p>{menu(groups)}</div>' + faq(faqs) + closer()
    page(file, title, desc, body, crumb)

def visit_block(h="h2"):
    return f'''<div class="wrap visit" id="visit">
<div class="card place"><{h}>Find us</{h}>
<address>{E(S["street"])},<br>{E(S["city"])} {S["pin"]}</address>
<p>On the first floor of Karan Tower, near KGN Biryani.</p>
<p class="status" data-status></p>
<p>Every day, 10 am to 9 pm<br><a href="{TEL}" data-track="call">{S["phone_display"]}</a></p>
<div class="actions">{dir_btn(cls="btn solid")}<button type="button" class="btn" data-copy="{E(ADDRESS)}">Copy address</button></div>
</div>
<iframe title="Map showing The Lush Theory on Palam Dabri Road" src="{E(EMBED)}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>
</div>'''

def photos():
    if not X["photos"]: return ""
    figs = "".join(f'<img src="assets/photos/{E(p["file"])}" alt="{E(p["alt"])}" loading="lazy">' for p in X["photos"])
    return f'<div class="wrap"><h2>Inside the salon</h2><div class="gallery">{figs}</div></div>'

# ---------- home ----------
hero = f'''<div class="hero wrap">
<div class="flip">
  <div class="faces">
    <div class="face front card">
      <img src="assets/logo.webp" width="560" height="538" alt="" fetchpriority="high">
      <div><h1>The Lush Theory <span class="sr">unisex salon in Mahavir Enclave, New Delhi</span></h1>
      <p class="by">A unisex salon and academy by {S["owner"]}</p>
      <p class="five">Skin • Laser • Aesthetics • Hair • Nails</p></div>
    </div>
    <div class="face back card">
      <p class="motto">Look beautiful • Feel confident</p>
      <address>{E(ADDRESS)}</address>
      <p><a href="{TEL}" data-track="call">{S["phone_display"]}</a><br>Every day, 10 am to 9 pm</p>
    </div>
  </div>
  <button type="button" class="turn" aria-pressed="false">{ic("flip")}<span>Turn the card over</span></button>
</div>
<div class="actions">{wa_btn()}{call_btn()}</div>
<p class="proof"><a href="{E(MAPS)}" target="_blank" rel="noopener"><b>★ {S["rating"]}</b> from {S["rating_count"]} Google ratings</a> <small>as of {S["rating_as_of"]}</small></p>
<p class="status" data-status></p>
</div>'''

def tile(href, name, text, cls=""):
    return f'<a class="card tile {cls}" href="{href}"><h3>{name}</h3><p>{text}</p></a>'
home = hero + f'''<div class="wrap" id="services"><h2>What we do</h2><div class="tiles">
{tile("bridal.html","Bridal and makeup","Bridal, engagement, reception and party looks, saree draping and pre-bridal packages.","wide")}
{tile("laser-skin.html","Laser and skin","Laser hair reduction, facials and aesthetic treatments.")}
{tile("hair.html","Hair","Cuts, colour, balayage, keratin, botox, rebonding and extensions.")}
{tile("nails-beauty.html","Nails and beauty","Nail extensions and art, lashes, brows, waxing and threading.")}
{tile("men.html","Men","Haircuts, beard work, shaves, skin care and laser.","wide")}
</div><p class="more"><a href="services.html">Search all services</a></p></div>
{photos()}
<div class="wrap how"><h2>Booking takes a minute</h2><ol>
<li><b>Pick your services</b><span>Add as many as you like from any page.</span></li>
<li><b>Choose a day and time</b><span>Any day between 10 am and 9 pm.</span></li>
<li><b>Send it on WhatsApp</b><span>The salon replies to confirm your slot.</span></li></ol></div>
<div class="wrap"><div class="card academy"><h2>Learn at the academy</h2>
<p>The Lush Theory is also an academy run by {S["owner"]}. Ask about current courses, timings and fees.</p>
<a class="btn" href="https://wa.me/91{S["phone"]}?text={U.quote("Hello, I would like to know about courses at The Lush Theory academy.")}" data-track="academy" target="_blank" rel="noopener">{ic("wa")}Ask about courses</a></div></div>
''' + visit_block()
page("index.html", "The Lush Theory | Unisex Salon in Mahavir Enclave, Palam Dabri Road",
     "Unisex salon and academy on Palam Dabri Road, New Delhi. Bridal makeup, laser, skin, hair and nails for women and men. Open 10 am to 9 pm daily.",
     home, cls="home")

# ---------- service pages ----------
service_page("hair.html", "Hair", "Hair Cut, Colour and Keratin in Mahavir Enclave | The Lush Theory",
  "Haircuts, global colour, balayage, keratin, hair botox, smoothening and extensions on Palam Dabri Road, New Delhi. Book on WhatsApp.",
  "Hair", "Cuts, colour and treatments for women and men.",
  [("Hair care and styling", items(HAIR_W, "Women")), ("Hair for men", items(MEN["Hair services"], "Men"))],
  [("How do I choose between keratin, botox and smoothening?", "They do different jobs, and the right one depends on your hair and its past colouring or chemical work. Tell the stylist what you have had done and ask for advice before booking a long slot."),
   ("How long should I keep free for colour?", "Global colour, highlights and balayage can take a few hours, especially on long hair. Mention your hair length when you book.")])

service_page("laser-skin.html", "Laser and skin", "Laser Hair Reduction and Facials near Palam Dabri | The Lush Theory",
  "Laser hair reduction for women and men, HydraFacial, peels and skin treatments on Palam Dabri Road, New Delhi.",
  "Laser and skin", "Laser hair reduction, facials and aesthetic treatments for women and men.",
  [("Facials and skin care", items(W["Skin care and facials"], "Women"))] + TABS["laser"][1] + TABS["aesthetics"][1],
  [("Is laser hair reduction permanent?", "No method promises that. It reduces regrowth over a course of sessions, and results vary with skin, hair colour and hormones."),
   ("What should I do before a laser session?", "Avoid tanning. Do not wax, thread or pluck the area for a few weeks beforehand; shaving is usually fine. Follow the instructions you are given for your skin."),
   ("What should I tell you first?", "Say if you are pregnant or breastfeeding, take any medicine, have a skin condition or have reacted to a treatment before. Ask who will treat you, what their qualification is, and for a patch test.")])

service_page("bridal.html", "Bridal", "Bridal Makeup and Pre-Bridal Packages in Delhi 110045 | The Lush Theory",
  "Bridal, engagement, reception and party makeup, saree draping, and pre-bridal and groom packages on Palam Dabri Road, New Delhi.",
  "Bridal and packages", "Makeup and hair for your functions, with packages for brides, grooms and couples.",
  [("Bridal and makeup", items(W["Bridal and makeup"], "Women")), ("Packages", items(PACK, ""))],
  [("When should I book?", "As soon as your dates are fixed, particularly in the wedding season. Send every function date in one message."),
   ("Can I try the look first?", "Ask about a trial when you enquire, and bring photos of looks you like and of your outfit.")])

service_page("nails-beauty.html", "Nails and beauty", "Nail Extensions, Lashes and Waxing on Palam Dabri Road | The Lush Theory",
  "Nail extensions and nail art, eyelash extensions, brow tinting, threading, Rica waxing, manicure and pedicure in Mahavir Enclave.",
  "Nails and beauty", "Nails, lashes, brows and everyday grooming.",
  [("Beauty and grooming", items(BEAUTY, "Women"))],
  [("I have sensitive skin. What should I do?", "Say so before waxing or tinting and ask for a patch test.")])

service_page("men.html", "Men", "Men's Haircut, Beard and Grooming in Mahavir Enclave | The Lush Theory",
  "Men's haircuts, beard shaping, shaves, facials, de-tan and laser hair reduction on Palam Dabri Road, New Delhi.",
  "For men", "Hair, beard, skin and laser.", TABS["men"][1] + [("Laser for men", items(LAS["Men"], "Laser, Men"))],
  [("Can couples come together?", "Yes. It is a unisex salon, so mention both of you when you book.")])

# ---------- all services ----------
tabbar = "".join(f'<button type="button" role="tab" id="t-{k}" aria-controls="p-{k}">{v[0]}</button>' for k, v in TABS.items())
panels = "".join(f'<div class="panel" role="tabpanel" id="p-{k}" aria-labelledby="t-{k}" data-name="{v[0]}">{menu(v[1])}</div>' for k, v in TABS.items())
page("services.html", "All Services | The Lush Theory Unisex Salon, New Delhi",
     "Search every hair, skin, laser, makeup, nail and grooming service at The Lush Theory and send your choices on WhatsApp.",
     head("All services", "Search, or browse by category. Tap a service to add it to your booking.") +
     f'''<div class="wrap"><div class="tools"><label class="search">{ic("search")}<span class="sr">Search services</span><input type="search" placeholder="Try facial, beard or bridal" autocomplete="off"></label>
<div class="tabs" role="tablist" aria-label="Categories">{tabbar}</div></div>
<p class="note" data-price hidden>Prices are confirmed on WhatsApp. Add the services you want and send your request.</p>
<p class="note" data-none hidden role="status">No service matches. Try a shorter word, or <a href="{E(WA)}" data-wa target="_blank" rel="noopener">ask us on WhatsApp</a>.</p>
<div class="panels">{panels}</div></div>''' + closer(), "All services")

# ---------- book ----------
def hm(m): return f"{m//60:02d}:{m%60:02d}"
def nice(m): return f"{(m//60-1)%12+1}:{m%60:02d} {'am' if m < 720 else 'pm'}"
o, c = (int(S[k][:2]) * 60 + int(S[k][3:]) for k in ("opens", "closes"))
slots = "".join(f'<option value="{hm(m)}">{nice(m)}</option>' for m in range(o, c - 30, 30))
page("book.html", "Book an Appointment | The Lush Theory",
     "Choose your services, day and time, then send the request to The Lush Theory on WhatsApp.",
     head("Book an appointment", "Nothing is charged here. The salon confirms your time on WhatsApp.") + f'''
<noscript><div class="wrap"><p class="note">Turn on JavaScript to build a request, or {wa_btn("message the salon", "")} directly.</p></div></noscript>
<div class="wrap book">
<form id="bf" novalidate>
<fieldset><legend>Your services</legend><div class="chips" aria-live="polite"></div><p class="empty">Nothing selected yet. <a href="services.html">Add services</a>, or just describe what you need below.</p></fieldset>
<label>Your name<input name="n" autocomplete="name" maxlength="60"></label>
<div class="two"><label>Day<input name="d" type="date"></label><label>Time<select name="t"><option value="">Any time</option>{slots}</select></label></div>
<label>Anything we should know<textarea name="m" rows="3" maxlength="500"></textarea></label>
<p class="error" role="alert" hidden></p>
</form>
<div class="card preview"><h2>Your message</h2><p class="msg"></p>
<a class="btn solid send" href="{E(WA)}" data-track="booking" target="_blank" rel="noopener">{ic("wa")}Send on WhatsApp</a>
<p class="small">Opens WhatsApp. You can still edit the message before sending.</p>{call_btn("Call instead")}</div>
</div>''', "Book", cls="booking")

# ---------- visit, 404 ----------
page("visit.html", "Visit Us: Karan Tower, Palam Dabri Road | The Lush Theory",
     f"The Lush Theory, {ADDRESS}. Open every day 10 am to 9 pm. Directions, phone and map.",
     head("Visit the salon", "Walk in, or book ahead so your stylist is free.") + visit_block("h2") +
     faq([("When are you open?", "Every day from 10 am to 9 pm. Call ahead on festivals and holidays."),
          ("Do I need an appointment?", "Booking ahead is best for colour, laser, bridal work and weekends.")]) + closer(), "Visit")
page("404.html", "Page not found | The Lush Theory", "This page does not exist.",
     '<div class="wrap head"><h1>Page not found</h1><p>The link may be old. Go to the <a href="/">home page</a> or <a href="/services.html">browse services</a>.</p></div>')

pages = ["", "services", "bridal", "laser-skin", "hair", "nails-beauty", "men", "book", "visit"]
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
    "".join(f"<url><loc>{BASE}{p}</loc></url>" for p in pages) + "</urlset>\n", "utf-8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n", "utf-8")
(OUT / "site.webmanifest").write_text(json.dumps({"name": S["name"], "short_name": "Lush Theory", "start_url": "/", "display": "browser",
    "background_color": "#0B1426", "theme_color": "#0B1426",
    "icons": [{"src": f"assets/icon-{n}.png", "sizes": f"{n}x{n}", "type": "image/png"} for n in (192, 512)]}), "utf-8")
print("Built", len(pages) + 1, "pages")
