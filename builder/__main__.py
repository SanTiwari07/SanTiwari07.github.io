"""Builds the site. Run from the repo root; needs only Python 3.9 or newer.

  python -m builder          build the site into _site/
  python -m builder sync     read the latest repo data from GitHub first, then build
  python -m builder serve    build, then open it at http://localhost:8000
  python -m builder readme   refresh the project list in README.md
"""
import functools
import http.server
import shutil
import sys

from . import content, github, pages, readme

OUT = content.ROOT / "_site"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf8", newline="\n")


def build():
    site = content.load()
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(content.ROOT / "assets", OUT / "assets")
    write(OUT / "index.html", pages.home(site))
    for p in site["projects"]:
        write(OUT / "projects" / p["slug"] / "index.html", pages.project(site, p))
    for old, new in site["profile"]["moved"].items():
        write(OUT / "projects" / old / "index.html", pages.moved(site, new))
    write(OUT / "404.html", pages.not_found(site))
    write(OUT / "sitemap.xml", pages.sitemap(site))
    write(OUT / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {site['profile']['site']}/sitemap.xml\n")
    print(f"Built {len(site['projects'])} project pages into _site/")


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    print("Open http://localhost:8000 (Ctrl+C to stop)")
    http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "build"
    if command not in ("build", "sync", "serve", "readme"):
        raise SystemExit(__doc__)
    if command == "readme":
        return readme.update(content.load())
    if command == "sync":
        github.sync()
    build()
    if command == "serve":
        serve()


if __name__ == "__main__":
    main()
