"""Loads everything in content/ and checks it, so a typo stops the build instead of reaching the site."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
THUMBS = ROOT / "assets" / "thumbs"
GITHUB_DATA = ROOT / ".cache" / "github.json"

REQUIRED = {"name", "tagline", "started", "color", "summary", "body", "highlights", "stack", "links"}
OPTIONAL = {"short", "status", "image", "team", "team_note", "thanks"}
LINK_KINDS = {"github", "demo", "website", "simulation", "download", "video", "paper", "devpost"}


def read(path):
    try:
        return json.loads(path.read_text(encoding="utf8"))
    except json.JSONDecodeError as err:
        raise SystemExit(f"{path.relative_to(ROOT)} is not valid JSON: {err}")


def problems(p, where):
    """Everything wrong with one project file."""
    out = [f"{where}: missing {k!r}" for k in sorted(REQUIRED - p.keys())]
    out += [f"{where}: unknown field {k!r}" for k in sorted(p.keys() - REQUIRED - OPTIONAL)]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(p.get("started", ""))):
        out.append(f"{where}: 'started' must be a date like 2026-12-25")
    if not re.fullmatch(r"#[0-9a-f]{6}", str(p.get("color", ""))):
        out.append(f"{where}: 'color' must look like #1f3a74")
    links = p.get("links", {})
    out += [f"{where}: unknown link {k!r}" for k in sorted(links.keys() - LINK_KINDS)]
    if "github" not in links:
        out.append(f"{where}: needs a github link")
    if "image" in p and p["image"].keys() != {"src", "alt", "width", "height"}:
        out.append(f"{where}: 'image' needs src, alt, width and height")
    return out


def load():
    """Returns the whole site as one dictionary."""
    profile, areas = read(CONTENT / "profile.json"), read(CONTENT / "areas.json")
    awards, small = read(CONTENT / "awards.json"), read(CONTENT / "small-builds.json")
    github = read(GITHUB_DATA) if GITHUB_DATA.exists() else {"repos": {}, "new": []}
    keys = [a["key"] for a in areas]
    errors, projects = [], []

    for path in sorted((CONTENT / "projects").glob("*/*.json")):
        p, where = read(path), str(path.relative_to(ROOT).as_posix())
        errors += problems(p, where)
        if path.parent.name not in keys:
            errors.append(f"{where}: folder {path.parent.name!r} is not in areas.json")
        projects.append({**p, "slug": path.stem, "area": path.parent.name})
    projects += github["new"]

    slugs = [p["slug"] for p in projects]
    errors += [f"two projects are called {s!r}" for s in sorted({s for s in slugs if slugs.count(s) > 1})]
    named = [("profile.json featured", s) for s in profile["featured"]]
    named += [("awards.json", a["project"]) for a in awards if a.get("project")]
    named += [("profile.json paper", profile["paper"]["project"])]
    errors += [f"{where}: there is no project called {s!r}" for where, s in named if s not in slugs]
    for s in small:
        if not (THUMBS / "small" / f"{s['slug']}.webp").exists():
            errors.append(f"small-builds.json: no thumbnail assets/thumbs/small/{s['slug']}.webp")
    if errors:
        raise SystemExit("The content has problems:\n  " + "\n  ".join(errors))

    by_award = {a["project"]: a for a in awards if a.get("project")}
    for p in projects:
        p["year"] = p["started"][:4]
        p["award"] = by_award.get(p["slug"])
        p["thumb"] = (THUMBS / f"{p['slug']}.webp").exists()
        p["repo"] = github["repos"].get(p["links"]["github"].lower(), {})
    featured = profile["featured"]
    projects.sort(key=lambda p: p["started"], reverse=True)
    projects.sort(key=lambda p: featured.index(p["slug"]) if p["slug"] in featured else len(featured))
    for a in areas:
        a["projects"] = [p for p in projects if p["area"] == a["key"]]
    return {"profile": profile, "areas": [a for a in areas if a["projects"]], "awards": awards, "small": small,
            "projects": [p for a in areas for p in a["projects"]], "by_slug": {p["slug"]: p for p in projects}}
