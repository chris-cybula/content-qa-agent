# Oakmere Library demo site: known issues

Oakmere Library is a fictional public library with a well-kept website. It is the best of the demo sites on purpose: one small problem is left, so a run shows what a nearly clean site looks like. It sits at the top of the quality range in the seeded demo history (`api/scripts/demo_history.py`).

Only the files in `public/oakmere/` are served. This file and `brand-guide.md` are not part of the site.

- Site: http://localhost:8080/oakmere/ (start it with `docker compose up -d` from the repo root)
- Sitemap: http://localhost:8080/oakmere/sitemap.xml
- Brand guide: `demo-site/oakmere/brand-guide.md` (add `"/oakmere/"` to `BRAND_GUIDES` in `api/.env` to use it)

## Planted issues

| # | Page | Rule | Severity | Element | Evidence | Found by |
|---|------|------|----------|---------|----------|----------|
| 1 | events.html | vague-link-text | low | `a to children.html` | Link text is "Read more" | Code |

## Clean pages

`index.html`, `borrow.html`, `children.html` and `visit.html` have no planted issues. Every image's alt text describes it exactly. Any finding on them is a false positive.
