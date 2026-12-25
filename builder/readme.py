"""Rewrites the project list in README.md between its two markers, from the same content as the site."""
from .content import ROOT

START, END = "<!-- projects:start -->", "<!-- projects:end -->"
LINKS = [("demo", "Live"), ("website", "Website"), ("simulation", "Simulation"), ("download", "Download"),
         ("video", "Video"), ("paper", "Paper")]


def table(area, base):
    rows = [f"### {area['name']}", "", "| Project | What it does | Links |", "| :-- | :-- | :-- |"]
    for p in area["projects"]:
        notes = [p["status"]] if p.get("status") else []
        if p["award"]:
            notes.append(f"{p['award']['result']}, {p['award']['event']}")
        note = f"<br><sub>{' · '.join(notes)}</sub>" if notes else ""
        links = [f"[Code]({p['links']['github']})"] + [f"[{t}]({p['links'][k]})" for k, t in LINKS if k in p["links"]]
        rows.append(f"| **[{p.get('short', p['name'])}]({base}/projects/{p['slug']}/)** | {p['tagline']}{note} | {' · '.join(links)} |")
    return "\n".join(rows)


def featured(site):
    base, cells = site["profile"]["site"], []
    for slug in site["profile"]["featured"]:
        p = site["by_slug"][slug]
        cells.append(f'<td width="33%"><a href="{base}/projects/{slug}/"><img src="assets/thumbs/{slug}.webp" '
                     f'alt="{p["name"]}: {p["tagline"]}"></a></td>')
    lines = ["<table>"]
    for i in range(0, len(cells), 3):
        lines += ["<tr>", *cells[i:i + 3], "</tr>"]
    return "\n".join([*lines, "</table>"])


def small(site):
    rows = ["### Small builds", "", "| Build | What it does | Links |", "| :-- | :-- | :-- |"]
    for s in site["small"]:
        links = f"[Code]({s['github']})" + (f" · [Live]({s['demo']})" if s.get("demo") else "")
        rows.append(f"| **{s['name']}** | {s['tagline']} | {links} |")
    return "\n".join(rows)


def update(site):
    path = ROOT / "README.md"
    text = path.read_text(encoding="utf8")
    if START not in text or END not in text:
        raise SystemExit(f"README.md needs the markers {START} and {END}")
    body = "\n\n".join([featured(site), *(table(a, site["profile"]["site"]) for a in site["areas"]), small(site)])
    before, after = text.split(START)[0], text.split(END)[1]
    path.write_text(f"{before}{START}\n{body}\n{END}{after}", encoding="utf8", newline="\n")
    print(f"README.md lists {len(site['projects'])} projects and {len(site['small'])} small builds")
