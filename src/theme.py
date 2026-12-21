"""Page templates for Car Loan Compass."""
import html, json

esc = lambda s: html.escape(str(s), quote=True)

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">')

ICONS = {
    "percent": '<circle cx="150" cy="90" r="22" fill="none" stroke="FG" stroke-width="12"/><circle cx="250" cy="160" r="22" fill="none" stroke="FG" stroke-width="12"/><path d="M265 70L135 180" stroke="FG" stroke-width="14" stroke-linecap="round"/>',
    "gauge": '<path d="M110 170a90 90 0 0 1 180 0" fill="none" stroke="FG" stroke-width="18" stroke-linecap="round" opacity=".35"/><path d="M110 170a90 90 0 0 1 120-85" fill="none" stroke="FG" stroke-width="18" stroke-linecap="round"/><path d="M200 170l52-58" stroke="FG" stroke-width="10" stroke-linecap="round"/><circle cx="200" cy="170" r="12" fill="FG"/>',
    "refresh": '<path d="M270 110a72 72 0 0 0-132-28" fill="none" stroke="FG" stroke-width="16" stroke-linecap="round"/><path d="M130 130a72 72 0 0 0 132 28" fill="none" stroke="FG" stroke-width="16" stroke-linecap="round"/><path d="M118 52l18 34 36-14" fill="none" stroke="FG" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/><path d="M282 188l-18-34-36 14" fill="none" stroke="FG" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>',
    "doc": '<rect x="148" y="40" width="104" height="140" rx="10" fill="FG"/><rect x="166" y="66" width="68" height="8" rx="4" fill="BG"/><rect x="166" y="88" width="52" height="8" rx="4" fill="BG" opacity=".6"/><rect x="166" y="110" width="60" height="8" rx="4" fill="BG" opacity=".6"/><path d="M168 150c10-12 18 8 28-4s16 6 30-6" stroke="BG" stroke-width="5" fill="none" stroke-linecap="round"/>',
    "coins": '<ellipse cx="170" cy="160" rx="50" ry="16" fill="FG"/><rect x="120" y="120" width="100" height="40" fill="FG"/><ellipse cx="170" cy="120" rx="50" ry="16" fill="FG" opacity=".7"/><ellipse cx="240" cy="110" rx="46" ry="15" fill="FG"/><rect x="194" y="70" width="92" height="40" fill="FG"/><ellipse cx="240" cy="70" rx="46" ry="15" fill="FG" opacity=".7"/>',
    "shield": '<path d="M200 40l70 26v48c0 42-30 68-70 80-40-12-70-38-70-80V66z" fill="FG"/><path d="M172 118l20 20 38-40" stroke="BG" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
    "key": '<circle cx="150" cy="110" r="40" fill="none" stroke="FG" stroke-width="16"/><path d="M188 110h104M262 110v30M238 110v22" stroke="FG" stroke-width="16" stroke-linecap="round"/>',
    "calc": '<rect x="150" y="34" width="100" height="152" rx="12" fill="FG"/><rect x="164" y="50" width="72" height="30" rx="5" fill="BG"/>' + "".join(f'<rect x="{164 + c * 26}" y="{94 + r * 28}" width="18" height="18" rx="4" fill="BG" opacity=".55"/>' for r in range(3) for c in range(3)),
}


class Theme:
    def __init__(self, cfg, live):
        self.c, self.live = cfg, live

    # ---------- pieces ----------
    def art(self, p):
        cat = self.c["cats"][p["cat"]]
        if p.get("photo"):
            return f'<img src="{{root}}photos/{p["photo"]}.jpg" alt="{esc(p.get("photo_alt", ""))}" loading="lazy" width="680" height="510">'
        sym = ICONS[cat["icon"]].replace("FG", "#ffffff").replace("BG", cat["color"])
        return (f'<svg viewBox="0 0 400 220" role="img" aria-hidden="true" preserveAspectRatio="xMidYMid slice"><rect width="400" height="220" fill="{cat["color"]}"/>'
                f'<path d="M0 190 C80 170 140 200 220 175 S340 150 400 160 V220 H0z" fill="#fff" opacity=".08"/>{sym}</svg>')

    def favicon(self):
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect width="40" height="40" rx="20" fill="#13315c"/><path d="M20 7l5 13-5 13-5-13z" fill="#2fbf8f"/><circle cx="20" cy="20" r="3" fill="#fff"/></svg>'

    def logo(self, root):
        return (f'<a class="logo" href="{root}index.html"><svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="20" fill="#13315c"/>'
                f'<path d="M20 7l5 13-5 13-5-13z" fill="#2fbf8f"/><circle cx="20" cy="20" r="3" fill="#fff"/></svg><span>Car Loan <em>Compass</em></span></a>')

    def crumbs(self, root, items):
        parts = [f'<a href="{root}index.html">Home</a>'] + [f'<a href="{root}{h}">{esc(l)}</a>' if h else f'<span aria-current="page">{esc(l)}</span>' for l, h in items]
        return '<nav class="crumbs" aria-label="Breadcrumb">' + ' <span aria-hidden="true">›</span> '.join(parts) + "</nav>"

    def crumbs_ld(self, items):
        b = self.c["base"]
        out = [{"@type": "ListItem", "position": 1, "name": "Home", "item": b}]
        out += [{"@type": "ListItem", "position": i, "name": l, "item": b + h} for i, (l, h) in enumerate(items, 2)]
        return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": out}

    def dealer_box(self, p, heading):
        d = self.c["dealer"]
        heading = heading or "Shopping for a car in North Jersey?"
        return (f'<aside class="local"><p class="k">From the publisher</p><h3>{esc(heading)}</h3>'
                f'<p>{d["blurb"]}</p><p><a href="{d["links"]["finance"]}">Apply for financing</a> · <a href="{d["links"]["inv"]}">See cars in stock</a></p></aside>')

    def nice(self, d):
        return d.strftime("%B %-d, %Y")

    def row(self, p, root):
        cat = self.c["cats"][p["cat"]]
        return (f'<article class="row"><a class="thumb" href="{root}posts/{p["slug"]}.html" tabindex="-1" aria-hidden="true">{self.art(p).replace("{root}", root)}</a>'
                f'<div><p class="cat" style="--c:{cat["color"]}">{esc(cat["label"])}</p><h3><a href="{root}posts/{p["slug"]}.html">{esc(p["title"])}</a></h3>'
                f'<p>{esc(p["desc"])}</p><p class="meta">{self.nice(p["date"])} · {p["mins"]} min read</p></div></article>')

    # ---------- pages ----------
    def page(self, path, title, desc, body, *, root, jsonld=None, og_type="website", image=None):
        b = self.c["base"]
        url = b + (path[:-10] if path.endswith("index.html") else path)
        ld = "".join('<script type="application/ld+json">' + json.dumps(o).replace("</", "<\\/") + "</script>" for o in (jsonld or []) if o)
        nav = "".join(f'<a href="{root}{h}">{esc(t)}</a>' for t, h in self.c["nav"])
        image = image or b + "share.png"
        img = f'<meta property="og:image" content="{image}"><meta property="og:locale" content="en_US">'
        img += "".join(f'<meta name="{n}" content="{esc(v)}">' for n, v in (("google-site-verification", self.c.get("verify", {}).get("google")), ("msvalidate.01", self.c.get("verify", {}).get("bing"))) if v)
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="{esc(self.c['name'])}">{img}
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{esc(self.c['name'])}" href="{root}feed.xml">
{FONTS}
<link rel="stylesheet" href="{root}style.css">
{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap bar">{self.logo(root)}<nav aria-label="Main">{nav}</nav></div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
<div class="fcols"><div>{self.logo(root)}<p>{esc(self.c['tagline'])}</p></div>
<div><h2>Topics</h2>{''.join(f'<a href="{root}topics/{k}.html">{esc(v["label"])}</a>' for k, v in self.c["cats"].items())}</div>
<div><h2>Site</h2><a href="{root}tools/car-loan-calculator.html">Car loan calculator</a><a href="{root}posts/">All articles</a><a href="{root}about.html">About and disclosure</a><a href="{root}privacy.html">Privacy</a><a href="{root}feed.xml">RSS feed</a></div></div>
<p class="fine">General information, not financial advice. Rates, laws and lender rules change, so confirm terms with your lender before you sign. {esc(self.c['name'])} is published by {esc(self.c['dealer']['name'])}; see <a href="{root}about.html">About</a>.</p>
</div></footer>
</body>
</html>
"""

    def article(self, p, body, related):
        root = "../"
        cat = self.c["cats"][p["cat"]]
        rel = "".join(f'<li><a href="{root}posts/{q["slug"]}.html">{esc(q["short"])}</a></li>' for q in related)
        pic = self.art(p).replace("{root}", root)
        cap = f'<figcaption>{esc(p["photo_alt"])}</figcaption>' if p.get("photo") and p.get("photo_alt") else ""
        return f"""<div class="wrap narrow">
{self.crumbs(root, [(cat['label'], f"topics/{p['cat']}.html"), (p['short'], None)])}
<header class="ahead"><p class="cat" style="--c:{cat['color']}">{esc(cat['label'])}</p><h1>{esc(p['title'])}</h1><p class="lede">{esc(p['lede'])}</p>
<p class="meta">By the {esc(self.c['name'])} editors · {self.nice(p['date'])} · {p['mins']} min read</p></header>
<figure class="hero-pic">{pic}{cap}</figure>
<article class="prose">{body}</article>
<section class="more"><h2>Keep reading</h2><ul>{rel}</ul><p><a class="btn" href="{root}tools/car-loan-calculator.html">Try the car loan calculator</a></p></section>
</div>"""

    def listing(self, label, intro, items, root):
        rows = "".join(self.row(p, root) for p in items) or "<p>New articles are on the way.</p>"
        return f'<div class="wrap narrow">{self.crumbs(root, [(label, None)])}<header class="ahead"><h1>{esc(label)}</h1><p class="lede">{esc(intro)}</p></header><div class="list">{rows}</div></div>'

    def home(self, order):
        root = ""
        lead, rest = (order[0], order[1:]) if order else (None, [])
        lead_html = ""
        if lead:
            cat = self.c["cats"][lead["cat"]]
            lead_html = (f'<a class="lead" href="posts/{lead["slug"]}.html"><div class="pic">{self.art(lead).replace("{root}", root)}</div>'
                         f'<div><p class="cat" style="--c:{cat["color"]}">Newest · {esc(cat["label"])}</p><h2>{esc(lead["title"])}</h2><p>{esc(lead["lede"])}</p><span class="go">Read the guide →</span></div></a>')
        rows = "".join(self.row(p, root) for p in rest[:8])
        topics = "".join(f'<a class="topic" href="topics/{k}.html" style="--c:{v["color"]}"><b>{esc(v["label"])}</b><span>{esc(v["intro"])}</span></a>' for k, v in self.c["cats"].items())
        return f"""<section class="intro"><div class="wrap">
<div><h1>{self.c['hero']}</h1><p class="lede">{esc(self.c['hero_sub'])}</p>
<p><a class="btn" href="tools/car-loan-calculator.html">Run the numbers</a> <a class="btn ghost" href="posts/">Read the guides</a></p></div>
<div class="sample" aria-hidden="true"><p class="k">Same car, same $18,000 loan</p>
<div class="bar"><span style="width:52%"></span><b>6% APR</b><i>$348/mo · $2,879 interest</i></div>
<div class="bar"><span style="width:70%"></span><b>12% APR</b><i>$400/mo · $6,024 interest</i></div>
<div class="bar"><span style="width:92%"></span><b>18% APR</b><i>$457/mo · $9,425 interest</i></div>
<p class="k">60-month term. The rate you're offered matters more than the sticker.</p></div>
</div></section>
<div class="wrap">{lead_html}
<div class="cols"><section><h2 class="sec">Latest</h2><div class="list">{rows}</div><p><a href="posts/">All articles →</a></p></section>
<aside><h2 class="sec">Topics</h2><div class="topics">{topics}</div></aside></div></div>"""

    def about(self):
        d = self.c["dealer"]
        return f"""<div class="wrap narrow">{self.crumbs('', [('About', None)])}<header class="ahead"><h1>About {esc(self.c['name'])}</h1><p class="lede">{esc(self.c['tagline'])}</p></header>
<article class="prose">{self.c['about_html']}
<h2>Who publishes this site</h2>
<p>{esc(self.c['name'])} is published by <a href="{d['site']}">{esc(d['name'])}</a>, an independent used car dealer at {esc(d['address'])}. The dealership arranges financing every day, which is where most of these questions come from. We say so because you should know who is behind what you read. When an article mentions the dealership, it is labeled.</p>
<p>We are not a lender, we don't sell your information, and nothing here is a loan offer. The calculator runs in your browser and sends nothing anywhere.</p>
</article></div>"""


    def privacy(self, body):
        return f"""<div class="wrap narrow">{self.crumbs('', [('Privacy', None)])}<header class="ahead"><h1>Privacy policy</h1><p class="lede">What this site collects, and what it doesn't.</p></header>
<article class="prose">{body}</article></div>"""

    def not_found(self):
        r = f"/{self.c['repo_name']}/"
        return f'<div class="wrap narrow"><header class="ahead"><h1>We couldn\'t find that page.</h1><p class="lede">Try the <a href="{r}posts/">article list</a> or the <a href="{r}">home page</a>.</p></header></div>'
