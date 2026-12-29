# Run by build_guides.py (exec'd into its namespace). Builds the cricket grounds,
# campsite and whisky pages from the book fact files in data/.
import json


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def stay_link(place, campaign, label):
    q = quote_plus(place)
    return (f'<a class="stay" href="https://www.stay22.com/allez/roam?aid=injurytimepuzzles&amp;address={q}'
            f'&amp;campaign={campaign}" rel="sponsored noopener" target="_blank">{label} &rarr;</a>')


def ok(v):
    v = (v or "").strip()
    return bool(v) and not v.lower().startswith(("not stated", "unverified", "n/a", "conflicting"))


def first(v):
    return (v or "").split(" - ")[0].split(" (")[0].strip()


def e(s):
    return html.escape(s or "")


def cap(s):
    return s[0].upper() + s[1:]


# --- cricket grounds (from the book's fact file) ------------------------------
GR = load("cricket_grounds.json")
GR_ORDER = ["London", "South East England", "South West England", "East of England", "Midlands",
            "North West England", "Yorkshire & North East England", "Wales", "Scotland",
            "Northern Ireland", "Republic of Ireland"]


def ground_li(g):
    bits = [g["town"]]
    if ok(g["county"]) and g["county"] not in g["town"]:
        bits.append(g["county"])
    return (f'<li><b>{e(g["ground"])}</b><span>{e(" · ".join(bits))}</span>'
            f'<span class="names">{e(g["home_of"])}</span>'
            + stay_link(f'{g["ground"]}, {g["town"]}', "cricket-grounds", "Places to stay near this ground") + "</li>")


body = ['<p class="intro">Every ground in our guide: the homes of all eighteen first-class counties, where England '
        'play their Tests, plus the outgrounds and festival weeks that county members love, and the international '
        'grounds of Scotland and Ireland. Each ground links to places to stay nearby.</p>',
        book_box("cricket", "Every ground on this page, with getting there, tickets and where to stay, in one A5 guide."),
        f"<p><b>{len(GR)} grounds</b> on this page.</p>"]
for reg in GR_ORDER:
    rows = sorted([g for g in GR if g["region"] == reg],
                  key=lambda g: (not g["home_of"].startswith("Home"), g["ground"]))
    if rows:
        body.append(f"<h2>{e(reg)}</h2><ul>{''.join(ground_li(g) for g in rows)}</ul>")
assert sum(1 for g in GR if g["region"] in GR_ORDER) == len(GR), "cricket region missing from GR_ORDER"
body.append('<p class="more">Fancy a quiz while you wait for play to start? Try a free '
            '<a href="/puzzles/cricket-england-v-australia-2005/">Ashes crossword</a>.</p>')
urls.append(page(
    "/cricket-grounds/",
    "Cricket Grounds in England, Wales, Scotland and Ireland: Where to Stay",
    "Every county cricket ground in England and Wales, the outgrounds and festival venues, plus Scotland and "
    "Ireland, with places to stay near each ground.",
    "Cricket grounds in the UK and Ireland",
    "\n".join(body),
    "<p>From <i>The Cricket Grounds Guide: UK and Ireland</i> by ITP. Facts checked November 2026. Ground names often "
    "change with sponsorship; we use the names most fans know. Please check fixtures and tickets with the county "
    "before you travel. Not affiliated with or endorsed by any county, board or hotel listed.</p>"))

# --- campsites -----------------------------------------------------------------
BOOKS["campsites"] = ("Campervan & Motorhome Campsites: UK and Ireland", "B0HSLFM268")
CS = load("campsites.json")
CAMP_FOOT = ("<p>From <i>Campervan &amp; Motorhome Campsites: UK and Ireland</i>. Facts checked November 2026 from "
             "each site's own website. Seasons, prices and rules on dogs and pitches change, so please check with the "
             "campsite before you travel. Not affiliated with or endorsed by any campsite, club or pub listed.</p>")
GENERIC = ("caravanclub.co.uk", "campingandcaravanningclub.co.uk", "pitchup.com")
LAKES = ("cumbria", "lake district", "keswick", "ambleside", "windermere", "coniston", "penrith", "ullswater",
         "borrowdale", "kendal", "cockermouth", "eskdale", "wasdale", "langdale", "grasmere", "kirkby lonsdale")


def is_lakes(c):
    t = " ".join([c["address"], c["nearest_town"], c["character_note"]]).lower()
    return any(w in t for w in LAKES)


def camp_li(c):
    tags = []
    if ok(c["nearest_town"]):
        tags.append(c["nearest_town"])
    if first(c["dogs"]).startswith("Yes"):
        tags.append("dogs welcome")
    if first(c["electric_hookups"]).startswith("Yes"):
        tags.append("electric hook-ups")
    if c["adults_only_or_family"].lower().startswith("adults only"):
        tags.append("adults only")
    if "open all year" in c["open_season"].lower():
        tags.append("open all year")
    out = f'<li><b>{e(c["campsite_name"])}</b><span>{e(" · ".join(tags))}</span>'
    if ok(c["character_note"]):
        out += f'<span class="names">{e(c["character_note"])}</span>'
    if c["pub1_name"]:
        try:
            d = f'{float(c["pub1_distance_miles"]):.1f} miles'
        except ValueError:
            d = ""
        gbg = ", in the Good Beer Guide" if c["pub1_gbg"] == "Yes" else ""
        out += f'<span class="names">Nearest good pub: {e(c["pub1_name"])}{" (" + d + gbg + ")" if d else ""}</span>'
    w = c["website"].strip()
    if w.startswith("http") and not any(w.rstrip("/").endswith(g) for g in GENERIC):
        out += f'<a class="stay" href="{e(w)}" rel="noopener nofollow" target="_blank">Campsite website &rarr;</a>'
    return out + "</li>"


CAMP_PAGES = [
    # slug, regions, hub label, h1, title, desc, intro
    ("scotland", ["Scotland"], "Scotland", "Campervan and motorhome campsites in Scotland",
     "Campsites in Scotland for Campervans and Motorhomes, with the Nearest Good Pub",
     "Van-friendly campsites in Scotland, from the Borders to the Highlands and islands: hook-ups, dogs, open "
     "seasons and the nearest good pub for each site.",
     "Scotland is made for a van trip: the North Coast 500, the Cairngorms, Skye and the quiet roads of Galloway. "
     "These are the Scottish campsites in our guide that take campervans and motorhomes, with what each offers and "
     "the nearest good pub."),
    ("wales", ["Wales"], "Wales", "Campervan and motorhome campsites in Wales",
     "Campsites in Wales for Campervans and Motorhomes, with the Nearest Good Pub",
     "Van-friendly campsites in Wales, from Snowdonia and Anglesey to Pembrokeshire and the Brecon Beacons, with "
     "hook-ups, dogs, open seasons and the nearest good pub.",
     "From the Pembrokeshire coast to Eryri (Snowdonia), Anglesey and the Brecon Beacons, Wales packs a lot into a "
     "short drive. These are the Welsh campsites in our guide that welcome campervans and motorhomes."),
    ("lake-district-and-north-west", ["North West"], "The Lake District and North West England",
     "Campsites in the Lake District and North West England",
     "Lake District Campsites for Campervans and Motorhomes, plus the North West",
     "Van-friendly campsites in the Lake District and Cumbria, plus Lancashire, Cheshire and the rest of the North "
     "West, with hook-ups, dogs and the nearest good pub.",
     "The Lake District is one of the most searched-for camping spots in England, and for good reason. These are the sites "
     "in our guide in Cumbria and the Lakes, then the rest of the North West, each with the nearest good pub."),
    ("yorkshire", ["Yorkshire and The Humber"], "Yorkshire", "Campervan and motorhome campsites in Yorkshire",
     "Campsites in Yorkshire for Campervans and Motorhomes, with the Nearest Good Pub",
     "Van-friendly campsites in Yorkshire: the Dales, the North York Moors, the coast and York itself, with "
     "hook-ups, dogs and the nearest good pub.",
     "The Dales, the Moors, the coast from Whitby to Bridlington, and York: Yorkshire is big enough for a week in "
     "the van. These are the Yorkshire sites in our guide, each with the nearest good pub."),
    ("south-west", ["South West"], "The South West", "Campervan and motorhome campsites in the South West",
     "Campsites in Cornwall, Devon and the South West for Campervans and Motorhomes",
     "Van-friendly campsites in Cornwall, Devon, Dorset, Somerset and the rest of the South West, with hook-ups, "
     "dogs and the nearest good pub.",
     "Cornwall, Devon, Dorset and Somerset are the classic summer van trip. These are the South West sites in our "
     "guide, each with what it offers and the nearest good pub."),
    ("south-east-and-london", ["South East", "London"], "The South East and London",
     "Campervan and motorhome campsites in the South East and London",
     "Campsites in the South East and London for Campervans and Motorhomes",
     "Van-friendly campsites across the South East of England, plus two London sites, with hook-ups, dogs and "
     "the nearest good pub.",
     "From the South Downs to the coast, plus two London sites for a city break in the van. These are the South "
     "East sites in our guide, each with the nearest good pub."),
    ("east-of-england", ["East of England"], "The East of England",
     "Campervan and motorhome campsites in the East of England",
     "Campsites in Norfolk, Suffolk and the East of England for Campervans and Motorhomes",
     "Van-friendly campsites in the East of England, including Norfolk and Suffolk, with hook-ups, dogs and the "
     "nearest good pub.",
     "Big skies, the Broads and the coast. These are the East of England sites in our guide, each with the nearest "
     "good pub."),
    ("midlands", ["East Midlands", "West Midlands"], "The Midlands", "Campervan and motorhome campsites in the Midlands",
     "Campsites in the Peak District and the Midlands for Campervans and Motorhomes",
     "Van-friendly campsites across the East and West Midlands, including the Peak District, with hook-ups, dogs "
     "and the nearest good pub.",
     "The Peak District, the hills of the west and the Lincolnshire side. These are the Midlands sites in our "
     "guide, East then West, each with the nearest good pub."),
    ("north-east", ["North East"], "The North East", "Campervan and motorhome campsites in the North East",
     "Campsites in Northumberland and the North East for Campervans and Motorhomes",
     "Van-friendly campsites in Northumberland, County Durham and the North East, with hook-ups, dogs and the "
     "nearest good pub.",
     "Castles, empty beaches and Hadrian's Wall. These are the North East sites in our guide, each with the nearest "
     "good pub."),
    ("northern-ireland", ["Northern Ireland"], "Northern Ireland",
     "Campervan and motorhome campsites in Northern Ireland",
     "Campsites in Northern Ireland for Campervans and Motorhomes, with the Nearest Good Pub",
     "Van-friendly campsites in Northern Ireland, from the Causeway Coast to the Mournes and Fermanagh, with "
     "hook-ups, dogs and the nearest good pub.",
     "The Causeway Coastal Route is one of the great drives anywhere, and the Mournes and the Fermanagh lakes are "
     "not far behind. These are the Northern Ireland sites in our guide."),
    ("ireland", ["Republic of Ireland"], "Republic of Ireland",
     "Camping in Ireland: campsites for campervans and motorhomes",
     "Camping in Ireland: Campsites for Campervans and Motorhomes, Wild Atlantic Way and Beyond",
     "Van-friendly campsites in the Republic of Ireland, along the Wild Atlantic Way and across the country, with "
     "hook-ups, dogs and the nearest good pub.",
     "The Wild Atlantic Way, Kerry, Connemara and the sunny south east. These are the campsites in the Republic of "
     "Ireland in our guide that welcome campervans and motorhomes."),
]
assert sum(len(p[1]) for p in CAMP_PAGES) == len({c["region"] for c in CS}), "campsite region not covered"

camp_hub = []
for slug, regs, label, h1, title, desc, intro in CAMP_PAGES:
    rows = sorted([c for c in CS if c["region"] in regs], key=lambda c: c["campsite_name"])
    parts = [f'<p class="intro">{e(intro)}</p>',
             book_box("campsites", "Every site here and the rest of the UK and Ireland, each with the nearest good "
                                   "pub and a page for your own notes, in one A5 guide."),
             f"<p><b>{len(rows)} campsites</b> on this page.</p>"]
    if slug == "lake-district-and-north-west":
        parts.append("<h2>The Lake District and Cumbria</h2><ul>" + "".join(camp_li(c) for c in rows if is_lakes(c)) + "</ul>")
        parts.append("<h2>The rest of the North West</h2><ul>" + "".join(camp_li(c) for c in rows if not is_lakes(c)) + "</ul>")
    elif len(regs) > 1:
        for r in regs:
            parts.append(f"<h2>{e(r)}</h2><ul>" + "".join(camp_li(c) for c in rows if c["region"] == r) + "</ul>")
    else:
        parts.append("<ul>" + "".join(camp_li(c) for c in rows) + "</ul>")
    parts.append('<p class="more">See also <a href="/campsites/dog-friendly/">dog-friendly campsites</a> and '
                 '<a href="/campsites/adults-only/">adults-only campsites</a>.</p>')
    urls.append(page(f"/campsites/{slug}/", title, desc, h1, "\n".join(parts), CAMP_FOOT,
                     ("/campsites/", "ALL CAMPSITE REGIONS")))
    camp_hub.append((slug, label, rows))

# adults only: full entries
parts = ['<p class="intro">For a peaceful few nights without the playground. These are the campsites in our guide '
         'that say they are adults only, region by region.</p>',
         book_box("campsites", "Dogs, hook-ups, seasons and the nearest good pub for every site, in one A5 guide.")]
n = 0
for slug, label, rows in camp_hub:
    sub = [c for c in rows if c["adults_only_or_family"].lower().startswith("adults only")]
    if sub:
        n += len(sub)
        parts.append(f"<h2>{e(label)}</h2><ul>" + "".join(camp_li(c) for c in sub) + "</ul>")
parts.insert(2, f"<p><b>{n} adults-only campsites</b> on this page.</p>")
urls.append(page("/campsites/adults-only/",
                 "Adults-Only Campsites in the UK and Ireland for Campervans and Motorhomes",
                 "Quiet, adults-only campsites that take campervans and motorhomes across the UK and Ireland, with "
                 "the nearest good pub for each.",
                 "Adults-only campsites for campervans and motorhomes", "\n".join(parts), CAMP_FOOT,
                 ("/campsites/", "ALL CAMPSITE REGIONS")))

# dog friendly: names per region (too many for full entries)
parts = ['<p class="intro">Most campsites in our guide welcome dogs. These are the ones that say so on their own '
         'website, region by region. Open a region for each site\'s details and the nearest good pub.</p>',
         book_box("campsites", "Dogs, hook-ups, seasons and the nearest good pub for every site, in one A5 guide.")]
n = 0
for slug, label, rows in camp_hub:
    sub = [c["campsite_name"] for c in rows if first(c["dogs"]).startswith("Yes")]
    n += len(sub)
    parts.append(f'<h2><a href="/campsites/{slug}/">{e(label)}</a></h2><p class="names">{e(", ".join(sub))}</p>')
parts.insert(2, f"<p><b>{n} dog-friendly campsites</b> on this page.</p>")
urls.append(page("/campsites/dog-friendly/",
                 "Dog-Friendly Campsites in the UK and Ireland for Campervans and Motorhomes",
                 "Dog-friendly campsites that take campervans and motorhomes across England, Scotland, Wales and "
                 "Ireland, listed region by region.",
                 "Dog-friendly campsites for campervans and motorhomes", "\n".join(parts), CAMP_FOOT,
                 ("/campsites/", "ALL CAMPSITE REGIONS")))

parts = ['<p class="intro">Campsites across the UK and Ireland that welcome campervans and motorhomes, each checked '
         'against the site\'s own website, with electric hook-ups, dogs, open seasons and the nearest good pub, '
         'judged by its place in CAMRA\'s Good Beer Guide. Pick a region, or see the '
         '<a href="/campsites/dog-friendly/">dog-friendly</a> and <a href="/campsites/adults-only/">adults-only</a> '
         'lists.</p>',
         book_box("campsites", "Every site, with the nearest good pub and a page for your own notes, in one A5 guide."),
         f"<p><b>{sum(len(r) for _, _, r in camp_hub)} campsites</b> in {len(camp_hub)} regions.</p><ul>"]
for slug, label, rows in camp_hub:
    parts.append(f'<li><a href="/campsites/{slug}/"><b>{e(label)}</b></a><span>{len(rows)} campsites</span></li>')
parts.append("</ul>")
urls.append(page("/campsites/",
                 "Motorhome and Campervan Campsites in the UK and Ireland, Region by Region",
                 "Motorhome and campervan campsites across the UK and Ireland, region by region, with hook-ups, "
                 "dogs, open seasons and the nearest good pub for every site.",
                 "Campervan and motorhome campsites in the UK and Ireland", "\n".join(parts), CAMP_FOOT))

# --- whisky --------------------------------------------------------------------
BOOKS["whisky"] = ("The UK and Ireland Whisky Distillery Guide", "B0HV2JWKKZ")
WH = load("whisky.json")
WH_FOOT = ("<p>From <i>The UK and Ireland Whisky Distillery Guide</i> by ITP. Facts checked November 2026. Tours, "
           "prices and opening times change, and many distilleries need booking, so please check with the distillery "
           "before you travel. Please enjoy responsibly and never drink and drive. Not affiliated with or endorsed by "
           "any distillery or hotel listed.</p>")


def dist_li(d):
    bits = [d["town"]]
    if ok(d["area"]) and d["area"] != d["town"]:
        bits.append(d["area"])
    if ok(d["founded"]):
        bits.append(f'founded {d["founded"]}')
    out = f'<li><b>{e(d["distillery"])}</b><span>{e(" · ".join(bits))}</span>'
    if ok(d["note"]):
        out += f'<span class="names">{e(d["note"])}</span>'
    if ok(d["tour_from"]):
        out += f'<span class="names">Tours and tastings: {e(d["tour_from"])}</span>'
    w = d["official_website"].strip()
    if w.startswith("http"):
        out += f'<a class="stay" href="{e(w)}" rel="noopener nofollow" target="_blank">Distillery website &rarr;</a>'
    out += stay_link(f'{d["distillery"]} distillery, {d["town"]}', "whisky", "Places to stay nearby")
    return out + "</li>"


WH_PAGES = [
    ("speyside", ["Speyside"], "Speyside whisky distilleries to visit",
     "Speyside Distilleries: Every Distillery You Can Visit, with Tours and Where to Stay",
     "The Speyside whisky distilleries you can visit, around Dufftown, Aberlour, Rothes and the Spey, with tours, "
     "prices and places to stay nearby.",
     "Speyside has more distilleries than anywhere else in Scotland, most of them a short drive apart along the "
     "Spey. These are the Speyside distilleries in our guide that welcome visitors."),
    ("islay", ["Islay"], "Islay whisky distilleries to visit",
     "Islay Distilleries: Every Distillery on the Island, with Tours and Where to Stay",
     "The Islay whisky distilleries you can visit, the famous peaty names and the newcomers, with tours, prices and "
     "places to stay.",
     "A ferry ride from Kennacraig and you are on the whisky island: peat smoke, sea air and a distillery round "
     "every bay. These are the Islay distilleries in our guide."),
    ("campbeltown", ["Campbeltown"], "Campbeltown whisky distilleries",
     "Campbeltown Distilleries to Visit, with Tours and Where to Stay",
     "The Campbeltown whisky distilleries you can visit on the Kintyre peninsula, with tours, prices and places "
     "to stay.",
     "Once one of the busiest whisky towns in the world, Campbeltown on the Kintyre peninsula is Scotland's "
     "smallest whisky region, and well worth the long drive."),
    ("highlands", ["Highlands"], "Highland whisky distilleries to visit",
     "Highland Whisky Distilleries to Visit, with Tours and Where to Stay",
     "The Highland whisky distilleries you can visit, from Perthshire to the far north, with tours, prices and "
     "places to stay nearby.",
     "The Highlands cover the biggest stretch of Scotland's whisky map, from Perthshire's glens to the far north "
     "coast. These are the Highland distilleries in our guide that welcome visitors."),
    ("islands", ["Islands"], "Island whisky distilleries to visit",
     "Island Whisky Distilleries to Visit: Skye, Orkney, Arran and More",
     "The Scottish island whisky distilleries you can visit beyond Islay, with tours, prices and places to stay.",
     "Each island distillery is a trip in itself, with a ferry crossing as part of the fun. These are the island "
     "distilleries in our guide (Islay has its own page)."),
    ("lowlands", ["Lowlands"], "Lowland whisky distilleries to visit",
     "Lowland Whisky Distilleries: Edinburgh, Glasgow and the South of Scotland",
     "The Lowland whisky distilleries you can visit, in and around Edinburgh, Glasgow and the south of Scotland, "
     "with tours and places to stay.",
     "Easy to reach from Edinburgh and Glasgow, the Lowland distilleries are a good place to start. These are the "
     "Lowland distilleries in our guide."),
    ("ireland", ["Republic of Ireland", "Northern Ireland"], "Irish whiskey distilleries to visit, north and south",
     "Irish Whiskey Distilleries to Visit, North and South, with Where to Stay",
     "The Irish whiskey distilleries you can visit in the Republic and Northern Ireland, with tours, prices and "
     "places to stay.",
     "Irish whiskey is booming again, with new distilleries opening their doors north and south of the border. "
     "These are the distilleries in our guide."),
    ("wales-and-england", ["Wales", "England", "Isle of Man & Channel Islands"],
     "Welsh and English whisky distilleries to visit",
     "Welsh Whisky and English Whisky Distilleries to Visit, with Where to Stay",
     "The Welsh and English whisky distilleries you can visit, plus the Isle of Man, with tours, prices and places "
     "to stay.",
     "Whisky is not only Scottish and Irish any more. Wales and England now have distilleries well worth a visit. "
     "These are the ones in our guide."),
]
assert sum(len(p[1]) for p in WH_PAGES) == len({d["region"] for d in WH}), "whisky region not covered"

wh_hub = []
for slug, regs, h1, title, desc, intro in WH_PAGES:
    rows = sorted([d for d in WH if d["region"] in regs], key=lambda d: d["distillery"])
    parts = [f'<p class="intro">{e(intro)}</p>',
             book_box("whisky", "Every distillery here and the rest of the UK and Ireland, with tours, getting there "
                                "and where to stay, in one A5 guide."),
             f"<p><b>{len(rows)} distilleries</b> on this page.</p>"]
    if len(regs) > 1:
        for r in regs:
            sub = [d for d in rows if d["region"] == r]
            if sub:
                parts.append(f"<h2>{e(r)}</h2><ul>" + "".join(dist_li(d) for d in sub) + "</ul>")
    else:
        parts.append("<ul>" + "".join(dist_li(d) for d in rows) + "</ul>")
    urls.append(page(f"/whisky/{slug}/", title, desc, h1, "\n".join(parts), WH_FOOT, ("/whisky/", "ALL WHISKY REGIONS")))
    wh_hub.append((slug, h1, rows))

parts = ['<p class="intro">Every whisky distillery in Scotland, Ireland, Wales and England in our guide that '
         'welcomes visitors, region by region, with tours, prices and places to stay. Driving? Many distilleries '
         'offer a driver\'s dram to take home.</p>',
         book_box("whisky", "All the distilleries, with tours, getting there and where to stay, in one A5 guide."),
         '<div class="book"><b>Keep a record of every visit</b><br>Our printable Whisky Distillery Passport has a page '
         'for each distillery, to note the date, the dram and the verdict.<br><a class="buy" '
         'href="https://www.etsy.com/uk/listing/4635308994/whisky-distillery-passport-uk-ireland" target="_blank" '
         'rel="noopener">See the passport on Etsy</a></div>',
         f"<p><b>{len(WH)} distilleries</b> in {len(wh_hub)} regions.</p><ul>"]
for slug, h1, rows in wh_hub:
    parts.append(f'<li><a href="/whisky/{slug}/"><b>{e(cap(h1))}</b></a><span>{len(rows)} distilleries</span>'
                 f'<span class="names">{e(", ".join(d["distillery"] for d in rows))}</span></li>')
parts.append("</ul>")
urls.append(page("/whisky/",
                 "Whisky Distilleries to Visit in Scotland, Ireland, Wales and England",
                 "Every whisky distillery you can visit in Scotland, Ireland, Wales and England, region by region: "
                 "Speyside, Islay, the Highlands and islands, with tours and where to stay.",
                 "Whisky distilleries to visit in the UK and Ireland", "\n".join(parts), WH_FOOT))

# --- football grounds: the 92 -------------------------------------------------
# Amazon ASIN goes here once the book is published; until then the page sells the Etsy tracker.
FB_ASIN = "B0HVXSQ6FC"
ETSY_92 = "https://www.etsy.com/uk/listing/4635307326/the-92-football-grounds-tracker"
FB = load("football_grounds.json")
FB_FOOT = ("<p>From <i>The 92: A Football Grounds Guide for England and Wales</i> by ITP. Facts checked December 2026 for the 2026-27 season. "
           "Ground names change with sponsorship and clubs move between divisions, so please check tickets and away "
           "arrangements with the club before you travel. Not affiliated with or endorsed by any club, league or hotel "
           "listed.</p>")


def fb_li(g):
    bits = [g["town"]]
    if ok(g["opened"]):
        bits.append(f'opened {g["opened"]}')
    if ok(g["capacity"]):
        bits.append(f'capacity {g["capacity"].replace("About ", "about ")}')
    out = f'<li><b>{e(g["ground"])}</b><span>{e(g["club"])} · {e(" · ".join(bits))}</span>'
    if ok(g["note"]):
        out += f'<span class="names">{e(g["note"])}</span>'
    return out + stay_link(f'{g["ground"]}, {g["town"]}', "football-grounds", "Places to stay near this ground") + "</li>"


def fb_box():
    out = ('<div class="book"><b>Ticking off the 92?</b><br>Our printable 92 Football Grounds Tracker has a page for '
           'every ground, to log the date, the score and who you went with.<br>'
           f'<a class="buy" href="{ETSY_92}" target="_blank" rel="noopener">See the tracker on Etsy</a></div>')
    if FB_ASIN:
        BOOKS["football"] = ("The 92: A Football Grounds Guide for England and Wales", FB_ASIN)
        out = book_box("football", "Every ground, with getting there, away tickets and where to stay, in one A5 guide.") + out
    return out


parts = ['<p class="intro">All 92 grounds in the Premier League and the English Football League for the 2026-27 '
         'season, division by division, with when each opened, its capacity and a link to places to stay nearby. '
         'Doing the 92? Every one of them is here.</p>', fb_box(), "<p><b>92 grounds</b> on this page.</p>"]
for lg in ["Premier League", "Championship", "League One", "League Two"]:
    rows = sorted([g for g in FB if g["league"] == lg], key=lambda g: g["club"])
    parts.append(f"<h2>{e(lg)}</h2><ul>" + "".join(fb_li(g) for g in rows) + "</ul>")
assert len(FB) == 92
urls.append(page("/football-grounds/",
                 "Football Grounds Guide: All 92 Premier League and Football League Grounds",
                 "A guide to all 92 football grounds in England and Wales for 2026-27, Premier League to League Two, "
                 "with when each opened, capacity and places to stay nearby.",
                 "The 92: every football ground in England and Wales", "\n".join(parts), FB_FOOT))
