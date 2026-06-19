#!/usr/bin/env python3
"""Generate the self-contained, accessible (WCAG 2.1 AA) HTML infographic.

A faithful *visual* re-creation of the original two-page "Experiences of Violence
in Daily Life" infographic -- brand colours, gauge donuts, "1 in N" pictograms,
a "What we learned" accent panel, single-series bar charts -- rebuilt so it is
fully accessible:

- One file, zero external requests (self-contained; strict CSP).
- Semantic landmarks, single h1, logical heading order, skip link, lang.
- Every chart is DECORATIVE (aria-hidden) and paired with a real data <table>
  (caption + scoped headers). The table is the accessible source of truth.
- Bar charts are CSS bars (no SVG text), so contrast is real HTML text -- robust
  under axe-core and renders identically in WeasyPrint's PDF.
- Optional interactive Highcharts (inlined) are layered on top of the static
  SVG/CSS + table as progressive enhancement (.chart-figure / .chart-ready
  swap). If JS is off or Highcharts fails, the static layer + table stay.
- Print CSS makes the same markup render as a clean tagged PDF/UA-1.

Data-fidelity rules from content.py are preserved verbatim:
- Race/ethnicity bars are APPROXIMATE group totals (every value prefixed "~").
- Gun-ownership bars are EXACT percentages (no "~").
- Age has NO numeric labels -> direction only, no invented percentages.
"""

import base64
import html
import json
from pathlib import Path

import content as C
import charts

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "document" / "CSaWS_ExperiencesOfViolence.html"
LIB = HERE / "lib"
ASSETS = HERE / "assets"

# Race/ethnicity bars share the source chart's 0%-50% axis.
RACE_AXIS_MAX = 50
# Gun-ownership values are 3.4%-11.2%; a 12% axis with 3% ticks reads cleanly.
GUN_AXIS_MAX = 12
GUN_TICK = 3

# Progressive-enhancement Highcharts specs, collected then emitted once.
BAR_SPECS = {}
DONUT_SPECS = {}


def read_lib(name):
    return (LIB / name).read_text(encoding="utf-8")


def asset_data_uri(name, mime="image/png"):
    """Inline a brand asset as a base64 data: URI so the file stays self-contained
    (zero external requests) and works under the strict CSP (img-src data:)."""
    raw = (ASSETS / name).read_bytes()
    return f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}"


def brand_logo(name, alt, cls):
    """A real brand asset from the original document, with a meaningful accessible
    name (it conveys the source organisation, so it is NOT aria-hidden)."""
    return (f'<img class="{cls}" src="{asset_data_uri(name)}" alt="{esc(alt)}" '
            f'decoding="async" loading="lazy">')


def esc(s):
    return html.escape(str(s), quote=True)


# --- Highcharts configs (JSON-serializable; no functions) -------------------

def bar_config(rows, axis_max, tick, approximate, desc, sr_title):
    """Single-series horizontal-bar config.

    Like the sibling, the Highcharts legend and on-bar data labels are OFF:
    those render as SVG <text> that axe-core cannot resolve a background for
    (false-positive contrast failures). Values are announced on keyboard focus by
    the accessibility module and listed in the always-present data table. Axis
    labels use useHTML so axe measures real HTML contrast (dark ink on the white
    chart background ~= 15:1 -> passes). A solid white chart background (not
    transparent) lets axe compute that ratio for any remaining axis text.
    """
    cats = [r[0] for r in rows]
    suffix = "% (approximate)" if approximate else "%"
    axis_title = "Percent (approximate)" if approximate else "Percent"
    return {
        "chart": {"type": "bar", "height": 96 + len(rows) * 70,
                  "backgroundColor": "#ffffff", "style": {"fontFamily": "inherit"},
                  "spacingBottom": 16},
        # Title text is the chart's screen-reader region heading (Highcharts a11y
        # reads options.title.text; with None it falls back to a generic "Chart").
        # It is hidden visually via CSS (.highcharts-title{display:none}) since the
        # <figcaption> already labels the chart for sighted users.
        "title": {"text": sr_title},
        "credits": {"enabled": False},
        "colors": ["#2f5f98"],
        "accessibility": {"enabled": True, "description": desc,
                          "point": {"valueSuffix": suffix}},
        "legend": {"enabled": False},
        "xAxis": {"categories": cats, "lineColor": "#c9ced9", "tickColor": "#c9ced9",
                  "labels": {"useHTML": True,
                             "style": {"color": "#1a1f29", "fontSize": "12px",
                                       "backgroundColor": "#ffffff"}}},
        "yAxis": {"min": 0, "max": axis_max, "tickInterval": tick,
                  "gridLineColor": "#dbe0ea",
                  "title": {"text": axis_title, "useHTML": True,
                            "style": {"color": "#3d4554", "backgroundColor": "#ffffff"}},
                  "labels": {"format": "{value}%", "useHTML": True,
                             "style": {"color": "#1a1f29", "fontSize": "12px",
                                       "backgroundColor": "#ffffff"}}},
        "tooltip": {"valueSuffix": suffix},
        "plotOptions": {"bar": {"borderWidth": 0, "pointPadding": 0.12,
                                "dataLabels": {"enabled": False}}},
        "series": [{"name": axis_title, "data": [r[1] for r in rows]}],
    }


def donut_config(percent, color, desc, sr_title):
    """Two-slice gauge donut for a single stat (text-free, like the sibling).

    The coloured slice is the percentage; the remainder is a light track. No data
    labels / legend / SVG text (axe-core can't resolve a background for chart
    text). The readable value is the adjacent HTML <p>; the accessibility module
    announces it on focus. innerSize 76% keeps the hole large.
    """
    track = "#e3e7ef"
    return {
        "chart": {"type": "pie", "height": 160, "width": 160, "margin": [0, 0, 0, 0],
                  "backgroundColor": "transparent", "style": {"fontFamily": "inherit"}},
        # Screen-reader region heading (hidden visually via CSS); avoids the
        # generic "Chart" heading Highcharts emits when title.text is None.
        "title": {"text": sr_title},
        "credits": {"enabled": False},
        "accessibility": {"enabled": True, "description": desc,
                          "point": {"valueSuffix": "%"}},
        "legend": {"enabled": False},
        "tooltip": {"pointFormat": "<b>{point.y}%</b>", "outside": True},
        "plotOptions": {"pie": {
            "innerSize": "76%", "borderWidth": 0,
            "dataLabels": {"enabled": False},
            "states": {"inactive": {"opacity": 1}}}},
        "series": [{"name": "Share", "data": [
            {"name": "Reported", "y": percent, "color": color},
            {"name": "Other", "y": 100 - percent, "color": track},
        ]}],
    }


# --- component builders -----------------------------------------------------

def gauge_card(item, color, cid, desc):
    """A community gauge: decorative donut (SVG static / optional Highcharts) +
    the value and text as real HTML. The donut is aria-hidden; an sr-only prefix
    repeats the percent so the paragraph reads naturally to assistive tech."""
    n = item["value"]
    sr_title = f'{item["percent"]} {item["text"].rstrip(".")}'
    DONUT_SPECS[cid] = donut_config(n, color, desc, sr_title)
    return (
        f'<div class="gauge-card chart-figure">'
        f'<div class="donut-wrap">'
        f'<div class="donut-interactive" id="{esc(cid)}"></div>'
        f'<div class="donut-static">{charts.stat_donut_svg(n, color, label=False)}</div>'
        f'<span class="donut-num" aria-hidden="true">{esc(item["percent"])}</span>'
        f'</div>'
        f'<p><span class="sr-only">{esc(item["percent"])}: </span>{esc(item["text"])}</p>'
        f'</div>'
    )


def community_table(block):
    rows = []
    for it in block["items"]:
        rows.append(
            f'<tr><th scope="row">{esc(it["text"])}</th>'
            f'<td>{esc(it["percent"])}</td></tr>'
        )
    return (
        f'<table class="data"><caption>In their community (exact percentages)</caption>'
        f'<thead><tr><th scope="col">Experience</th>'
        f'<th scope="col">Percent of respondents</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table>'
    )


def ratio_card(item, idx):
    """A social-network "1 in N" stat card: decorative pictogram (aria-hidden) +
    the ratio and text as real HTML."""
    pg = charts.pictogram(item["total"], item["filled"])
    return (
        f'<div class="ratio-card">'
        f'<div class="ratio-pic">{pg}</div>'
        f'<span class="ratio-num" aria-hidden="true">{esc(item["ratio"])}</span>'
        f'<p><span class="sr-only">{esc(item["ratio"])} respondents </span>'
        f'{esc(item["text"])}</p>'
        f'</div>'
    )


def social_table(block):
    rows = []
    for it in block["items"]:
        rows.append(
            f'<tr><th scope="row">{esc(it["text"])}</th>'
            f'<td>{esc(it["ratio"])}</td></tr>'
        )
    return (
        f'<table class="data"><caption>In their social network (exact ratios)</caption>'
        f'<thead><tr><th scope="col">Experience</th>'
        f'<th scope="col">Share of respondents</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table>'
    )


def summary_donut(block):
    d = block["donut"]
    n = d["value"]
    DONUT_SPECS["donut-summary"] = donut_config(
        n, charts.BLUE, f'{d["percent"]} of respondents {d["text"]}',
        f'{d["percent"]} reported 3 or more broader experiences of violence')
    return (
        f'<div class="summary-row">'
        f'<p class="lead">{esc(block["lead"])}</p>'
        f'<div class="gauge-card chart-figure">'
        f'<div class="donut-wrap">'
        f'<div class="donut-interactive" id="donut-summary"></div>'
        f'<div class="donut-static">{charts.stat_donut_svg(n, charts.BLUE, label=False)}</div>'
        f'<span class="donut-num" aria-hidden="true">{esc(d["percent"])}</span>'
        f'</div>'
        f'<p><span class="sr-only">{esc(d["percent"])}: </span>{esc(d["text"])}</p>'
        f'</div>'
        f'</div>'
        f'<table class="data"><caption>Summary (exact)</caption>'
        f'<thead><tr><th scope="col">Measure</th>'
        f'<th scope="col">Percent of respondents</th></tr></thead>'
        f'<tbody>'
        f'<tr><th scope="row">Reported at least 1 broader experience of violence</th>'
        f'<td>Nearly 2 in 3</td></tr>'
        f'<tr><th scope="row">Reported 3 or more</th>'
        f'<td>{esc(d["percent"])}</td></tr>'
        f'</tbody></table>'
    )


def _bar(label, value, axis_max, mark):
    w = max(2.0, value / axis_max * 100)  # min width so a tiny bar stays visible
    return (
        f'<div class="bc-row">'
        f'<span class="bc-cat">{esc(label)}</span>'
        f'<span class="bc-track"><span class="bc-fill" '
        f'style="width:{w:.1f}%"></span></span>'
        f'<span class="bc-num">{mark}{value}%</span>'
        f'</div>'
    )


def race_bar_chart(block):
    """Single-series APPROXIMATE bar chart for race/ethnicity (every value "~").

    Static CSS bars are aria-hidden; every number repeats as real HTML text so
    axe measures HTML contrast and it prints identically. The data table is the
    accessible source. Interactive Highcharts layers over once .chart-ready.
    """
    BAR_SPECS["bar-race"] = bar_config(
        block["rows"], RACE_AXIS_MAX, 10, True,
        "Approximate combined share of respondents reporting these two "
        "community experiences of violence, by race and ethnicity, read off the "
        "original chart's 0 to 50 percent axis.",
        "Community experiences of violence by race and ethnicity (approximate)")
    bars = "".join(_bar(g, v, RACE_AXIS_MAX, "~") for g, v in block["rows"])
    axis = ('<div class="bc-axis" aria-hidden="true">'
            + "".join(f"<span>{t}%</span>" for t in range(0, RACE_AXIS_MAX + 1, 10))
            + "</div>")
    table_rows = "".join(
        f'<tr><th scope="row">{esc(g)}</th><td>~{v}%</td></tr>'
        for g, v in block["rows"])
    table = (
        f'<table class="data"><caption>Race and ethnicity '
        f'(approximate combined group totals)</caption>'
        f'<thead><tr><th scope="col">Group</th>'
        f'<th scope="col">Approximate combined percent</th></tr></thead>'
        f'<tbody>{table_rows}</tbody></table>'
    )
    note = (
        f'<p class="note">Note: {esc(block["axis_note"])} For the exact data, '
        f'see <a href="{esc(C.META["doi_url"])}">the peer-reviewed source study '
        f'(DOI {esc(C.META["doi"])})</a>.</p>'
    )
    return (
        f'<figure class="bar-card chart-figure">'
        f'<figcaption>Approximate combined group totals (0&ndash;50% axis)</figcaption>'
        f'<div class="bar-interactive" id="bar-race"></div>'
        f'<div class="barchart bar-static" aria-hidden="true">{bars}{axis}</div>'
        f'<div class="chart-data">{table}</div>'
        f'{note}'
        f'</figure>'
    )


def gun_bar_chart(block):
    """Single-series EXACT bar chart for gun ownership (no "~"; one decimal)."""
    BAR_SPECS["bar-gun"] = bar_config(
        block["rows"], GUN_AXIS_MAX, GUN_TICK, False,
        "Exact share of respondents who know two or more people at perceived "
        "risk of violence to others, by household firearm ownership.",
        "Knows 2+ people at perceived risk of violence to others, "
        "by gun ownership")
    bars = "".join(_bar(g, v, GUN_AXIS_MAX, "") for g, v in block["rows"])
    axis = ('<div class="bc-axis" aria-hidden="true">'
            + "".join(f"<span>{t}%</span>" for t in range(0, GUN_AXIS_MAX + 1, GUN_TICK))
            + "</div>")
    table_rows = "".join(
        f'<tr><th scope="row">{esc(g)}</th><td>{v}%</td></tr>'
        for g, v in block["rows"])
    table = (
        f'<table class="data"><caption>{esc(block["metric"])} '
        f'(exact percentages)</caption>'
        f'<thead><tr><th scope="col">Group</th>'
        f'<th scope="col">Percent of respondents</th></tr></thead>'
        f'<tbody>{table_rows}</tbody></table>'
    )
    return (
        f'<figure class="bar-card chart-figure">'
        f'<figcaption>{esc(block["metric"])}</figcaption>'
        f'<div class="bar-interactive" id="bar-gun"></div>'
        f'<div class="barchart bar-static" aria-hidden="true">{bars}{axis}</div>'
        f'<div class="chart-data">{table}</div>'
        f'</figure>'
    )


# --- CSS --------------------------------------------------------------------

CSS = """
:root{
  color-scheme: light;
  --ink:#1a1f29; --muted:#3d4554; --line:#c9ced9;
  --bg:#ffffff; --panel:#f4f6fb;
  --brand:#0b2f55; --blue:#1f6fb2; --blue-dark:#0b3d66;
  --bar:#2f5f98; --navy:#193151;
  --lavender:#e9e5f5; --lightblue:#e7f0fb; --focus:#b8002e;
  --space:1.25rem; --maxw:64rem;
}
*{box-sizing:border-box}
html{font-size:100%}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  line-height:1.55}
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;
  clip:rect(0,0,0,0);white-space:nowrap;border:0}
.skip{position:absolute;left:-999px;top:0;background:var(--brand);color:#fff;
  padding:.6rem 1rem;z-index:10;border-radius:0 0 .4rem 0}
.skip:focus{left:0}
.wrap{max-width:var(--maxw);margin:0 auto;padding:0 var(--space)}
a{color:#0a4f8a}
a:focus-visible, summary:focus-visible, th a:focus-visible{
  outline:3px solid var(--focus);outline-offset:2px}

/* Hero -- solid colour (no gradient image) so axe can measure white text. */
header.hero{background:var(--navy);color:#fff;padding:1.6rem 0 2.2rem;
  border-bottom:4px solid #2f5f98}
.hero-brand{display:flex;align-items:center;gap:.8rem;margin-bottom:.8rem}
.csaws-mark{width:46px;height:46px;background:#fff;border-radius:.5rem;padding:.25rem;
  flex:0 0 auto}
header.hero .eyebrow{margin:0;font-size:.85rem;letter-spacing:.12em;text-transform:uppercase;
  color:#bcd3ec;font-weight:700}
header.hero h1{margin:.35rem 0 .4rem;font-size:clamp(1.6rem,1rem+3vw,2.8rem);line-height:1.12;
  max-width:26ch}
header.hero p.sub{margin:.15rem 0;color:#d7e3f1;font-size:1.05rem}

main{padding:1.5rem 0 2.5rem}
section{margin:0 0 1.5rem}
/* Left accent bar via border (no ::before): a generated-content box makes
   WeasyPrint's tagger emit a duplicate /H2. */
h2{font-size:clamp(1.3rem,1rem+1.3vw,1.7rem);color:var(--brand);margin:2rem 0 .4rem;
  border-left:.45rem solid var(--blue);padding-left:.6rem;line-height:1.25}
.section-sub{color:var(--muted);margin:.1rem 0 1rem}
h3{font-size:1.02rem;color:var(--brand);margin:0 0 .5rem}

.lead{font-size:1.18rem;background:var(--panel);border-left:5px solid var(--blue);
  padding:1rem 1.2rem;border-radius:.4rem;margin:.4rem 0 1rem}

/* Intro modes (firsthand / more broadly) */
.modes{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:1rem;
  margin:.6rem 0 1rem}
.mode-card{background:#fff;border:1px solid var(--line);border-radius:.6rem;
  padding:1rem 1.2rem;box-shadow:0 1px 2px rgba(11,47,85,.06)}
.mode-card h3{margin-top:0}
.mode-card p{margin:0}

/* Survey lede banner */
.lede{background:var(--navy);color:#fff;border-radius:.7rem;padding:1.1rem 1.4rem;
  font-size:1.12rem;font-weight:600;margin:1rem 0}

/* Community gauges */
.gauge-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:1rem}
.gauge-card{background:var(--panel);border-radius:.6rem;padding:1.2rem;text-align:center}
.donut-wrap{position:relative;width:160px;height:160px;margin:0 auto .6rem}
.donut-interactive,.donut-static{position:absolute;inset:0;width:160px;height:160px}
.donut-interactive{display:none}
.chart-figure.chart-ready .donut-interactive{display:block}
.chart-figure.chart-ready .donut-static{display:none}
/* Own solid white background so axe computes contrast directly; kept small
   (5rem chip) so its square bounding box stays inside the SVG's white hole. */
.donut-num{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);
  width:5rem;height:5rem;border-radius:50%;background:#fff;display:grid;place-items:center;
  font-size:1.7rem;font-weight:800;color:var(--ink);pointer-events:none}
.gauge-card p{margin:.2rem 0 0;font-size:1rem}

/* Social-network ratio cards (pictograms) */
.ratio-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(13rem,1fr));gap:1rem}
.ratio-card{background:var(--navy);color:#fff;border-radius:.6rem;padding:1.2rem 1.1rem;
  text-align:center;display:flex;flex-direction:column;align-items:center;gap:.5rem}
.ratio-pic{min-height:40px;display:flex;align-items:center}
.pictogram{height:38px;width:auto}
.pictogram .pg.on path{fill:#ffffff}
.pictogram .pg.off path{fill:rgba(255,255,255,.30)}
.ratio-num{font-size:1.7rem;font-weight:800;line-height:1}
.ratio-card p{margin:0;color:#eaf1f9;font-size:.98rem}

/* Summary row */
.summary-row{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);
  gap:1.2rem;align-items:center}
.summary-row .gauge-card{background:var(--panel)}

/* Statewide bullets */
ul.statewide{list-style:none;padding:0;margin:.4rem 0;display:grid;gap:.6rem}
ul.statewide li{background:var(--lightblue);border:1px solid #c4ddf4;border-radius:.5rem;
  padding:.7rem .9rem;color:var(--blue-dark);font-weight:600}

/* Bar charts */
figure.bar-card{margin:0;background:#fff;border:1px solid var(--line);border-radius:.6rem;
  padding:1.1rem 1.2rem;box-shadow:0 1px 2px rgba(11,47,85,.06)}
figure.bar-card figcaption{font-weight:700;color:var(--brand);margin-bottom:.6rem}
.barchart{display:grid;gap:.55rem}
.bc-row{display:grid;grid-template-columns:13rem 1fr auto;gap:.6rem;align-items:center}
.bc-cat{font-size:.92rem;color:var(--ink);font-weight:600}
.bc-track{position:relative;background:#eef1f6;border-radius:3px;height:1.1rem;overflow:hidden}
.bc-fill{display:block;height:100%;border-radius:3px 0 0 3px;min-width:.2rem;background:var(--bar)}
.bc-num{font-size:.88rem;font-weight:700;color:var(--ink);font-variant-numeric:tabular-nums;
  min-width:3.4rem;text-align:right}
.bc-axis{display:flex;justify-content:space-between;margin:.45rem 0 0 13.6rem;
  font-size:.75rem;color:var(--muted)}
/* Progressive enhancement: static CSS bars are the DEFAULT; interactive
   Highcharts is hidden until JS adds .chart-ready, then we swap. */
.bar-interactive{display:none;background:#fff;border-radius:.4rem;overflow:hidden}
.chart-figure.chart-ready .bar-interactive{display:block}
.chart-figure.chart-ready .bar-static{display:none}
.highcharts-credits{display:none}
/* The chart title carries the screen-reader region heading only; hide it
   visually (the figcaption labels the chart for sighted users). */
.highcharts-title{display:none}

/* Data tables: the always-in-DOM accessible source. Visible by default (and in
   print / JS-off); collapses to sr-only once its interactive chart takes over. */
.chart-data{margin-top:.7rem;text-align:left}
.chart-figure.chart-ready .chart-data{position:absolute;width:1px;height:1px;
  padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
table.data{border-collapse:collapse;width:100%;font-size:.95rem;margin:.4rem 0}
table.data caption{text-align:left;font-weight:700;color:var(--brand);padding:.2rem 0 .4rem;
  font-size:.98rem}
table.data th,table.data td{border:1px solid var(--line);padding:.4rem .6rem;text-align:left}
table.data thead th{background:var(--brand);color:#fff;border-color:var(--brand)}
table.data tbody th{background:#fff;font-weight:600}
table.data td{text-align:right;font-variant-numeric:tabular-nums}

/* Findings / context prose */
.finding{font-size:1.08rem;font-weight:700;color:var(--brand);margin:.4rem 0 .3rem}
.context{margin:.2rem 0 1rem}
ul.experiences{margin:.3rem 0 1rem;padding-left:1.2rem}
ul.experiences li{margin:.3rem 0}

/* Age trends list */
.trend-list{display:grid;gap:.6rem;margin:.4rem 0}
.trend-card{background:var(--panel);border:1px solid var(--line);border-radius:.5rem;
  padding:.8rem 1rem}
.trend-card .lbl{font-weight:700;color:var(--brand);display:block}
.trend-card .dir{color:var(--muted)}

/* "What we learned" accent panel */
.learned{background:var(--lavender);border-radius:.7rem;padding:1.2rem 1.4rem;
  border:1px solid #d3cbe9}
.learned h2{margin-top:0;border-left-color:#8a79b5}
.learned ul{margin:.3rem 0 0;padding-left:1.2rem}
.learned li{margin:.45rem 0}

/* Methodology */
.methodology{position:relative;background:var(--lightblue);border-radius:.6rem;
  padding:1.1rem 1.3rem;border:1px solid #c4ddf4}
.csaws-aside{float:right;width:88px;height:88px;margin:0 0 .6rem 1rem;shape-outside:circle()}
.note{font-size:.86rem;color:var(--muted);margin:.6rem 0 0}

/* Editorial note + crisis box */
.editor{border:2px solid var(--blue);border-radius:.6rem;padding:1.1rem 1.3rem;
  background:#eef4fb;margin-top:2rem}
.editor h2{margin-top:0}
.crisis{font-weight:700;background:#fff3f4;border:1px solid #e3b6bd;border-radius:.4rem;
  padding:.7rem .9rem;margin-top:.6rem;color:#7a1020}

/* Footer brand lockup */
footer.brief{border-top:1px solid var(--line);padding:1.5rem 0;color:var(--muted);font-size:.88rem}
.brand-lockup{display:block;height:auto;width:min(320px,80%);margin:0 0 1rem}

@media (max-width:760px){
  .summary-row{grid-template-columns:1fr}
  .bc-row{grid-template-columns:1fr auto}
  .bc-cat{grid-column:1 / -1}
  .bc-axis{margin-left:0}
  .brand-lockup{width:min(320px,100%)}
}
@media (prefers-reduced-motion: reduce){*{animation:none!important;transition:none!important}}

@media print{
  @page{size:letter;margin:16mm 14mm;
    @top-center{content:"Experiences of Violence in Daily Life - CSaWS 2020";
      font-size:8pt;color:#555}
    @bottom-right{content:"Page " counter(page) " of " counter(pages);font-size:8pt;color:#555}}
  body{font-size:10pt}
  .skip{display:none}
  header.hero, .lede, .learned, .methodology, .gauge-card, .ratio-card, .editor,
  .crisis, table.data thead th, .lead, .bc-fill, .bc-track, ul.statewide li,
  .csaws-mark, .trend-card, figure.bar-card{-webkit-print-color-adjust:exact;
    print-color-adjust:exact}
  h2{string-set:section content();bookmark-level:1;bookmark-label:content()}
  /* A data table that splits across a page break crashes WeasyPrint's PDF/UA
     tagger ("Table wrapper without a table"); the caption break-after is required. */
  table.data{break-inside:avoid}
  table.data caption{break-after:avoid}
  .gauge-card, .ratio-card, .mode-card, .trend-card, .bc-row{break-inside:avoid}
  figure.bar-card figcaption{break-after:avoid}
  .gauge-grid, .ratio-grid, .modes, .summary-row{display:block}
  .gauge-card, .ratio-card, .mode-card{margin-bottom:.6rem}
  /* WeasyPrint runs no JS (chart-ready never set), so the static layers already
     print; these also force them if a browser prints after enhancement. */
  .bar-interactive{display:none!important}
  .chart-figure .bar-static{display:grid!important}
  .donut-interactive{display:none!important}
  .chart-figure .donut-static{display:block!important}
}
"""

# CSP: self-contained (no external requests). Interactive charts add inlined
# Highcharts, so script-src allows 'unsafe-inline'. The libs use no eval /
# new Function, so 'unsafe-eval' is deliberately NOT granted.
CSP = ("default-src 'none'; img-src data:; style-src 'unsafe-inline'; "
       "script-src 'unsafe-inline'; font-src data:; base-uri 'none'; "
       "form-action 'none'")


def build():
    m = C.META
    BAR_SPECS.clear(); DONUT_SPECS.clear()
    head = f"""<!doctype html>
<html lang="{esc(m['lang'])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{esc(CSP)}">
<meta name="author" content="{esc(m['publisher'])}">
<meta name="description" content="{esc(m['description'])}">
<meta name="keywords" content="{esc(m['keywords'])}">
<title>{esc(m['title'])} - CSaWS 2020 (accessible edition)</title>
<style>{CSS}</style>
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<header class="hero"><div class="wrap">
<div class="hero-brand">{brand_logo("logo-csaws.png", "CSaWS — California Safety and Wellbeing Survey", "csaws-mark")}
<p class="eyebrow">{esc(m['publisher'])} &middot; {esc(m['date'])}</p></div>
<h1>{esc(m['title'])}</h1>
<p class="sub">{esc(m['subtitle'])}</p>
</div></header>
<main id="main"><div class="wrap">
"""

    s = [head]
    a = s.append

    # Intro: headline lead + the two modes
    a('<section aria-labelledby="intro-h">')
    a('<h2 id="intro-h">How violence is experienced</h2>')
    a(f'<p class="lead">{esc(C.HEADLINE)}</p>')
    a('<div class="modes">')
    for title, body in C.INTRO_MODES:
        a(f'<div class="mode-card"><h3>{esc(title)}</h3><p>{esc(body)}</p></div>')
    a('</div>')
    a(f'<p class="lede">{esc(C.SURVEY_LEDE)}</p>')
    a('</section>')

    # In their community (two gauges)
    a('<section aria-labelledby="comm-h">')
    a(f'<h2 id="comm-h">{esc(C.COMMUNITY["heading"])}</h2>')
    a('<p class="section-sub">Broader experiences of violence within the '
      'respondent&rsquo;s community.</p>')
    a('<div class="gauge-grid">')
    for i, it in enumerate(C.COMMUNITY["items"]):
        a(gauge_card(it, charts.BLUE, f"donut-comm-{i}",
                     f'{it["percent"]} of respondents {it["text"]}'))
    a('</div>')
    a(community_table(C.COMMUNITY))
    a('</section>')

    # In their social network (four "1 in N" pictograms)
    a('<section aria-labelledby="soc-h">')
    a(f'<h2 id="soc-h">{esc(C.SOCIAL_NETWORK["heading"])}</h2>')
    a('<p class="section-sub">Broader experiences of violence within the '
      'respondent&rsquo;s social network.</p>')
    a('<div class="ratio-grid">')
    for i, it in enumerate(C.SOCIAL_NETWORK["items"]):
        a(ratio_card(it, i))
    a('</div>')
    a(social_table(C.SOCIAL_NETWORK))
    a('</section>')

    # Summary (lead + 11% donut)
    a('<section aria-labelledby="sum-h">')
    a('<h2 id="sum-h">Overall, how widespread?</h2>')
    a(summary_donut(C.SUMMARY))
    a('</section>')

    # Statewide estimates
    a('<section aria-labelledby="state-h">')
    a(f'<h2 id="state-h">{esc(C.STATEWIDE["heading"])}</h2>')
    a('<ul class="statewide">')
    for li in C.STATEWIDE["items"]:
        a(f'<li>{esc(li)}</li>')
    a('</ul></section>')

    # What we learned (accent panel)
    a('<section class="learned" aria-labelledby="learn-h">'
      '<h2 id="learn-h">What we learned</h2><ul>')
    for t in C.WHAT_WE_LEARNED:
        a(f'<li>{esc(t)}</li>')
    a('</ul></section>')

    # Gender (prose)
    a('<section aria-labelledby="gen-h">')
    a(f'<h2 id="gen-h">{esc(C.GENDER["heading"])}</h2>')
    a(f'<p class="finding">{esc(C.GENDER["finding"])}</p>')
    a(f'<p class="context">{esc(C.GENDER["context"])}</p>')
    a('</section>')

    # Race / ethnicity (approximate single-series bar)
    a('<section aria-labelledby="race-h">')
    a(f'<h2 id="race-h">{esc(C.RACE_ETHNICITY["heading"])}</h2>')
    a(f'<p class="finding">{esc(C.RACE_ETHNICITY["finding"])}</p>')
    a('<ul class="experiences">')
    for exp in C.RACE_ETHNICITY["experiences"]:
        a(f'<li>{esc(exp)}</li>')
    a('</ul>')
    a(race_bar_chart(C.RACE_ETHNICITY))
    a('</section>')

    # Age (direction only)
    a('<section aria-labelledby="age-h">')
    a(f'<h2 id="age-h">{esc(C.AGE["heading"])}</h2>')
    a(f'<p class="section-sub">{esc(C.AGE["note"])}</p>')
    a('<div class="trend-list">')
    for tr in C.AGE["trends"]:
        a(f'<div class="trend-card"><span class="lbl">{esc(tr["label"])}</span>'
          f'<span class="dir">{esc(tr["direction"])}</span></div>')
    a('</div>')
    a('<table class="data"><caption>Age trends (direction only; no numeric '
      'data labels in the source)</caption>'
      '<thead><tr><th scope="col">Experience</th>'
      '<th scope="col">Trend with age</th></tr></thead><tbody>')
    for tr in C.AGE["trends"]:
        a(f'<tr><th scope="row">{esc(tr["label"])}</th>'
          f'<td style="text-align:left">{esc(tr["direction"])}</td></tr>')
    a('</tbody></table></section>')

    # Gun ownership (exact single-series bar)
    a('<section aria-labelledby="gun-h">')
    a(f'<h2 id="gun-h">{esc(C.GUN_OWNERSHIP["heading"])}</h2>')
    a(f'<p class="section-sub">{esc(C.GUN_OWNERSHIP["metric"])}.</p>')
    a(gun_bar_chart(C.GUN_OWNERSHIP))
    a(f'<p class="context">{esc(C.GUN_OWNERSHIP["finding"])}</p>')
    a('</section>')

    # Methodology
    a('<section aria-labelledby="meth-h"><h2 id="meth-h">About the survey</h2>')
    a(f'<div class="methodology">'
      f'{brand_logo("logo-csaws.png", "CSaWS — California Safety and Wellbeing Survey", "csaws-aside")}'
      f'<p>{esc(C.METHODOLOGY)}</p></div></section>')

    # Citation
    a('<section aria-labelledby="cite-h"><h2 id="cite-h">Recommended citation</h2>')
    a(f'<p>{esc(C.META["citation"])}</p>')
    a(f'<p>DOI: <a href="{esc(m["doi_url"])}">{esc(m["doi"])}</a></p></section>')

    # Disclaimer
    a('<section aria-labelledby="disc-h"><h2 id="disc-h">Disclaimer</h2>')
    a(f'<p>{esc(C.DISCLAIMER)}</p></section>')

    # Editorial note
    a(f'<aside class="editor" aria-labelledby="ed-h">'
      f'<h2 id="ed-h">{esc(C.EDITOR_NOTE["heading"])}</h2>'
      f'<p>{esc(C.EDITOR_NOTE["body"])}</p>'
      f'<p class="crisis">{esc(C.EDITOR_NOTE["crisis"])}</p></aside>')

    a('</div></main>')
    a(f'<footer class="brief"><div class="wrap">'
      f'{brand_logo("logo-ucdavis-cfvrc.png", "UC Davis Health — California Firearm Violence Research Center", "brand-lockup")}'
      f'<p>{esc(C.DISCLAIMER)}</p>'
      f'<p>Accessible edition generated from a single source of truth; all '
      f'survey figures transcribed faithfully from the original infographic.</p>'
      f'</div></footer>')

    # Interactive accessible charts (progressive enhancement). Inlined so the
    # file stays self-contained (zero external requests). If JS is off or this
    # fails, every figure already shows its static SVG/CSS + data table.
    a(f'<script>{read_lib("highcharts.js")}</script>')
    a(f'<script>{read_lib("accessibility.js")}</script>')
    a("<script>\n"
      "(function(){\n"
      "  if(!window.Highcharts){return;}\n"
      f"  var specs={json.dumps({**BAR_SPECS, **DONUT_SPECS})};\n"
      "  Object.keys(specs).forEach(function(id){\n"
      "    var el=document.getElementById(id);\n"
      "    if(!el){return;}\n"
      "    try{\n"
      "      Highcharts.chart(id,specs[id]);\n"
      "      var fig=el.closest('.chart-figure');\n"
      "      if(fig){fig.classList.add('chart-ready');}\n"
      "    }catch(e){/* keep the static SVG/CSS + data table fallback */}\n"
      "  });\n"
      "})();\n"
      "</script>")
    a('</body></html>')

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(s), encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
