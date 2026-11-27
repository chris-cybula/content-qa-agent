# Wildfell demo site: known issues

Wildfell is a fictional outdoor-trips brand used to develop and test the Content QA Agent. The problems below were planted on purpose. They are the answer key: a perfect run of the agent finds all of them and nothing else.

Only the files in `public/wildfell/` are served. This file and `brand-guide.md` are not part of the site.

- Site: http://localhost:8080/wildfell/ (start it with `docker compose up -d` from the repo root)
- Sitemap: http://localhost:8080/wildfell/sitemap.xml
- Meta description rule: 50 to 160 characters

## Planted issues

| # | Page | Rule | Severity | Element | Evidence | Found by |
|---|------|------|----------|---------|----------|----------|
| 1 | index.html | multiple-h1 | medium | second `h1` "Go further this winter" | The header logo "WILDFELL" is an `h1`, and so is the hero title | Code |
| 2 | index.html | alt-mismatch | high | `img` hero-ridge-dusk.png | Alt says "Kayakers on a calm lake", image shows a snowy mountain ridge at dusk | AI (vision) |
| 3 | index.html | broken-link | high | `a` to /wildfell/trips/patagonia-2025.html | Page does not exist (404); the "View trip" link on the Patagonia 2025 card | Code |
| 4 | index.html | unclear-heading | low | `h2` "More" | Heading says nothing about the journal teasers below it | AI |
| 5 | index.html | empty-link-text | medium | `a` to the Instagram profile in the footer | Icon-only link with no text and no aria-label | Code |
| 6 | trips.html | missing-meta-description | medium | `head` | No meta description | Code |
| 7 | skills.html | heading-order | medium | `h4` "Ice axe arrest" | `h2` "Winter skills" is followed directly by `h4`, skipping `h3` | Code |
| 8 | kit-list.html | missing-alt | high | `img` kit-flat-lay.png | No `alt` attribute | Code |
| 9 | kit-list.html | meta-too-long | low | meta description | 208 characters (maximum 160) | Code |
| 10 | journal.html | alt-is-filename | medium | `img` striding-edge-winter.png | Alt is "DSC_0193.JPG" | Code |
| 11 | journal.html | off-brand-tone | medium | intro paragraph | "Only real adventurers need apply. Couch potatoes, stay home." gatekeeps and mocks people; breaks the brand guide | AI |
| 12 | about.html | weak-meta-description | low | meta description | Right length but vague: "About us and what we do and other information about Wildfell." | AI |

The code check reports the severity of empty-link-text as high; the table above lists medium as planned. The crawl is the source of truth for severity.

## Clean pages

`trips/helvellyn.html` and `trips/cairngorms.html` have no planted issues. Everything else on every page is clean too: one `h1` per page (except the home page), headings in order, descriptive link text, alt text that describes each image, meta descriptions of 50 to 160 characters that describe the page, on-brand copy and no broken links. Any other finding is a false positive.

Only three `img` elements exist, all PNG: the home hero, the kit flat-lay and the Striding Edge journal image. Every other picture is CSS or inline SVG marked `aria-hidden`.
