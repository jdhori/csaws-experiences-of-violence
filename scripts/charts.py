"""Deterministic, dependency-free SVG chart generation.

The SVGs produced here are DECORATIVE: every chart is paired with a real data
table that carries the same numbers, and the SVG is marked aria-hidden so
assistive technology reads the table, not the graphic. Because the graphics are
purely visual we can draw them with plain arc math -- no charting library, no
fonts to embed, no network access.

This EV brief has NO pie charts. It uses:

  * ``stat_donut_svg`` -- a single-value ring whose filled fraction equals the
    percent. The original infographic draws the community 40% / 7% items and the
    summary 11% item as partial-arc gauges, so the same routine serves both: the
    community "gauges" are just donuts at 40% / 7% fill, and the summary donut is
    11% fill. Decorative + aria-hidden; the readable value is adjacent HTML text.

  * ``pictogram`` -- a "1 in N" person-glyph pictogram for the social-network
    ratios (1 in 5 / 7 / 8 / 8). Decorative + aria-hidden; the ratio is also
    stated as real HTML text.

Bar charts are rendered as CSS bars with real HTML text values (in build_html),
so axe-core measures genuine HTML contrast and they print identically under
WeasyPrint -- no SVG bar is needed here.
"""

import math

# Single-stat colours sampled to mirror the source brief: a steel blue for the
# community gauges and the summary donut, a green accent available if needed.
# Both meet >=3:1 against white for the non-text graphic-object contrast rule
# (SC 1.4.11), and every value is ALSO real dark-ink HTML text alongside.
BLUE = "#2f5f98"
GREEN = "#6da556"
NAVY = "#193151"


def stat_donut_svg(percent_int, color, size=160, track="#d7d7e0", label=False):
    """Single-value gauge donut (used for community 40%/7% and summary 11%).

    The ring is filled to ``percent_int`` / 100 of its circumference, so it reads
    as a partial-arc gauge exactly like the source. The whole graphic is
    aria-hidden; the readable value lives in the adjacent HTML text. We default
    ``label=False`` (no SVG <text>) because axe-core cannot resolve a background
    for SVG text and flags it -- the number is provided as HTML instead.

    A solid white inner disc fills the ring's interior so any small HTML chip an
    author overlays has an opaque white background to sit on (its square bounding
    box must stay inside this disc to keep axe contrast happy).
    """
    cx = cy = size / 2
    r = size / 2 - 12
    stroke = 14
    circumference = 2 * math.pi * r
    filled = circumference * (percent_int / 100)
    hole_r = r - stroke / 2 - 1  # solid disc that fills the ring's interior
    text = ""
    if label:
        text = (
            f'<text x="{cx}" y="{cy}" text-anchor="middle" '
            f'dominant-baseline="central" font-size="34" font-weight="800" '
            f'font-family="-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif" '
            f'fill="#1a1f29">{percent_int}%</text>'
        )
    return (
        f'<svg viewBox="0 0 {size} {size}" width="{size}" height="{size}" '
        f'role="presentation" aria-hidden="true" focusable="false" '
        f'class="donut">'
        f'<circle cx="{cx}" cy="{cy}" r="{r:.2f}" fill="none" '
        f'stroke="{track}" stroke-width="{stroke}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r:.2f}" fill="none" '
        f'stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" '
        f'stroke-dasharray="{filled:.2f} {circumference:.2f}" '
        f'transform="rotate(-90 {cx} {cy})"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{hole_r:.2f}" fill="#ffffff"/>'
        f'{text}</svg>'
    )


def pictogram(total=5, filled=1, accent="#193151", on_color="#ffffff"):
    """Decorative '1 in N' pictogram (aria-hidden): N person glyphs, ``filled``
    highlighted. Purely visual -- the same ratio is stated in text next to it, so
    marking the graphic aria-hidden is correct (it carries no information the text
    does not).

    Inline presentation fills are emitted on each glyph because WeasyPrint does
    not cascade the document <style> into inline SVG; the .pictogram CSS rules
    give the identical result in browsers (CSS overrides these attributes there).
    """
    glyph = ('<path d="M14 8 a6 6 0 1 1 -0.01 0 z" />'
             '<path d="M14 16 c-6 0 -9 4 -9 10 v8 h18 v-8 c0 -6 -3 -10 -9 -10 z" />')
    figs = []
    for i in range(total):
        on = i < filled
        cls = "on" if on else "off"
        if on:
            fill = f'fill="{on_color}"'
        else:
            # Dimmed but still >=3:1 against the card it sits on; decorative only.
            fill = f'fill="{accent}" fill-opacity="0.30"'
        figs.append(
            f'<g class="pg {cls}" {fill} transform="translate({i*30},2)">{glyph}</g>')
    return (
        f'<svg class="pictogram" aria-hidden="true" focusable="false" '
        f'viewBox="0 0 {total*30-2} 40" width="{total*30-2}" height="40" '
        f'role="presentation">{"".join(figs)}</svg>'
    )
