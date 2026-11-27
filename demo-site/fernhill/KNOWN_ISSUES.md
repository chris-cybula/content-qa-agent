# Fernhill Bakery test site: known issues

Fernhill Bakery is a fictional village bakery. Unlike the three demo sites, it isn't built into the dashboard: it's there to try the Add website page with a local address. The seeded demo history (`api/scripts/demo_history.py`) does include it, so it can be deleted and added back on camera. The problems below were planted on purpose.

Only the files in `public/fernhill/` are served. This file is not part of the site.

- Site: http://localhost:8080/fernhill/ (start it with `docker compose up -d` from the repo root)
- Sitemap: http://localhost:8080/fernhill/sitemap.xml
- Brand guide: `demo-site/fernhill/brand-guide.md`, used when `BRAND_GUIDES` in `api/.env` maps `/fernhill/` to it (see `.env.example`)

## Planted code issues

| # | Page | Rule | Severity | Element | Evidence |
|---|------|------|----------|---------|----------|
| 1 | index.html | missing-alt | high | `img` sourdough.svg | No `alt` attribute |
| 2 | index.html | vague-link-text | low | `a` on the sourdough card | Link text is "Click here" |
| 3 | breads.html | heading-order | medium | `h4` "Seeded rye" | `h2` "Sourdough" is followed directly by `h4` |
| 4 | breads.html | broken-link | high | `a` to wholesale.html | The page doesn't exist (HTTP 404) |
| 5 | cakes.html | missing-meta-description | medium | meta description | The page has none |
| 6 | cakes.html | alt-is-filename | medium | `img` cake.svg | Alt is "cake.svg" |
| 7 | cakes.html | multiple-h1 | medium | `h1` "Special orders" | Second `h1` on the page |

## Planted AI issues

| # | Page | Rule | Severity | Element | Evidence |
|---|------|------|----------|---------|----------|
| 8 | cakes.html | off-brand-tone | medium | paragraph beginning "HURRY!!!" | Shouting capitals, three exclamation marks and pressure ("you'll be SORRY"), against the brand guide |
| 9 | cakes.html | alt-mismatch | high | `img` brownies.png | Alt says "A tray of chocolate brownies dusted with icing sugar"; the image is a plain blue circle on a cream background |

visit.html is clean.
