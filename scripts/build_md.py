#!/usr/bin/env python3
"""Generate the Markdown deliverable from content.py (the single source of truth).

Data-fidelity rules are preserved: race/ethnicity values are APPROXIMATE group
totals (every value prefixed "~"); gun-ownership values are EXACT (no "~"); the
age trends carry direction only (no invented per-age percentages).
"""

from pathlib import Path

import content as C

OUT = Path(__file__).resolve().parent.parent / "document" / "CSaWS_ExperiencesOfViolence.md"


def build():
    m = C.META
    out = []
    w = out.append

    w(f"# {m['title']}")
    w("")
    w(f"**{m['subtitle']}**")
    w("")
    w(f"_{m['publisher']} - {m['date']}_")
    w("")

    # Intro
    w("## How violence is experienced")
    w("")
    w(C.HEADLINE)
    w("")
    for title, body in C.INTRO_MODES:
        w(f"- **{title}.** {body}")
    w("")
    w(f"_{C.SURVEY_LEDE}_")
    w("")

    # Community
    w(f"## {C.COMMUNITY['heading']}")
    w("")
    w("| Experience | Percent |")
    w("| --- | ---: |")
    for it in C.COMMUNITY["items"]:
        w(f"| {it['text']} | {it['percent']} |")
    w("")

    # Social network
    w(f"## {C.SOCIAL_NETWORK['heading']}")
    w("")
    w("| Experience | Share of respondents |")
    w("| --- | ---: |")
    for it in C.SOCIAL_NETWORK["items"]:
        w(f"| {it['text']} | {it['ratio']} |")
    w("")

    # Summary
    w("## Overall, how widespread?")
    w("")
    w(C.SUMMARY["lead"])
    w("")
    d = C.SUMMARY["donut"]
    w(f"- **{d['percent']}** {d['text']}")
    w("")

    # Statewide
    w(f"## {C.STATEWIDE['heading']}")
    w("")
    for li in C.STATEWIDE["items"]:
        w(f"- {li}")
    w("")

    # What we learned
    w("## What we learned")
    w("")
    for t in C.WHAT_WE_LEARNED:
        w(f"- {t}")
    w("")

    # Gender
    w(f"## {C.GENDER['heading']}")
    w("")
    w(f"**{C.GENDER['finding']}**")
    w("")
    w(C.GENDER["context"])
    w("")

    # Race / ethnicity
    w(f"## {C.RACE_ETHNICITY['heading']}")
    w("")
    w(f"**{C.RACE_ETHNICITY['finding']}**")
    w("")
    for exp in C.RACE_ETHNICITY["experiences"]:
        w(f"- {exp}")
    w("")
    w("| Group | Approximate combined percent |")
    w("| --- | ---: |")
    for g, v in C.RACE_ETHNICITY["rows"]:
        w(f"| {g} | ~{v}% |")
    w("")
    w(f"_Note: {C.RACE_ETHNICITY['axis_note']} For the exact data, see the "
      f"peer-reviewed source study: DOI [{m['doi']}]({m['doi_url']})._")
    w("")

    # Age
    w(f"## {C.AGE['heading']}")
    w("")
    w(f"_{C.AGE['note']}_")
    w("")
    w("| Experience | Trend with age |")
    w("| --- | --- |")
    for tr in C.AGE["trends"]:
        w(f"| {tr['label']} | {tr['direction']} |")
    w("")

    # Gun ownership
    w(f"## {C.GUN_OWNERSHIP['heading']}")
    w("")
    w(f"{C.GUN_OWNERSHIP['metric']}.")
    w("")
    w("| Group | Percent |")
    w("| --- | ---: |")
    for g, v in C.GUN_OWNERSHIP["rows"]:
        w(f"| {g} | {v}% |")
    w("")
    w(C.GUN_OWNERSHIP["finding"])
    w("")

    # Methodology
    w("## About the survey")
    w("")
    w(C.METHODOLOGY)
    w("")

    # Citation
    w("## Recommended citation")
    w("")
    w(C.META["citation"])
    w("")
    w(f"DOI: [{m['doi']}]({m['doi_url']})")
    w("")

    # Disclaimer
    w("## Disclaimer")
    w("")
    w(C.DISCLAIMER)
    w("")

    # Editorial note
    w(f"## {C.EDITOR_NOTE['heading']}")
    w("")
    w(C.EDITOR_NOTE["body"])
    w("")
    w(f"**{C.EDITOR_NOTE['crisis']}**")
    w("")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
