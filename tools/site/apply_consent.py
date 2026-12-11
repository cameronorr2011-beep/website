"""Put the cookie-choice gate in every public page before any other script.

The gate has to run before anything that could store or track, so the script
is inserted synchronously after <meta charset>, not deferred at the end of the
body. This step is idempotent and runs last in `npm run build`, after the page
generators have written their output.

It also fails the build if a public page carries an ungated third-party
script. A future analytics or advertising script must use
`type="text/plain" data-consent="analytics"` so it waits for Accept.
"""
import re
import sys

from seo_audit import ROOT, pages

VERSION = "20261211d"
TAG = f'<script src="/js/consent.js?v={VERSION}"></script>'

CONSENT_RE = re.compile(
    r'\s*<script\b[^>]*\bsrc=["\'](?:/)?js/consent\.js(?:\?[^"\']*)?["\'][^>]*>\s*</script>',
    re.I,
)
CHARSET_RE = re.compile(r'<meta\b[^>]*\bcharset\s*=[^>]*>', re.I)
HEAD_RE = re.compile(r'<head\b[^>]*>', re.I)
THIRD_PARTY_RE = re.compile(
    r'<script\b(?![^>]*\btype=["\']text/plain["\'])(?![^>]*\bdata-consent=)'
    r'[^>]*\bsrc=["\']https?://',
    re.I,
)


def apply(text):
    text = CONSENT_RE.sub("", text)
    head = HEAD_RE.search(text)
    if not head:
        raise ValueError("page has no <head>")
    insert_at = head.end()
    charset = CHARSET_RE.search(text, insert_at, insert_at + 1200)
    if charset:
        insert_at = charset.end()
    return text[:insert_at] + "\n" + TAG + text[insert_at:]


def main():
    ungated = []
    count = 0
    for path in pages():
        old = path.read_text(encoding="utf-8-sig")
        new = apply(old)
        if THIRD_PARTY_RE.search(new):
            ungated.append(path.relative_to(ROOT).as_posix())
        if new != old:
            path.write_text(new, encoding="utf-8")
        count += 1
    if ungated:
        print("Third-party scripts must wait for consent "
              '(use type="text/plain" data-consent="..."):')
        for name in ungated:
            print("  " + name)
        sys.exit(1)
    print(f"Consent gate: {count} public pages")


if __name__ == "__main__":
    main()
