#!/usr/bin/env python3
"""Static site builder.

Posts are Markdown files in content/posts/<slug>.md with a front matter block.
Only posts dated on or before today (New York time) are built, so a daily
GitHub Actions run publishes queued posts on their dates.

  python3 src/build.py [--date YYYY-MM-DD]
"""
import datetime as dt, html, json, os, re, shutil, sys
from zoneinfo import ZoneInfo

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)
sys.path.insert(0, SRC)
import md
from theme import Theme

CFG = json.load(open(os.path.join(SRC, "site.json"), encoding="utf-8"))
REPO = os.environ.get("SITE_REPO") or CFG["repo"]
BASE = f"https://{CFG['owner']}.github.io/{REPO}/"
CFG["base"] = BASE
CFG["repo_name"] = REPO
NY = ZoneInfo("America/New_York")
today = dt.datetime.now(NY).date()
if "--date" in sys.argv:
    today = dt.date.fromisoformat(sys.argv[sys.argv.index("--date") + 1])
esc = lambda s: html.escape(str(s), quote=True)


def title(t):
    """Add the site name to a title unless that pushes it past what Google shows."""
    full = f"{t} | {CFG['name']}"
    return full if len(full) <= 65 else t


PUBLISHER = {"@type": "Organization", "name": CFG["name"], "url": BASE,
             "logo": {"@type": "ImageObject", "url": BASE + "logo.png", "width": 512, "height": 512}}

PRIVACY = """<h2>The short version</h2><p>We don't ask for your name, email or phone number, there are no sign-up forms, and we don't sell or share personal information.</p>
<h2>What gets collected</h2><ul><li><b>Hosting.</b> This site is hosted on GitHub Pages. Like any web host, GitHub may log basic technical data such as IP addresses to keep the service secure. See GitHub's privacy statement.</li>
<li><b>Fonts.</b> Pages load fonts from Google Fonts, which receives your IP address and browser details.</li>
<li><b>Tools.</b> Any calculators on this site run entirely in your browser. Nothing you type is sent anywhere.</li></ul>
<h2>Advertising and analytics</h2><p>We may add privacy-respecting analytics or ads (such as Google AdSense) in the future to cover costs. If we do, third parties may use cookies to show ads based on your visits to this and other sites, and this page will be updated to say so. You can opt out of personalized Google ads at <a href="https://adssettings.google.com/" rel="nofollow">Google Ads Settings</a>.</p>
<h2>Links to other sites</h2><p>Articles link to outside sources and, where labeled, to our publisher. Those sites have their own privacy policies.</p>
<h2>Contact</h2><p>Questions about this policy can go to our publisher through the contact page on the About page.</p>
<p><i>Last updated December 21, 2026.</i></p>"""


def load_posts():
    posts = {}
    folder = os.path.join(ROOT, "content", "posts")
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md"):
            continue
        text = open(os.path.join(folder, name), encoding="utf-8").read()
        m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
        if not m:
            raise SystemExit(f"{name}: missing front matter")
        meta = {}
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        slug = name[:-3]
        for k in ("title", "desc", "date", "cat"):
            if k not in meta:
                raise SystemExit(f"{name}: front matter needs {k}")
        if meta["cat"] not in CFG["cats"]:
            raise SystemExit(f"{name}: unknown cat {meta['cat']}")
        meta["slug"] = slug
        meta["date"] = dt.date.fromisoformat(meta["date"])
        meta["short"] = meta.get("short", meta["title"])
        meta["lede"] = meta.get("lede", meta["desc"])
        meta["src"] = m.group(2)
        meta["mins"] = max(2, round(len(m.group(2).split()) / 230))
        posts[slug] = meta
    return posts


def load_calendar():
    import csv
    path = os.path.join(ROOT, "content", "calendar.csv")
    return list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []


ALL = load_posts()
CALENDAR = load_calendar()
PLANNED = {r["slug"] for r in CALENDAR}
LIVE = {s: p for s, p in ALL.items() if p["date"] <= today}
ORDER = sorted(LIVE.values(), key=lambda p: (p["date"], p["slug"]), reverse=True)
T = Theme(CFG, LIVE)


def write(rel, content):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def render_body(p):
    def post_link(m):
        text, slug = m.group(1), m.group(2)
        if slug not in ALL and slug not in PLANNED:
            raise SystemExit(f"{p['slug']}: link to unknown post {slug}")
        return f"[{text}](../posts/{slug}.html)" if slug in LIVE else text
    src = re.sub(r"\[([^\]]+)\]\(post:([a-z0-9-]+)\)", post_link, p["src"])
    src = src.replace("{dealer}", CFG["dealer"]["site"])
    for k, v in CFG["dealer"]["links"].items():
        src = src.replace("{dealer:" + k + "}", v)
    return md.render(src, blocks={"dealer": lambda arg: T.dealer_box(p, arg)})


def article(p):
    path = f"posts/{p['slug']}.html"
    body = render_body(p)
    same = [q for q in ORDER if q["cat"] == p["cat"] and q is not p]
    other = [q for q in ORDER if q["cat"] != p["cat"]]
    related = (same[:3] + other[:3])[:5]
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": p["title"], "description": p["desc"],
           "datePublished": p["date"].isoformat(), "dateModified": p.get("updated", p["date"].isoformat()),
           "author": {"@type": "Organization", "name": CFG["name"], "url": BASE + "about.html"},
           "publisher": PUBLISHER, "inLanguage": "en-US",
           "image": BASE + (f"photos/{p['photo']}.jpg" if p.get("photo") else "share.png"),
           "mainEntityOfPage": BASE + path}]
    ld.append(T.crumbs_ld([(CFG["cats"][p["cat"]]["label"], f"topics/{p['cat']}.html"), (p["short"], path)]))
    write(path, T.page(path, title(p['title']), p["desc"], T.article(p, body, related), root="../", jsonld=ld, og_type="article",
                       image=(BASE + f"photos/{p['photo']}.jpg") if p.get("photo") else None))


def topic_pages():
    for key, cat in CFG["cats"].items():
        items = [p for p in ORDER if p["cat"] == key]
        path = f"topics/{key}.html"
        write(path, T.page(path, title(cat['label']), cat["intro"], T.listing(cat["label"], cat["intro"], items, "../"),
                           root="../", jsonld=T.crumbs_ld([(cat["label"], path)])))
    path = "posts/index.html"
    write(path, T.page(path, f"All articles | {CFG['name']}", f"Every article on {CFG['name']}, newest first.",
                       T.listing("All articles", "Everything we've published, newest first.", ORDER, "../"), root="../",
                       jsonld=T.crumbs_ld([("All articles", "posts/")])))


def home():
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": CFG["name"], "url": BASE, "description": CFG["tagline"],
           "inLanguage": "en-US", "publisher": PUBLISHER},
          {"@context": "https://schema.org", **PUBLISHER, "description": CFG["tagline"]}]
    write("index.html", T.page("index.html", CFG["home_title"], CFG["home_desc"], T.home(ORDER), root="", jsonld=ld))


def static():
    write("about.html", T.page("about.html", f"About {CFG['name']}", CFG["about_desc"], T.about(), root=""))
    write("404.html", T.page("404.html", f"Page not found | {CFG['name']}", "Page not found.", T.not_found(), root=f"/{REPO}/"))
    write("privacy.html", T.page("privacy.html", title("Privacy policy"), f"How {CFG['name']} handles your data: no sign-ups, no tracking forms, and nothing sold.",
                                 T.privacy(PRIVACY), root=""))
    for name in ("share.png", "logo.png"):
        shutil.copyfile(os.path.join(SRC, name), os.path.join(ROOT, name))
    if CFG.get("indexnow_key"):
        write(f"{CFG['indexnow_key']}.txt", CFG["indexnow_key"])
    write(".nojekyll", "")
    write("favicon.svg", T.favicon())
    shutil.copyfile(os.path.join(SRC, "style.css"), os.path.join(ROOT, "style.css"))
    tools = os.path.join(SRC, "tools")
    if os.path.isdir(tools):
        for name in os.listdir(tools):
            if name.endswith(".html"):
                meta, body = open(os.path.join(tools, name), encoding="utf-8").read().split("\n---\n", 1)
                info = json.loads(meta)
                path = f"tools/{name}"
                body = body.replace("{crumbs}", T.crumbs("../", [(info["short"], None)]))
                ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": info["short"], "url": BASE + path,
                       "applicationCategory": "FinanceApplication", "operatingSystem": "Any",
                       "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}, T.crumbs_ld([(info["short"], path)])]
                write(path, T.page(path, info["title"], info["desc"], body, root="../", jsonld=ld))


def sitemap_feed():
    newest = ORDER[0]["date"] if ORDER else today
    urls = [("", newest), ("posts/", newest), ("about.html", None), ("privacy.html", None)]
    urls += [(f"topics/{k}.html", newest) for k in CFG["cats"]]
    urls += [(f"tools/{n}", None) for n in sorted(os.listdir(os.path.join(SRC, "tools")))] if os.path.isdir(os.path.join(SRC, "tools")) else []
    urls += [(f"posts/{p['slug']}.html", p["date"]) for p in ORDER]
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += [f"  <url><loc>{BASE}{u}</loc>" + (f"<lastmod>{d.isoformat()}</lastmod>" if d else "") + "</url>" for u, d in urls]
    write("sitemap.xml", "\n".join(xml + ["</urlset>"]) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /src/\nDisallow: /content/\n\nSitemap: {BASE}sitemap.xml\n")
    from email.utils import format_datetime
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0"><channel>',
           f"<title>{esc(CFG['name'])}</title><link>{BASE}</link><description>{esc(CFG['tagline'])}</description><language>en-us</language>"]
    for p in ORDER[:20]:
        url = f"{BASE}posts/{p['slug']}.html"
        stamp = format_datetime(dt.datetime(p["date"].year, p["date"].month, p["date"].day, 8, tzinfo=NY))
        out.append(f"<item><title>{esc(p['title'])}</title><link>{url}</link><guid>{url}</guid><pubDate>{stamp}</pubDate><description>{esc(p['desc'])}</description></item>")
    write("feed.xml", "\n".join(out + ["</channel></rss>"]) + "\n")


def calendar_report():
    """Warn about calendar slots whose date has come but whose post isn't written."""
    rows = CALENDAR
    if not rows:
        return
    missing = [r for r in rows if r["slug"] not in ALL]
    due = [r for r in missing if dt.date.fromisoformat(r["date"]) <= today + dt.timedelta(days=14)]
    print(f"Calendar: {len(rows)} planned, {len(rows) - len(missing)} written, {len(missing)} still to write.")
    for r in due:
        print(f"  WARNING: not written yet, due {r['date']}: {r['slug']}")


def main():
    for d in ("posts", "topics", "tools", "photos"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    used = {p["photo"] for p in LIVE.values() if p.get("photo")} | set(CFG.get("home_photos", []))
    for name in used:
        os.makedirs(os.path.join(ROOT, "photos"), exist_ok=True)
        shutil.copyfile(os.path.join(ROOT, "content", "photos", name + ".jpg"), os.path.join(ROOT, "photos", name + ".jpg"))
    for p in LIVE.values():
        article(p)
    topic_pages()
    home()
    static()
    sitemap_feed()
    queued = sorted((p for p in ALL.values() if p["slug"] not in LIVE), key=lambda p: p["date"])
    print(f"Built {len(LIVE)} posts for {today}. {len(queued)} written and queued" + (f"; next {queued[0]['slug']} on {queued[0]['date']}." if queued else "."))
    calendar_report()


if __name__ == "__main__":
    main()
