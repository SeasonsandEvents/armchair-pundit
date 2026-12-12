"""Build the search landing pages for the ITP travel guides.

Run from the repo root:
    python3 build_guides.py

Reads the region pages under /racing/, /golf/ and /fishing/ (the source of
truth for which venues are in each book) and writes:
  - the three hub pages, now listing every venue by name
  - /golf/scotland/, /golf/ireland/, /golf/portugal/
  - /fishing/scotland/, /fishing/ireland/
  - /cricket-grounds/
and adds any new URLs to sitemap.xml. Safe to run again.
"""
import html
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).resolve().parent
SITE = "https://injurytimepuzzles.co.uk"
TODAY = date.today().isoformat()
AMZ = "https://www.amazon.co.uk/dp/{}?tag=dermcarm089-21"

BOOKS = {
    "racing": ("The UK and Ireland Racecourse Guide", "B0HT9XGTL5"),
    "golf": ("The UK and Ireland Golf Guide", "B0HSLF8H7F"),
    "wintersun": ("The Winter Sun Golf Guide", "B0HRS1PQ1W"),
    "fishing": ("The UK and Ireland Fishing Guide", "B0HT8DCSQP"),
    "cricket": ("The Cricket Grounds Guide: UK and Ireland", "B0HV2D75W5"),
}

STYLE = """<style>body{margin:0;font-family:Georgia,'Times New Roman',serif;color:#222;background:#faf7f1;line-height:1.5}
header{background:#3e4a3d;color:#fff;padding:1.2rem 1rem}header a{color:#d9a441;text-decoration:none;font:600 .8rem system-ui,sans-serif;letter-spacing:.05em}
h1{margin:.3rem 0 0;font-size:1.6rem}main{max-width:44rem;margin:0 auto;padding:1rem}
.intro{font-size:1rem}ul{list-style:none;padding:0}li{padding:.55rem 0;border-bottom:1px solid #ddd}
li b{display:block}li span{color:#666;font:.9rem system-ui,sans-serif}li a.stay{display:table;margin-top:.25rem;color:#8a5a12;font:600 .85rem system-ui,sans-serif}
li .names{display:block;color:#444;font:.85rem system-ui,sans-serif;margin-top:.2rem}
.book{background:#fff;border:1px solid #d9cfbd;border-radius:8px;padding:.9rem 1rem;margin:1.2rem 0}
.book a.buy{display:inline-block;margin-top:.4rem;background:#1F5B3A;color:#fff;padding:.5rem .9rem;border-radius:6px;text-decoration:none;font:600 .9rem system-ui,sans-serif}
.more{font:.9rem system-ui,sans-serif}.more a{color:#1F5B3A}
footer{color:#666;font:.8rem system-ui,sans-serif;padding:1.5rem 1rem;max-width:44rem;margin:0 auto}footer p{margin:.4rem 0}
h2{font-size:1.1rem;color:#3e4a3d;margin-top:1.4rem}</style>"""

AFFIL = "<p>We may earn a small commission if you book a stay through the links or map on this page, at no extra cost to you.</p>"


def page(path, title, desc, h1, body, footer, back=None):
    url = f"{SITE}{path}"
    t, d = html.escape(title), html.escape(desc)
    head = (f'<!DOCTYPE html>\n<html lang="en-GB"><head><meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{t}</title>\n<meta name="description" content="{d}">\n'
            f'<link rel="canonical" href="{url}">\n'
            f'<meta property="og:title" content="{t}"><meta property="og:description" content="{d}">'
            f'<meta property="og:url" content="{url}"><meta property="og:type" content="website">\n'
            f'<link rel="icon" type="image/png" sizes="48x48" href="/icons/favicon-48.png">\n{STYLE}</head>\n')
    nav = f'<a href="{back[0]}">&larr; {back[1]}</a>' if back else '<a href="/">&larr; INJURY TIME PUZZLES</a>'
    out = (head + f'<body><header>{nav}<h1>{html.escape(h1)}</h1></header>\n<main>{body}</main>'
           f'<footer>{footer}{AFFIL}</footer></body></html>\n')
    dest = ROOT / path.strip("/") / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(out, encoding="utf-8")
    return url


def book_box(key, line):
    name, asin = BOOKS[key]
    return (f'<div class="book"><b>{html.escape(name)}</b><br>{line}<br>'
            f'<a class="buy" href="{AMZ.format(asin)}" target="_blank" rel="noopener">See the book on Amazon</a></div>')


def hub_sections(section):
    """[(country heading, [(slug, region name)])] read from the hub page."""
    src = (ROOT / section / "index.html").read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r"<h2>([^<]+)</h2><ul>(.*?)</ul>", src, re.S):
        regs = re.findall(rf'<a href="/{section}/([a-z0-9-]+)/"><b>([^<]+)</b>', m.group(2))
        if regs:
            out.append((html.unescape(m.group(1)), [(s, html.unescape(n)) for s, n in regs]))
    return out


def region(section, slug):
    """(intro, [li html], [venue names]) from one region page."""
    src = (ROOT / section / slug / "index.html").read_text(encoding="utf-8")
    intro = re.search(r'<p class="intro">(.*?)</p>', src, re.S)
    lis = re.findall(r"<li><b>.*?</li>", src, re.S)
    names = [html.unescape(re.match(r"<li><b>([^<]+)</b>", li).group(1)) for li in lis]
    return (intro.group(1).strip() if intro else ""), lis, names


def hub(section, unit, title, desc, h1, intro, books, foot):
    secs = hub_sections(section)
    parts, total = [intro, books], 0
    for country, regs in secs:
        items = []
        for slug, name in regs:
            _, _, names = region(section, slug)
            total += len(names)
            items.append(f'<li><a href="/{section}/{slug}/"><b>{html.escape(name)}</b></a>'
                         f'<span>{len(names)} {unit}</span>'
                         f'<span class="names">{html.escape(", ".join(names))}</span></li>')
        parts.append(f"<h2>{html.escape(country)}</h2><ul>{''.join(items)}</ul>")
    return page(f"/{section}/", title, desc, h1, "\n".join(parts), foot), secs, total


def roundup(section, path, countries, slugs_only, unit, title, desc, h1, intro, box, foot, back):
    """A landing page gathering several regions, every venue with its stay link."""
    secs = hub_sections(section)
    parts, n = [intro, box], 0
    for country, regs in secs:
        if country not in countries:
            continue
        for slug, name in regs:
            if slugs_only and slug not in slugs_only:
                continue
            rintro, lis, names = region(section, slug)
            n += len(names)
            parts.append(f'<h2>{html.escape(name)}</h2><p>{rintro}</p><ul>{"".join(lis)}</ul>'
                         f'<p class="more"><a href="/{section}/{slug}/">Map of places to stay in {html.escape(name)} &rarr;</a></p>')
    parts.insert(1, f"<p><b>{n} {unit}</b> on this page.</p>")
    return page(path, title, desc, h1, "\n".join(parts), foot, back)


urls = []

# --- racing -------------------------------------------------------------------
RACE_FOOT = ("<p>From <i>The UK &amp; Ireland Racecourse Guide</i> by ITP. Facts checked November 2026. Fixtures, prices "
             "and racecourse policies change, so please check with the racecourse before travelling. Not affiliated with "
             "or endorsed by any racecourse, racing authority or hotel listed.</p>")
u, _, n_race = hub(
    "racing", "racecourses",
    "UK and Irish Racecourses: Every Racecourse, Region by Region",
    "Every racecourse in the UK and Ireland, listed region by region, with maps of places to stay near each one.",
    "Every racecourse in the UK and Ireland",
    '<p class="intro">All the racecourses in Great Britain, Northern Ireland and the Republic of Ireland, from Ascot, '
    'Cheltenham and York to Leopardstown, the Curragh and Galway. Pick a region to see a map of places to stay near '
    'each course, or scan the QR code at the start of each region in the book.</p>',
    book_box("racing", "Getting there, the big meetings and where to stay, for every course in one A5 guide."),
    RACE_FOOT)
urls.append(u)

# --- golf ---------------------------------------------------------------------
GOLF_FOOT = ("<p>From <i>The UK &amp; Ireland Golf Guide</i> and <i>The Winter Sun Golf Guide</i> by ITP. Green fees, "
             "visitor times and opening dates change, so please check with the club before you travel. Not affiliated "
             "with or endorsed by any golf club or hotel listed.</p>")
u, _, n_golf = hub(
    "golf", "courses",
    "Golf Courses in the UK, Ireland and the Winter Sun, Region by Region",
    "The best golf courses in the UK and Ireland, plus winter sun golf in Portugal, Spain, the Canaries, Turkey, "
    "Cyprus and Malta, with places to stay near each course.",
    "Golf courses to play, and where to stay",
    '<p class="intro">The courses in our two golf guides, from the links of Scotland and Ireland to winter sun golf in '
    'the Algarve and the Costa del Sol. Pick a region for a map of places to stay near each course. Looking for one '
    'country? See <a href="/golf/scotland/">golf courses in Scotland</a>, <a href="/golf/ireland/">golf courses in '
    'Ireland</a> or <a href="/golf/portugal/">golf in Portugal</a>.</p>',
    book_box("golf", "Courses to play and places to stay across the UK and Ireland.") +
    book_box("wintersun", "Portugal, Spain, the islands and beyond, for golf when it is cold at home."),
    GOLF_FOOT)
urls.append(u)

urls.append(roundup(
    "golf", "/golf/scotland/", {"Scotland"}, None, "Scottish courses",
    "Golf Courses in Scotland: Where to Play and Where to Stay",
    "Golf courses in Scotland, from St Andrews, Carnoustie and the Ayrshire links to the Highlands and the islands, "
    "with places to stay near every course.",
    "Golf courses in Scotland",
    '<p class="intro">Scotland is the home of golf, and a trip here is on most golfers\' list. These are the courses in '
    'our UK and Ireland guide, region by region, from the Fife coast and East Lothian to Ayrshire, Argyll and the '
    'Highlands. Each one has a link to places to stay nearby.</p>',
    book_box("golf", "All of these Scottish courses, and the rest of the UK and Ireland, in one A5 guide."),
    GOLF_FOOT, ("/golf/", "ALL GOLF REGIONS")))

urls.append(roundup(
    "golf", "/golf/ireland/", {"Northern Ireland", "Republic of Ireland"}, None, "Irish courses",
    "Golf Courses in Ireland: Where to Play and Where to Stay",
    "Golf courses in Ireland, north and south, from the Dublin links to the south-west coast and Northern Ireland, "
    "with places to stay near every course.",
    "Golf courses in Ireland",
    '<p class="intro">Ireland has some of the finest links golf anywhere, north and south of the border. These are the '
    'courses in our UK and Ireland guide, from Northern Ireland and Dublin to the west and south-west coasts, each with '
    'a link to places to stay nearby.</p>',
    book_box("golf", "Every course on this page, plus England, Scotland and Wales, in one A5 guide."),
    GOLF_FOOT, ("/golf/", "ALL GOLF REGIONS")))

urls.append(roundup(
    "golf", "/golf/portugal/", {"Portugal"}, None, "Portuguese courses",
    "Golf in Portugal: Algarve, Lisbon and Madeira Courses and Where to Stay",
    "Plan a golf holiday in Portugal: courses in the Algarve, around Lisbon and the Silver Coast, and on Madeira and "
    "Porto Santo, with places to stay near each one.",
    "Golf in Portugal",
    '<p class="intro">Portugal is the favourite winter sun golf trip for many UK golfers: mild winters, short flights and '
    'a lot of courses close together. These are the courses in our Winter Sun guide, from the Algarve to Lisbon, the '
    'Silver Coast and Madeira, each with a link to places to stay nearby.</p>',
    book_box("wintersun", "Portugal, Spain, the Canaries, Turkey, Cyprus and Malta in one guide."),
    GOLF_FOOT, ("/golf/", "ALL GOLF REGIONS")))

# --- fishing ------------------------------------------------------------------
FISH_FOOT = ("<p>From <i>The UK &amp; Ireland Fishing Guide</i> by ITP. Permits, prices and seasons change, and you "
             "need the right rod licence or permit for each water, so please check with the club or fishery before "
             "you go. Not affiliated with or endorsed by any club, fishery or hotel listed.</p>")
u, _, n_fish = hub(
    "fishing", "waters",
    "Fishing in the UK and Ireland: Rivers, Lochs and Loughs by Region",
    "Where to fish in the UK and Ireland: salmon and trout rivers, lochs and loughs, region by region, with places "
    "to stay near each water.",
    "Where to fish in the UK and Ireland",
    '<p class="intro">Rivers, lochs and loughs open to visiting anglers, from the Tweed, Tay and Spey to the Wye, the '
    'Welsh rivers and the great loughs of Ireland. Pick a region for a map of places to stay near each water. See also '
    '<a href="/fishing/scotland/">fishing in Scotland</a> and <a href="/fishing/ireland/">fishing in Ireland</a>.</p>',
    book_box("fishing", "Rivers, lochs and loughs, with permits and where to stay, in one A5 guide."),
    FISH_FOOT)
urls.append(u)

urls.append(roundup(
    "fishing", "/fishing/scotland/", {"Scotland"}, None, "Scottish waters",
    "Salmon and Trout Fishing in Scotland: Rivers, Lochs and Where to Stay",
    "Salmon and trout fishing in Scotland: the Tweed, Tay, Spey, Don and the Highland lochs, with permit holders and "
    "places to stay near each water.",
    "Salmon and trout fishing in Scotland",
    '<p class="intro">The great Scottish salmon rivers, the Tweed, Tay, Spey and Don, and the trout lochs from Loch '
    'Leven to Orkney. Association and town waters give an affordable way onto famous fishing. Each water below names '
    'who sells the permit and links to places to stay nearby.</p>',
    book_box("fishing", "Every Scottish water here, plus England, Wales and Ireland, in one A5 guide."),
    FISH_FOOT, ("/fishing/", "ALL FISHING REGIONS")))

urls.append(roundup(
    "fishing", "/fishing/ireland/", {"Northern Ireland", "Republic of Ireland"}, None, "Irish waters",
    "Fishing in Ireland: Rivers and Loughs, North and South",
    "Fishing in Ireland, north and south: rivers and loughs open to visiting anglers, with permit holders and places "
    "to stay near each water.",
    "Fishing in Ireland",
    '<p class="intro">Ireland is a wonderful place to fish, from the big limestone loughs of the west to the rivers of '
    'Northern Ireland. These are the waters in our guide, each with who sells the permit and a link to places to stay '
    'nearby.</p>',
    book_box("fishing", "Every Irish water here, plus England, Scotland and Wales, in one A5 guide."),
    FISH_FOOT, ("/fishing/", "ALL FISHING REGIONS")))

# --- cricket grounds ----------------------------------------------------------
GROUNDS = [
    ("England and Wales: the county grounds", [
        ("Lord's", "Middlesex", "St John's Wood, London"),
        ("The Oval", "Surrey", "Kennington, London"),
        ("Edgbaston", "Warwickshire", "Birmingham"),
        ("Old Trafford", "Lancashire", "Manchester"),
        ("Headingley", "Yorkshire", "Leeds"),
        ("Trent Bridge", "Nottinghamshire", "Nottingham"),
        ("The Rose Bowl", "Hampshire", "West End, Southampton"),
        ("Sophia Gardens", "Glamorgan", "Cardiff"),
        ("Riverside Ground", "Durham", "Chester-le-Street"),
        ("County Ground, Taunton", "Somerset", "Taunton"),
        ("County Ground, Bristol", "Gloucestershire", "Bristol"),
        ("County Ground, Hove", "Sussex", "Hove"),
        ("St Lawrence Ground", "Kent", "Canterbury"),
        ("County Ground, Chelmsford", "Essex", "Chelmsford"),
        ("Grace Road", "Leicestershire", "Leicester"),
        ("County Ground, Northampton", "Northamptonshire", "Northampton"),
        ("County Ground, Derby", "Derbyshire", "Derby"),
        ("New Road", "Worcestershire", "Worcester"),
    ]),
    ("Scotland and Ireland", [
        ("The Grange", "Scotland", "Edinburgh"),
        ("Malahide", "Ireland", "Malahide, County Dublin"),
        ("Stormont", "Ireland", "Belfast"),
        ("Bready", "Ireland", "Bready, County Tyrone"),
    ]),
]


def ground_li(name, team, place):
    q = quote_plus(f"{name}, {place}")
    return (f'<li><b>{html.escape(name)}</b><span>{html.escape(team)} · {html.escape(place)}</span><br>'
            f'<a class="stay" href="https://www.stay22.com/allez/roam?aid=injurytimepuzzles&amp;address={q}'
            f'&amp;campaign=cricket-grounds" rel="sponsored noopener" target="_blank">Places to stay near this ground &rarr;</a></li>')


body = ['<p class="intro">The home grounds of all eighteen first-class counties, where England play their Tests and '
        'the county game is played, plus the main international grounds in Scotland and Ireland. Planning a day at a '
        'Test or a few days following your county? Each ground links to places to stay nearby.</p>',
        book_box("cricket", "Every ground in the UK and Ireland, with places to stay, in one A5 guide.")]
for head, rows in GROUNDS:
    body.append(f"<h2>{html.escape(head)}</h2><ul>{''.join(ground_li(*r) for r in rows)}</ul>")
body.append('<p class="more">Fancy a quiz while you wait for play to start? Try a free <a href="/puzzles/cricket-england-v-australia-2005/">Ashes crossword</a>.</p>')
urls.append(page(
    "/cricket-grounds/",
    "Cricket Grounds in England, Wales, Scotland and Ireland: Where to Stay",
    "The cricket grounds of England and Wales, all eighteen county homes and the Test venues, plus Scotland and "
    "Ireland, with places to stay near each ground.",
    "Cricket grounds in the UK and Ireland",
    "\n".join(body),
    "<p>From <i>The Cricket Grounds Guide: UK and Ireland</i> by ITP. Ground names often change with sponsorship; we "
    "use the names most fans know. Please check fixtures and tickets with the county before you travel. Not affiliated "
    "with or endorsed by any county, board or hotel listed.</p>"))

# --- sitemap ------------------------------------------------------------------
sm_path = ROOT / "sitemap.xml"
sm = sm_path.read_text(encoding="utf-8")
have = set(re.findall(r"<loc>([^<]+)</loc>", sm))
add = "".join(f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>monthly</changefreq>\n  </url>\n"
              for u in urls if u not in have)
sm_path.write_text(sm.replace("</urlset>", add + "</urlset>"), encoding="utf-8")

print(f"racing {n_race}, golf {n_golf}, fishing {n_fish} venues; {len(urls)} pages written")
