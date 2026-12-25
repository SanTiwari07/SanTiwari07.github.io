"""Reads the live state of the repos from GitHub and writes it to .cache/github.json for the build.

Two things come from here: the language, stars and last update shown on each project page, and a starter
page for every public repo that has a description but no file in content/ yet.
"""
import json
import os
import re
import urllib.error
import urllib.request

from . import content

API = "https://api.github.com"
AREA_WORDS = [
    ("security", ["security", "malware", "fraud", "fintech", "finance", "payment", "phishing", "vulnerability"]),
    ("agriculture", ["agri", "agro", "crop", "farm", "plant", "satellite", "climate", "village", "soil"]),
    ("hardware", ["arduino", "esp32", "iot", "sensor", "embedded", "raspberry", "pcb", "microcontroller"]),
    ("video", ["video", "reels", "shorts", "captions", "subtitles"]),
    ("vision-ar", ["yolo", "opencv", "vision", "pose", "augmented", "spectacles", "camera"]),
    ("ai-systems", ["llm", "agent", "gemini", "gemma", "rag", "openai", "neural", "ai"]),
]
AREA_COLORS = {"security": "#1f3a74", "agriculture": "#2f5a34", "hardware": "#7a2430", "video": "#54306a",
               "vision-ar": "#24505f", "ai-systems": "#43307c", "apps": "#1f5a55"}
NICE = {"ai": "AI", "ml": "ML", "llm": "LLM", "iot": "IoT", "esp32": "ESP32", "yolov8": "YOLOv8", "opencv": "OpenCV",
        "fastapi": "FastAPI", "typescript": "TypeScript", "javascript": "JavaScript", "aws": "AWS", "api": "API",
        "rag": "RAG", "nodejs": "Node.js", "nextjs": "Next.js", "postgresql": "PostgreSQL", "kicad": "KiCad",
        "gps": "GPS", "pcb": "PCB", "mcp": "MCP", "cli": "CLI"}


def get(url, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": "github-pages-build"})
    if raw:
        req.add_header("Accept", "application/vnd.github.raw")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read().decode("utf8", "ignore")
    return data if raw else json.loads(data)


def own_repos(user):
    repos, page = [], 1
    while True:
        batch = get(f"{API}/users/{user}/repos?per_page=100&type=owner&page={page}")
        repos += batch
        if len(batch) < 100:
            return [r for r in repos if not r["private"]]
        page += 1


def slugify(name):
    s = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "-", name)
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def first_sentence(text, limit=110):
    """A complete sentence, or a shorter complete clause, but never one cut off mid-way."""
    s = re.split(r"(?<=[.!?])\s", text.strip())[0].rstrip(".")
    while len(s) > limit and re.search(r"[,;:]\s", s):
        s = re.split(r"[,;:]\s(?!.*[,;:]\s)", s)[0]
    return s


def plain(md):
    md = re.sub(r"<!--.*?-->|!\[[^\]]*\]\([^)]*\)|<[^>]+>", "", md, flags=re.S)
    md = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md)
    return re.sub(r"\s+", " ", re.sub(r"[*_`]{1,3}", "", md)).strip()


def readme_bullets(text):
    """Up to five short bullets from the README's first features section."""
    section = re.search(r"^#+[^\n]*(?:feature|highlight|what it does)[^\n]*\n(.*?)(?=^#|\Z)", text, re.I | re.M | re.S)
    if not section:
        return []
    lines = re.findall(r"^\s*(?:[-*+]|\d+\.)\s+(.+)$", section.group(1), re.M)
    return [b for b in map(plain, lines) if 12 < len(b) < 180][:5]


def starter(repo, user):
    """A simple page made from the repo's own description, topics and README."""
    desc, topics, lang = repo["description"].strip(), repo.get("topics") or [], repo.get("language")
    hay = " ".join([repo["name"], desc, *topics]).lower()
    area = next((a for a, words in AREA_WORDS if any(re.search(rf"\b{w}", hay) for w in words)), "apps")
    try:
        readme = get(f"{API}/repos/{user}/{repo['name']}/readme", raw=True)
    except urllib.error.HTTPError:
        readme = ""
    links, home = {"github": repo["html_url"]}, repo.get("homepage") or ""
    if home.startswith("http") and "/projects/" not in home:
        kind = "video" if "youtu" in home else "simulation" if "wokwi.com" in home else "demo"
        links[kind] = home
    stack = [lang] if lang else []
    stack += [n for n in (NICE.get(t, t.replace("-", " ").capitalize()) for t in topics) if n not in stack]
    return {"slug": slugify(repo["name"]), "area": area, "name": re.sub(r"[-_]+", " ", repo["name"]),
            "tagline": first_sentence(desc), "started": repo["created_at"][:10], "color": AREA_COLORS[area],
            "summary": desc, "body": [], "highlights": readme_bullets(readme), "stack": stack[:7], "links": links}


def sync():
    profile = content.read(content.CONTENT / "profile.json")
    small = content.read(content.CONTENT / "small-builds.json")
    pages = [content.read(f) for f in (content.CONTENT / "projects").glob("*/*.json")]
    user = profile["github_user"]
    repos = {r["html_url"].lower(): r for r in own_repos(user)}

    # Team projects can live in a teammate's account.
    for url in {p["links"]["github"] for p in pages}:
        if url.lower() not in repos:
            try:
                repos[url.lower()] = get(f"{API}/repos/" + url.split("github.com/")[1].strip("/"))
            except urllib.error.HTTPError as err:
                print(f"Warning: {url} answered {err.code}; its page links to a repo that may be gone")

    known = {p["links"]["github"].lower() for p in pages} | {s["github"].lower() for s in small}
    known |= {(r.get("parent") or {}).get("html_url", "").lower() for r in repos.values()}
    team_forks = {u.rsplit("/", 1)[1] for u in known if u}
    ignore = {n.lower() for n in profile["ignore_repos"]}
    new, skipped = [], []
    for url, r in repos.items():
        name = r["name"].lower()
        if url in known or name in ignore or (r["fork"] and name in team_forks):
            continue
        if r["fork"] or r["archived"] or not r.get("description"):
            skipped.append(r["name"])
        else:
            new.append(starter(r, user))

    facts = {u: {"language": r["language"], "stars": r["stargazers_count"], "pushed": r["pushed_at"][:10]} for u, r in repos.items()}
    content.GITHUB_DATA.parent.mkdir(exist_ok=True)
    content.GITHUB_DATA.write_text(json.dumps({"repos": facts, "new": new}, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(f"Read {len(repos)} repos. Starter pages: {', '.join(p['name'] for p in new) or 'none'}.")
    if skipped:
        print(f"Not on the site (a fork, archived, or no description): {', '.join(skipped)}")
