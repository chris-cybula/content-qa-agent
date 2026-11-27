# Kestrel Cycles demo site: known issues

Kestrel Cycles is a fictional bike shop and workshop. Its site is in fair shape: a few code problems and one page whose tone and image need work. It sits in the middle of the quality range in the seeded demo history (`api/scripts/demo_history.py`).

Only the files in `public/kestrel/` are served. This file and `brand-guide.md` are not part of the site.

- Site: http://localhost:8080/kestrel/ (start it with `docker compose up -d` from the repo root)
- Sitemap: http://localhost:8080/kestrel/sitemap.xml
- Brand guide: `demo-site/kestrel/brand-guide.md` (add `"/kestrel/"` to `BRAND_GUIDES` in `api/.env` to use it)

## Planted issues

| # | Page | Rule | Severity | Element | Evidence | Found by |
|---|------|------|----------|---------|----------|----------|
| 1 | index.html | vague-link-text | low | `a to servicing.html` | Link text is "Learn more" | Code |
| 2 | bikes.html | heading-order | medium | `h4 "Gravel bikes"` | `h2` is followed directly by `h4` | Code |
| 3 | bikes.html | broken-link | high | `a to used-bikes.html` | The page doesn't exist (404) | Code |
| 4 | contact.html | meta-too-short | low | meta description | "Contact Kestrel Cycles." is 23 characters | Code |
| 5 | servicing.html | off-brand-tone | high | intro paragraph | "riding a death trap", "Book in NOW", "don't come crying to us": fear, capitals and scolding | AI |
| 6 | servicing.html | alt-mismatch | high | `img workshop.png` | Alt says "A mechanic adjusting brakes on a mountain bike", image shows an empty workshop | AI (vision) |
| 7 | servicing.html | unclear-heading | low | `h2 "Bits and bobs"` | Names no topic | AI |

## Clean pages

`rides.html` has no planted issues. The road bike and group ride images have accurate alt text.
