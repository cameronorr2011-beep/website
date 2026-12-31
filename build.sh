#!/bin/sh
# Copies only the public site files into dist/, which is what gets deployed.
# internal/ (build sheet, unit economics) is deliberately excluded.
set -e
cd "$(dirname "$0")"
rm -rf dist
mkdir -p dist/assets dist/articles dist/agent dist/.well-known/mcp
cp index.html homepage.html algae.html culturekits.html company.html terms.html privacy.html disclaimer.html 404.html styles.css site.js favicon.svg robots.txt llms.txt sitemap.xml dist/
[ -f ads.txt ] && cp ads.txt dist/ || true
cp -R arcade dist/arcade
cp articles/*.html dist/articles/
cp agent/*.markdown dist/agent/
cp .well-known/mcp/server-card.json dist/.well-known/mcp/
cp -R assets/. dist/assets/
echo "dist built: $(find dist -type f | wc -l) files"
