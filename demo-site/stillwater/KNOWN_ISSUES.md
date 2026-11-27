# Stillwater Dental demo site: known issues

Stillwater Dental is a fictional dental practice used to develop and test the Content QA Agent. The problems below were planted on purpose. They are the answer key: a perfect run of the agent finds all of them and nothing else.

Only the files in `public/stillwater/` are served. This file and `brand-guide.md` are not part of the site.

- Site: http://localhost:8080/stillwater/ (start it with `docker compose up -d` from the repo root)
- Sitemap: http://localhost:8080/stillwater/sitemap.xml
- Meta description rule: 50 to 160 characters

## Planted issues

| # | Page | Rule | Severity | Element | Evidence | Found by |
|---|------|------|----------|---------|----------|----------|
| 1 | index.html | missing-h1 | medium | page | Hero title "Calm, unhurried dental care" is a styled `p`; the page has no `h1` | Code |
| 2 | index.html | vague-link-text | low | `a` on the first treatment card | Link text is "Learn more" | Code |
| 3 | index.html | empty-link-text | high | `a` to tel:01632960123 in the header | Icon-only link with no text and no `aria-label` | Code |
| 4 | index.html | off-brand-tone | medium | nervous-patients paragraph | Capitals, "!!!", fake urgency and scolding; breaks the brand guide | AI |
| 5 | index.html | alt-is-filename | medium | `img` team-photo.png | Alt is "IMG_2041.jpg" | Code |
| 6 | treatments.html | heading-order | medium | `h4` "Teeth whitening" | `h2` "Cosmetic dentistry" is followed directly by `h4`, skipping `h3` | Code |
| 7 | treatments.html | meta-too-long | low | meta description | Longer than 160 characters | Code |
| 8 | team.html | alt-mismatch | high | `img` treatment-room.png | Alt says "Dr Okafor smiling at reception", image shows an empty treatment room | AI (vision) |
| 9 | nervous-patients.html | unclear-heading | low | `h2` "Other bits" | Heading says nothing about the practical details listed below it | AI |
| 10 | prices.html | weak-meta-description | low | meta description | Right length but vague: "Prices and information about our services and other things." | AI |
| 11 | contact.html | meta-too-short | low | meta description | "Contact." is 8 characters | Code |

## Clean notes

- Every other page element passes every check: one `h1` per page (the home page is the only exception, issue 1), headings in order, descriptive link text, alt text that describes each image, meta descriptions of 50 to 160 characters, on-brand copy and no broken links.
- The header phone link is icon-only on the home page (issue 3). On the inner pages it shows the phone number as link text, so it is fine there.
- Any other finding is a false positive.
