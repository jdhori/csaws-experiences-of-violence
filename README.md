# Experiences of Violence in Daily Life — Accessible Edition

A faithful, accessible re-creation of the two-page infographic *Experiences of
Violence in Daily Life: Results from the 2020 California Safety and Wellbeing
Survey (CSaWS)*, published by the **California Firearm Violence Research Center,
UC Davis Health** (August 2022).

The edition conforms to **WCAG 2.1 Level AA**; the PDF additionally targets
**PDF/UA-1** (ISO 14289-1). Every figure printed in the original is transcribed
exactly. Where the original charts carry no numeric data labels (the
race/ethnicity bars and the age trend lines), values are given as clearly marked
approximations or as trend direction only — **no numbers were invented**.

## Read it

- **HTML** — `document/CSaWS_ExperiencesOfViolence.html`
- **PDF (PDF/UA-1)** — `document/CSaWS_ExperiencesOfViolence_accessible.pdf`
- **Markdown** — `document/CSaWS_ExperiencesOfViolence.md`

A landing page (`index.html`) links to all three when served via GitHub Pages.

## How it's built

A single source of truth (`scripts/content.py`) generates all three
deliverables, so they cannot drift:

| File | Role |
|---|---|
| `scripts/content.py` | All text and chart data (`META` plus every section) |
| `scripts/charts.py` | Dependency-free SVG donut + pictogram helpers |
| `scripts/build_md.py` | → Markdown (with data tables) |
| `scripts/build_html.py` | → self-contained HTML (strict CSP, accessible charts) |
| `scripts/build_pdf.py` | → PDF/UA-1 (WeasyPrint) |
| `scripts/verify_pdf.py` | pikepdf structural checks |

Build everything: `make export`. Verify the PDF: `make verify`.

## Accessibility

Each chart is decorative SVG (`aria-hidden`) paired with a real data `<table>`
(caption plus `<th scope>`), so the figures are fully available to screen
readers and the tables are the accessible representation. The HTML is
self-contained with a strict Content-Security-Policy and makes zero external
requests. Verified with `pa11y` (axe + HTML CodeSniffer, WCAG2AA) — "No issues
found" — and the PDF passes pikepdf structural checks (tagged, `/Lang`,
`DisplayDocTitle`, XMP `pdfuaid`).

## Source data

The peer-reviewed source study behind every chart is openly available:
Wintemute GJ, Aubel AJ, Pallin R, Schleimer JP, Kravitz-Wirtz N. *Experiences of
violence in daily life among adults in California: a population-representative
survey.* Inj. Epidemiol. 2022;9(1):1. DOI
[10.1186/s40621-021-00367-1](https://doi.org/10.1186/s40621-021-00367-1).

## Copyright

Originally published by the California Firearm Violence Research Center, UC Davis
Health. This accessible edition reproduces the source faithfully for
assistive-technology users; copyright in the underlying content remains with the
original authors and publisher. This edition is not affiliated with or endorsed
by UC Davis.
