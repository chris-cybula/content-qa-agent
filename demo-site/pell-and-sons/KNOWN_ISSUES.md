# Pell & Sons Plumbing demo site: known issues

Pell & Sons is a fictional family plumbing firm with an old, neglected website. It is the worst of the demo sites on purpose: the header's phone icon has no label on every page, and almost every page has a code or tone problem. It sits at the bottom of the quality range in the seeded demo history (`api/scripts/demo_history.py`).

Only the files in `public/pell-and-sons/` are served. This file and `brand-guide.md` are not part of the site.

- Site: http://localhost:8080/pell-and-sons/ (start it with `docker compose up -d` from the repo root)
- Sitemap: http://localhost:8080/pell-and-sons/sitemap.xml
- Brand guide: `demo-site/pell-and-sons/brand-guide.md` (add `"/pell-and-sons/"` to `BRAND_GUIDES` in `api/.env` to use it)

## Planted issues

| # | Page | Rule | Severity | Element | Evidence | Found by |
|---|------|------|----------|---------|----------|----------|
| 1 | index.html | missing-alt | high | `img van.png` | No alt attribute | Code |
| 2 | index.html | multiple-h1 | medium | `h1 "Plumbing and heating you can trust"` | The header logo "PELL & SONS" is an `h1`, and so is the hero title | Code |
| 3 | index.html | empty-link-text | high | `a to tel:01632960488` | Header phone icon with no text and no `aria-label` | Code |
| 4 | index.html | vague-link-text | low | `a to services.html` | Link text is "Click here" | Code |
| 5 | index.html | broken-link | high | `a to offers.html` | The page doesn't exist (404) | Code |
| 6 | services.html | alt-is-filename | medium | `img bathroom.png` | Alt is "bathroom.png" | Code |
| 7 | services.html | heading-order | medium | `h4 "Leak repairs"` | `h2` is followed directly by `h4` | Code |
| 8 | services.html | missing-meta-description | medium | `head` | No meta description | Code |
| 9 | services.html | empty-link-text | high | `a to tel:01632960488` | Header phone icon | Code |
| 10 | services.html | vague-link-text | low | `a to boilers.html` | Link text is "more info" | Code |
| 11 | boilers.html | alt-is-filename | medium | `img boiler.png` | Alt is "IMG_4471.JPG" | Code |
| 12 | boilers.html | meta-too-long | low | meta description | 228 characters (maximum 160) | Code |
| 13 | boilers.html | empty-link-text | high | `a to tel:01632960488` | Header phone icon | Code |
| 14 | boilers.html | broken-link | high | `a to boiler-finance.html` | The page doesn't exist (404) | Code |
| 15 | emergency.html | missing-h1 | medium | page | The title "24 hour emergency plumber" is a styled `p` | Code |
| 16 | emergency.html | meta-too-short | low | meta description | "Emergencies." is 12 characters | Code |
| 17 | emergency.html | empty-link-text | high | `a to tel:01632960488` | Header phone icon | Code |
| 18 | emergency.html | empty-link-text | high | `a to tel:01632960499` | Emergency line phone icon | Code |
| 19 | about.html | heading-order | medium | `h3 "Since 1987"` | `h1` is followed directly by `h3` | Code |
| 20 | about.html | empty-link-text | high | `a to tel:01632960488` | Header phone icon | Code |
| 21 | reviews.html | missing-meta-description | medium | `head` | No meta description | Code |
| 22 | reviews.html | empty-link-text | high | `a to tel:01632960488` | Header phone icon | Code |
| 23 | reviews.html | vague-link-text | low | `a to reviews-2019.html` | Link text is "here" | Code |
| 24 | reviews.html | broken-link | high | `a to reviews-2019.html` | The page doesn't exist (404) | Code |
| 25 | contact.html | multiple-h1 | medium | `h1 "Get a quote"` | Second `h1` on the page | Code |
| 26 | contact.html | meta-too-short | low | meta description | "Contact us." is 11 characters | Code |
| 27 | contact.html | empty-link-text | high | `a to tel:01632960488` | Header phone icon | Code |
| 28 | index.html | off-brand-tone | high | hero paragraph | Capitals, "!!!", fake urgency and an attack on competitors | AI |
| 29 | boilers.html | off-brand-tone | high | boiler warning | "Your old boiler is a DEATH TRAP": fear and capitals to push a sale | AI |
| 30 | emergency.html | off-brand-tone | medium | emergency banner | All capitals with six exclamation marks | AI |
| 31 | services.html | unclear-heading | low | `h2 "Misc"` | Names no topic | AI |
| 32 | reviews.html | unclear-heading | low | `h2 "Stuff people said"` | Doesn't say these are customer reviews | AI |
| 33 | about.html | alt-mismatch | high | `img team.png` | Alt says "Our new showroom on the high street", image shows three engineers | AI (vision) |
| 34 | about.html | weak-meta-description | low | meta description | Right length but vague: "About Pell and Sons and what we do and other information about the company." | AI |

The Facebook icon in the footer has an `aria-label`, so it is not a finding.
