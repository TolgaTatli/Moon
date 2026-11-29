# Ayuda en Phoenix / Help in Phoenix

A static, bilingual hub that links to free public-good tools for Phoenix and Arizona. It only links: no analytics, no cookies, no third-party requests.

- `data/sites.json` is the single source for the cards, the sitemap and `llms.txt`. `data/links.json` is the cross-link map each tool shows as "Más ayuda".
- `python3 -I scripts/build.py` regenerates `index.html`, `en/index.html`, `sitemap.xml`, `llms.txt` and `snippets/`.
- `scripts/check.sh <url>`, `scripts/check-sitemap.sh <sitemap>`, `scripts/check-links.sh <url>`, `scripts/test-check.sh` check head tags, sitemap URLs and links.
- `scripts/render.sh` renders `og-hub.png` and the icons inside Docker.
- `404.html` is the bilingual not-found page GitHub Pages serves (no scripts, links to `/` and `/en/`).
- `GZIP=1 scripts/audit.sh local <slug...>` runs Lighthouse (3 runs, medians), axe at 375 and 1280 in both languages and overflow checks in Docker against the sibling checkouts (`_hub`, `_404` or a tool folder name). Output goes to `audit-out/` (ignored by git).

MIT license.
