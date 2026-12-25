"""The HTML of every page. Styles live in assets/style.css, the filter in assets/site.js."""
import hashlib
import json
from datetime import date
from html import escape as e

from .content import ROOT

BUTTONS = [("demo", "Open the live demo"), ("website", "Project website"), ("simulation", "Run the simulation"),
           ("download", "Download"), ("video", "Watch the video"), ("paper", "Read the paper"),
           ("devpost", "Devpost page"), ("github", "Code on GitHub")]
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&amp;'
         'family=Work+Sans:wght@400;500;600&amp;display=swap">')


def version(name):
    """Changes with the file, so a browser never pairs a new page with an old cached file."""
    return hashlib.sha1((ROOT / "assets" / name).read_bytes()).hexdigest()[:8]


def clip(text, n=155):
    return text if len(text) <= n else text[: n - 1].rsplit(" ", 1)[0].rstrip(",.;:") + "…"


def month(iso, day=False):
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}" if day else f"{d:%B %Y}"


def ld_json(graph):
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{data}</script>'


# ---------- shared parts ----------

def page(site, title, desc, path, body, *, image="/assets/og.png", ld=None, kind="website", index=True, script=False):
    me = site["profile"]
    url, home = me["site"] + path, me["site"]
    links = "".join(f'<li><a href="{e(u)}" rel="me noopener">{e(n)}</a></li>' for n, u in me["links"])
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="author" content="{e(me['name'])}">
{'' if index else '<meta name="robots" content="noindex">'}
<link rel="canonical" href="{url}">
<meta name="google-site-verification" content="{e(me['google_verification'])}">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="{e(me['name'])} · {e(me['handle'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{home}{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#17141b">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="/assets/style.css?v={version('style.css')}">
{ld_json(ld) if ld else ''}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap">
    <a class="top-name" href="/">{e(me['name'])}</a>
    <nav aria-label="Main">
      <a href="/#projects">Projects</a>
      <a href="/#achievements">Awards</a>
      <a href="/#about">About</a>
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <p class="foot-name">{e(me['name'])}</p>
    <ul class="links">{links}<li><a href="mailto:{e(me['email'])}">Email</a></li></ul>
    <p class="quiet">© {date.today().year} {e(me['name'])} ({e(me['handle'])})</p>
  </div>
</footer>
{f'<script src="/assets/site.js?v={version("site.js")}" defer></script>' if script else ''}
</body>
</html>
"""


def cover(p, *, sizes, eager=False):
    """The project's thumbnail, or a plain paper cover with its name when there is no thumbnail yet."""
    if not p["thumb"]:
        return (f'<span class="cover cover-plain" style="--paper:{p["color"]}" aria-hidden="true">'
                f'<b>{e(p["name"])}</b><i>{e(clip(p["tagline"], 60))}</i></span>')
    src = f"/assets/thumbs/{p['slug']}.webp"
    large = f"assets/thumbs/large/{p['slug']}.webp"
    srcset = f' srcset="{src} 960w, /{large} 1600w" sizes="{sizes}"' if (ROOT / large).exists() else ""
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img class="cover" src="{src}"{srcset} alt="" width="960" height="600" {load} decoding="async">'


def card(p, heading="h4"):
    kinds = p["links"]
    has = [label for key, label in (("demo", "Live demo"), ("website", "Website"), ("simulation", "Simulation"),
                                    ("download", "Download"), ("video", "Video")) if key in kinds]
    note = " · ".join([p["year"], *([p["status"]] if p.get("status") else []), *has[:3]])
    award = f'<span class="won">{e(p["award"]["result"])}, {e(p["award"]["event"])}</span>' if p["award"] else ""
    words = " ".join([p["name"], p["tagline"], *p["stack"], *(m["name"] for m in p.get("team", []))]).lower()
    return f"""<li class="card" data-words="{e(words)}">
  <a href="/projects/{p['slug']}/">
    {cover(p, sizes="(min-width: 1000px) 640px, (min-width: 620px) 50vw, 100vw")}
    <{heading}>{e(p.get('short', p['name']))}</{heading}>
    <span class="card-line">{e(p['tagline'])}</span>
    {award}
    <span class="quiet">{e(note)}</span>
  </a>
</li>"""


def person_ld(me):
    return {"@type": "Person", "@id": me["site"] + "/#person", "name": me["name"],
            "alternateName": [me["handle"], me["github_user"], "sanskarmakesstuff"], "url": me["site"] + "/",
            "image": me["site"] + "/assets/og.png", "jobTitle": "Partner & Associate", "description": me["role"],
            "worksFor": {"@type": "Organization", "name": "MindstriX Technologies LLP"},
            "affiliation": {"@type": "CollegeOrUniversity", "name": "Pune Institute of Computer Technology (PICT)"},
            "address": {"@type": "PostalAddress", "addressLocality": "Pune", "addressRegion": "Maharashtra", "addressCountry": "IN"},
            "knowsAbout": ["Computer Vision", "Embedded Systems", "Machine Learning", "LLM integration", "Android security"],
            "sameAs": [u for _, u in me["links"]] + [me["paper"]["url"]], "email": "mailto:" + me["email"]}


# ---------- home ----------

def home(site):
    me, areas, projects, small = site["profile"], site["areas"], site["projects"], site["small"]
    featured = [site["by_slug"][s] for s in me["featured"]]
    placements = [a for a in site["awards"] if a["result"] != "Honorable mention"]
    firsts = [a for a in placements if a["result"] == "1st place"]
    linked = dict(me["links"])

    picks = "".join(
        f'<li><a href="/projects/{p["slug"]}/" aria-label="{e(p["name"])}: {e(p["tagline"])}">'
        + cover(p, eager=i == 0, sizes="(min-width: 1000px) 820px, 100vw" if i == 0 else "(min-width: 1000px) 400px, (min-width: 620px) 50vw, 100vw")
        + "</a></li>" for i, p in enumerate(featured))
    chips = "".join(f'<button type="button" data-area="{a["key"]}" aria-pressed="false">{e(a["name"])} <span>{len(a["projects"])}</span></button>'
                    for a in areas)
    groups = "".join(f"""<section class="area" id="area-{a['key']}" data-area="{a['key']}" aria-labelledby="h-{a['key']}">
  <div class="area-head">
    <h3 id="h-{a['key']}">{e(a['name'])}</h3>
    <p>{e(a['blurb'])}</p>
  </div>
  <ul class="cards">{''.join(card(p) for p in a['projects'])}</ul>
</section>""" for a in areas)
    minis = "".join(f"""<li><a href="{e(s.get('demo', s['github']))}" rel="noopener">
  <img class="cover" src="/assets/thumbs/small/{s['slug']}.webp" alt="" width="640" height="400" loading="lazy" decoding="async">
  <strong>{e(s['name'])}</strong><span class="quiet">{e(s['language'])} · {'Try it' if s.get('demo') else 'Code'}</span></a></li>""" for s in small)

    def award_row(a):
        entry = f'<a href="/projects/{a["project"]}/">{e(a["entry"])}</a>' if a.get("project") else e(a["entry"])
        return (f'<li><span class="place">{e(a["result"])}</span><div><h3>{e(a["event"])}</h3>'
                f'<p>{entry}. {e(a["detail"])}</p></div></li>')

    paper = me["paper"]
    facts = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in me["facts"])
    body = f"""<section class="hero">
  <div class="wrap">
    <div class="hero-text">
      <h1>{e(me['name'])}</h1>
      <p class="hero-line">{e(me['headline'])}</p>
      <p class="hero-role">{e(me['role'])}</p>
      <div class="buttons">
        <a class="button solid" href="#projects">See the projects</a>
        <a class="button" href="{e(linked['GitHub'])}" rel="me noopener">GitHub</a>
        <a class="button" href="{e(linked['LinkedIn'])}" rel="me noopener">LinkedIn</a>
      </div>
    </div>
    <div class="hero-art">
      <img src="/assets/img/portrait.webp" alt="Illustrated portrait of {e(me['name'])}" width="1000" height="984" fetchpriority="high" decoding="async">
    </div>
  </div>
</section>

<section class="section wrap" aria-labelledby="h-start">
  <div class="section-head"><h2 id="h-start">Start with these</h2></div>
  <ul class="picks">{picks}</ul>
</section>

<section class="section wrap" id="projects" aria-labelledby="h-all">
  <div class="section-head">
    <h2 id="h-all">All {len(projects)} projects</h2>
    <p>Every project has its own page with what it does, how far it got, and links to the code and demo.</p>
  </div>
  <div class="filter" id="filter" hidden>
    <label class="search"><span class="sr">Search projects</span><input type="search" id="search" placeholder="Search by name or technology" autocomplete="off"></label>
    <div class="areas" role="group" aria-label="Filter by area"><button type="button" data-area="" aria-pressed="true">All</button>{chips}</div>
    <p class="sr" id="found" role="status"></p>
  </div>
  {groups}
  <p class="nothing" id="nothing" hidden>No project matches that. Try a shorter word, or choose All.</p>
</section>

<section class="section wrap" aria-labelledby="h-small">
  <div class="section-head">
    <h2 id="h-small">Small builds</h2>
    <p>Early programs, coursework and experiments. This is where I started.</p>
  </div>
  <ul class="minis">{minis}</ul>
</section>

<section class="band" id="achievements" aria-labelledby="h-awards">
  <div class="wrap">
    <div class="section-head">
      <h2 id="h-awards">Awards and research</h2>
      <p>{len(placements)} hackathon placements, {len(firsts)} of them first place, plus an honorable mention.</p>
    </div>
    <ol class="awards">{''.join(award_row(a) for a in site['awards'])}
      <li><span class="place">Paper</span><div><h3><a href="{e(paper['url'])}" rel="noopener">{e(paper['title'])}</a></h3>
      <p>{e(paper['detail'])}. It describes <a href="/projects/{paper['project']}/">the pothole rig</a>.</p></div></li>
    </ol>
  </div>
</section>

<section class="section wrap about" id="about" aria-labelledby="h-about">
  <div>
    <h2 id="h-about">About me</h2>
    {''.join(f'<p>{e(t)}</p>' for t in me['about'])}
    <p>The fastest way to reach me is <a href="{e(linked['LinkedIn'])}" rel="me noopener">LinkedIn</a>, or email
    <a href="mailto:{e(me['email'])}">{e(me['email'])}</a>.</p>
  </div>
  <dl class="facts">{facts}</dl>
</section>"""

    url = me["site"] + "/"
    ld = [person_ld(me),
          {"@type": "WebSite", "@id": url + "#website", "url": url, "name": f"{me['name']} · {me['handle']}", "author": {"@id": url + "#person"}},
          {"@type": "ProfilePage", "@id": url, "url": url, "name": f"{me['name']} ({me['handle']})", "mainEntity": {"@id": url + "#person"}},
          {"@type": "ItemList", "name": f"Projects by {me['name']}", "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "url": f"{url}projects/{p['slug']}/", "name": p["name"]} for i, p in enumerate(projects)]}]
    desc = (f"{me['name']} ({me['handle']}) is an ENTC student at PICT Pune and Partner & Associate at MindstriX. "
            f"{len(projects)} projects in AI, computer vision and embedded systems.")
    return page(site, f"{me['name']} ({me['handle']}) · AI, Computer Vision & Embedded Systems Projects", desc, "/", body,
                ld=ld, kind="profile", script=True)


# ---------- one project ----------

def project(site, p):
    me = site["profile"]
    area = next(a for a in site["areas"] if a["key"] == p["area"])
    path, url = f"/projects/{p['slug']}/", me["site"]

    shown = [(k, label) for k, label in BUTTONS if k in p["links"]]
    buttons = "".join(f'<a class="button{" solid" if i == 0 else ""}" href="{e(p["links"][k])}" rel="noopener">{label}</a>'
                      for i, (k, label) in enumerate(shown))
    if p.get("image"):
        im = p["image"]
        tall = " tall" if im["height"] > im["width"] * 0.9 else ""
        shot = (f'<img class="shot{tall}" src="{e(im["src"])}" alt="{e(im["alt"])}" width="{im["width"]}" height="{im["height"]}" '
                f'fetchpriority="high" decoding="async">')
    elif p["thumb"]:
        shot = f'<img class="shot" src="/assets/thumbs/{p["slug"]}.webp" alt="" width="960" height="600" fetchpriority="high" decoding="async">'
    else:
        shot = ""

    def member(m):
        return f'<a href="{e(m.get("github") or m["url"])}" rel="noopener">{e(m["name"])}</a>' if m.get("github") or m.get("url") else e(m["name"])

    team = [member(m) for m in p.get("team", [])]
    if p.get("team_note"):
        team.append(e(p["team_note"]))
    together = " and ".join([", ".join(team[:-1]), team[-1]] if len(team) > 1 else team)
    repo = p["repo"]
    rows = [("Area", e(area["name"])), ("Status", e(p.get("status", ""))),
            ("Recognition", f'{e(p["award"]["result"])}, {e(p["award"]["event"])}' if p["award"] else ""),
            ("Started", month(p["started"])), ("Last updated", month(repo["pushed"], day=True) if repo.get("pushed") else ""),
            ("Main language on GitHub", e(repo.get("language") or "")), ("GitHub stars", str(repo["stars"]) if repo.get("stars", 0) > 1 else ""),
            ("Built with", f'<ul class="stack">{"".join(f"<li>{e(s)}</li>" for s in p["stack"])}</ul>'),
            ("Made with", together)]
    facts = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows if v)
    points = f'<h2>Highlights</h2><ul class="points">{"".join(f"<li>{e(t)}</li>" for t in p["highlights"])}</ul>' if p["highlights"] else ""
    thanks = f'<h2>Thank you</h2><p>{e(p["thanks"])}</p>' if p.get("thanks") else ""
    others = [q for q in area["projects"] if q is not p]
    more = (others + [site["by_slug"][s] for s in me["featured"] if site["by_slug"][s] not in others and s != p["slug"]])[:3]

    body = f"""<article>
  <header class="lead" style="--paper:{p['color']}">
    <div class="wrap">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="/#projects">Projects</a> <span aria-hidden="true">/</span> <a href="/#area-{area['key']}">{e(area['name'])}</a></nav>
      <h1{' class="long"' if len(p['name']) > 22 else ''}>{e(p['name'])}</h1>
      <p class="lead-line">{e(p['tagline'])}</p>
      <div class="buttons">{buttons}</div>
    </div>
  </header>
  <div class="wrap">
    {f'<figure class="stage" style="--paper:{p["color"]}">{shot}</figure>' if shot else ''}
    <div class="detail">
      <div class="prose">
        <p class="summary">{e(p['summary'])}</p>
        {''.join(f'<p>{e(t)}</p>' for t in p['body'])}
        {points}
        {thanks}
      </div>
      <dl class="facts">{facts}</dl>
    </div>
  </div>
</article>
<section class="section wrap" aria-labelledby="h-more">
  <div class="section-head"><h2 id="h-more">More projects</h2></div>
  <ul class="cards">{''.join(card(q, 'h3') for q in more)}</ul>
</section>"""

    code = {"@type": "SoftwareSourceCode", "@id": url + path + "#project", "name": p["name"], "description": p["summary"], "url": url + path,
            "codeRepository": p["links"]["github"], "keywords": ", ".join(p["stack"]), "dateCreated": p["started"],
            "author": {"@id": url + "/#person"}}
    if repo.get("language"):
        code["programmingLanguage"] = repo["language"]
    if p.get("team"):
        code["contributor"] = [{"@type": "Person", "name": m["name"], "sameAs": [u for u in (m.get("url"), m.get("github")) if u]} for m in p["team"]]
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": me["name"], "item": url + "/"},
        {"@type": "ListItem", "position": 2, "name": "Projects", "item": url + "/#projects"},
        {"@type": "ListItem", "position": 3, "name": p["name"], "item": url + path}]}
    person = {"@type": "Person", "@id": url + "/#person", "name": me["name"], "alternateName": me["handle"], "url": url + "/"}
    return page(site, f"{p['name']}: {p['tagline']} | {me['name']} ({me['handle']})", clip(p["summary"]), path, body,
                image=f"/assets/thumbs/{p['slug']}.webp" if p["thumb"] else "/assets/og.png", ld=[code, crumbs, person], kind="article")


# ---------- the rest ----------

def not_found(site):
    body = """<section class="lead" style="--paper:#8a1f2d"><div class="wrap">
<h1>Page not found</h1><p class="lead-line">That address does not lead anywhere on this site.</p>
<div class="buttons"><a class="button solid" href="/#projects">See all projects</a></div></div></section>"""
    return page(site, f"Page not found | {site['profile']['name']}", "Page not found.", "/404.html", body, index=False)


def moved(site, new):
    to = f"{site['profile']['site']}/projects/{new}/"
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{to}">'
            f'<meta http-equiv="refresh" content="0; url={to}"><a href="{to}">This page has moved</a></html>\n')


def sitemap(site):
    base, dates = site["profile"]["site"], [p["repo"].get("pushed", "") for p in site["projects"]]
    urls = [(base + "/", max(dates, default=""))] + [(f"{base}/projects/{p['slug']}/", d) for p, d in zip(site["projects"], dates)]
    items = "\n".join(f"  <url><loc>{u}</loc>{f'<lastmod>{d}</lastmod>' if d else ''}</url>" for u, d in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{items}\n</urlset>\n'
