"""Build homepage.html: the old Orr Biologicals homepage at /homepage.

The original homepage stays untouched in index.html. While the FizzArcade flag
file `.arcade-live` exists, .htaccess serves the arcade at "/" and this mirror
at "/homepage". When the flag is removed, "/" serves index.html again and
/homepage answers 301 -> "/" (this file stays on disk, unused).

The mirror keeps every section, asset, script and the cookie gate identical to
index.html. Only these things change:
  * canonical and og:url point at /homepage
  * JSON-LD Organization / WebSite / FAQPage @id and url values point at /homepage
  * the two brand links href="/" point at /homepage (and any /#... or /?... link)
Root-absolute CSS, JS and image paths are unchanged because those files do not move.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "index.html"
OUT = ROOT / "homepage.html"
SITE = "https://orrbiologicals.com"
HOME = f"{SITE}/homepage"


def build(text: str) -> str:
    if f'<link rel="canonical" href="{SITE}/">' not in text:
        raise SystemExit("index.html has no canonical https://orrbiologicals.com/ link")
    if f'<meta property="og:url" content="{SITE}/">' not in text:
        raise SystemExit("index.html has no og:url https://orrbiologicals.com/")

    out = text
    out = out.replace(f'<link rel="canonical" href="{SITE}/">', f'<link rel="canonical" href="{HOME}">', 1)
    out = out.replace(f'<meta property="og:url" content="{SITE}/">', f'<meta property="og:url" content="{HOME}">', 1)

    # Structured data ids and urls for the homepage move with the page.
    for anchor in ("organization", "website", "faq"):
        old = f'"@id": "{SITE}/#{anchor}"'
        if old in out:
            out = out.replace(old, f'"@id": "{HOME}#{anchor}"')
    if out.count(f'"url": "{SITE}/"') != 2:
        raise SystemExit("expected exactly two JSON-LD url values for the homepage")
    out = out.replace(f'"url": "{SITE}/"', f'"url": "{HOME}"')

    # Links that meant "the homepage" now point at /homepage.
    links = out.count('href="/"')
    if links < 2:
        raise SystemExit(f"expected at least two brand links href=\"/\", found {links}")
    out = out.replace('href="/"', 'href="/homepage"')
    out = out.replace('href="/#', 'href="/homepage#')
    out = out.replace('href="/?', 'href="/homepage?')

    # No link may still send a visitor to "/" (now the arcade) by accident.
    for bad in ('href="/"', 'href="/#', 'href="/?'):
        if bad in out:
            raise SystemExit(f"homepage mirror still contains {bad}")
    for required in (
        f'<link rel="canonical" href="{HOME}">',
        f'<meta property="og:url" content="{HOME}">',
        f'"@id": "{HOME}#website"',
        f'"@id": "{HOME}#organization"',
        f'"@id": "{HOME}#faq"',
        f'"url": "{HOME}"',
        'href="/homepage"',
    ):
        if required not in out:
            raise SystemExit(f"homepage mirror is missing {required}")
    return out


def main() -> None:
    source = SRC.read_text(encoding="utf-8-sig")
    mirror = build(source)
    previous = OUT.read_text(encoding="utf-8") if OUT.exists() else None
    if previous != mirror:
        OUT.write_text(mirror, encoding="utf-8")
        print("homepage mirror: wrote homepage.html")
    else:
        print("homepage mirror: homepage.html is up to date")


if __name__ == "__main__":
    sys.exit(main())
