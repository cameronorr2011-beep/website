"""Point old-site homepage links and JSON-LD at /homepage while the arcade is live.

While `.arcade-live` exists, "/" serves the FizzArcade home, not the Orr
Biologicals homepage. Old pages (everything in seo_audit.pages() except
index.html) still carry href="/" links, BreadcrumbList Home items and
Organization/WebSite JSON-LD ids and urls that name the root. This step
rewrites those exact homepage references to /homepage, so visitors and
crawlers leaving /algae, /store or a guide reach the old homepage instead of
the arcade. With the flag gone it reverses the rewrite, so old pages get their
root links and JSON-LD back. It is idempotent in both states.

Only homepage references change. Canonicals and og:url values of old pages stay
on their own URLs, and index.html itself is never touched (homepage.html is
built separately by build_homepage_mirror.py).
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from seo_audit import ROOT, pages

FLAG = ROOT / ".arcade-live"
INDEX = ROOT / "index.html"

# While the arcade is live: root references that mean "the homepage".
LIVE_RULES = [
    ('href="/"', 'href="/homepage"'),
    ('href="/#', 'href="/homepage#'),
    ('href="/?', 'href="/homepage?'),
    ('href="https://orrbiologicals.com/"', 'href="https://orrbiologicals.com/homepage"'),
    ('href="https://orrbiologicals.com/#', 'href="https://orrbiologicals.com/homepage#'),
    ('href="https://orrbiologicals.com/?', 'href="https://orrbiologicals.com/homepage?'),
    ('https://orrbiologicals.com/#', 'https://orrbiologicals.com/homepage#'),
    ('"https://orrbiologicals.com/"', '"https://orrbiologicals.com/homepage"'),
]

# With the flag gone: put the homepage references back on the root.
OFF_RULES = [
    ('href="https://orrbiologicals.com/homepage#', 'href="https://orrbiologicals.com/#'),
    ('href="https://orrbiologicals.com/homepage?', 'href="https://orrbiologicals.com/?"'),
    ('href="https://orrbiologicals.com/homepage"', 'href="https://orrbiologicals.com/"'),
    ('https://orrbiologicals.com/homepage#', 'https://orrbiologicals.com/#'),
    ('"https://orrbiologicals.com/homepage"', '"https://orrbiologicals.com/"'),
    ('href="/homepage#', 'href="/#"'),
    ('href="/homepage?', 'href="/?"'),
    ('href="/homepage"', 'href="/"'),
]

STALE_LIVE = ('href="/"', 'href="/#', 'href="/?', '"https://orrbiologicals.com/"', 'https://orrbiologicals.com/#')
STALE_OFF = ('href="/homepage', '"https://orrbiologicals.com/homepage', 'https://orrbiologicals.com/homepage#')


def rewrite(text: str, live: bool) -> str:
    for old, new in (LIVE_RULES if live else OFF_RULES):
        text = text.replace(old, new)
    return text


def targets():
    return [path for path in pages() if path != INDEX]


def main() -> None:
    live = FLAG.is_file()
    changed = 0
    for path in targets():
        old = path.read_text(encoding="utf-8-sig")
        new = rewrite(old, live)
        if new != old:
            path.write_text(new, encoding="utf-8")
            changed += 1
    mode = "live -> /homepage" if live else "flag off -> /"
    print(f"arcade links: {mode}; updated {changed} old page(s)")
    stale = STALE_LIVE if live else STALE_OFF
    for path in targets():
        text = path.read_text(encoding="utf-8-sig")
        for needle in stale:
            if needle in text:
                raise SystemExit(f"{path.relative_to(ROOT)} still contains {needle!r}")


if __name__ == "__main__":
    main()
