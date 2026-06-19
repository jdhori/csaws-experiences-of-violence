"""Single source of truth for the accessible CSaWS "Experiences of Violence" brief.

Every deliverable (Markdown, HTML, PDF) is generated from the data below so the
three formats can never drift apart. Content is a FAITHFUL transcription of the
original two-page infographic:

    "Experiences of Violence in Daily Life: Results from the 2020 California
     Safety and Wellbeing Survey (CSaWS)"
    California Firearm Violence Research Center, UC Davis Health. August 2022.

NON-NEGOTIABLE data-fidelity rules (mirroring the sibling CSaWS briefs):

1. Figures printed in the original are transcribed EXACTLY (community 40% / 7%;
   the social-network "1 in N" ratios; "nearly 2 in 3"; "11%"; the statewide
   estimates; "19.4 million"; the three exact gun-ownership percentages
   11.2% / 3.4% / 3.9%). They are never modernized, rounded differently, or
   "corrected."

2. The RACE/ETHNICITY chart plots two stacked, UNLABELLED experiences on a
   0%-50% axis with no printed data labels. Its per-group values below are
   APPROXIMATE *group totals* read off that axis (rounded), clearly marked as
   approximate (with a "~"), never presented as exact and never split into
   invented per-segment numbers. The two contributing experiences are named in
   prose exactly as printed.

3. The AGE chart is a two-line trend plot on a 5%-25% axis with FOUR UNLABELLED
   age groupings and NO numeric data labels. We therefore transcribe only the
   DIRECTION of each trend as printed (one rises with age, one is highest among
   the young). We invent NO per-point percentages and no age-bracket bounds.

The peer-reviewed source study is open access and linked so anyone can verify
the exact figures behind every chart. This is legitimate public-health violence-
PREVENTION content; this edition is not affiliated with or endorsed by UC Davis.
"""

# ---------------------------------------------------------------------------
# Document-level metadata
# ---------------------------------------------------------------------------

META = {
    "title": "Experiences of Violence in Daily Life",
    "subtitle": "Results from the 2020 California Safety and Wellbeing Survey (CSaWS)",
    "date": "August 2022",
    "publisher": "California Firearm Violence Research Center, UC Davis Health",
    "lang": "en",
    "description": (
        "Accessible (WCAG 2.1 AA) digital edition of the UC Davis California "
        "Firearm Violence Research Center research brief summarizing the 2020 "
        "California Safety and Wellbeing Survey findings on broader experiences "
        "of violence in daily life among adults in California."
    ),
    "keywords": (
        "CSaWS, California Safety and Wellbeing Survey, violence prevention, "
        "firearm violence, exposure to violence, experiences of violence, "
        "community violence, social networks, UC Davis, public health, "
        "accessibility"
    ),
    # Full recommended citation as printed on page 2.
    "citation": (
        "Wintemute GJ, Aubel AJ, Pallin R, Schleimer JP, Kravitz-Wirtz N. "
        "Experiences of violence in daily life among adults in California: a "
        "population-representative survey. Inj. Epidemiol. 2022 Jan 3;9(1):1."
    ),
    # Short cite as printed on page 1 (same article).
    "citation_short": "Wintemute GJ, et al. Inj. Epidemiol. 2021.",
    "doi": "10.1186/s40621-021-00367-1",
    "doi_url": "https://doi.org/10.1186/s40621-021-00367-1",
    "center_url": "https://health.ucdavis.edu/vprp/ucfc",
    "center_email": "hs-vprp@ucdavis.edu",
}

# Hero framing (page 1, top).
HEADLINE = (
    "Violence is experienced by far more people than is typically recognized."
)

# The two ways violence is experienced (the house + people icons on page 1).
INTRO_MODES = [
    (
        "Firsthand",
        "Some experience violence firsthand through direct or witnessed "
        "victimization.",
    ),
    (
        "More broadly",
        "But violence can also be experienced more broadly within a community "
        "or social network.",
    ),
]

# Transition banner introducing the six broader experiences.
SURVEY_LEDE = (
    "We surveyed California adults about 6 broader experiences of violence in "
    "daily life..."
)

# ---------------------------------------------------------------------------
# Page 1 -- the six broader experiences
# ---------------------------------------------------------------------------

# "2 in their community..." -- exact percentages (gauge graphics in the source).
COMMUNITY = {
    "heading": "2 in their community...",
    "items": [
        {
            "percent": "40%",
            "value": 40,
            "text": "encountered 1 or more sidewalk memorials in an average week.",
        },
        {
            "percent": "7%",
            "value": 7,
            "text": 'considered gunshots and shootings to be a "big problem."',
        },
    ],
}

# "4 in their social network..." -- exact "1 in N" ratios (pictograms in source).
# `filled`/`total` drive the decorative "1 in N" pictogram.
SOCIAL_NETWORK = {
    "heading": "4 in their social network...",
    "items": [
        {"ratio": "1 in 5", "filled": 1, "total": 5,
         "text": "knew someone who had been shot on purpose."},
        {"ratio": "1 in 7", "filled": 1, "total": 7,
         "text": "knew someone who had shot themselves."},
        {"ratio": "1 in 8", "filled": 1, "total": 8,
         "text": "knew someone at perceived risk of violence to others."},
        {"ratio": "1 in 8", "filled": 1, "total": 8,
         "text": "knew someone at perceived risk of violence to themselves."},
    ],
}

# Top-line summary (page 1, bottom-left) -- exact.
SUMMARY = {
    "lead": (
        "Nearly 2 in 3 reported at least 1 of these broader experiences of "
        "violence."
    ),
    "donut": {
        "percent": "11%",
        "value": 11,
        "text": "reported 3 or more.",
    },
}

# "Statewide, an estimated..." (page 1, bottom-right) -- exact.
STATEWIDE = {
    "heading": "Statewide, an estimated...",
    "items": [
        "3.4 million adults have 3+ broader experiences of violence.",
        "4.5 million know 2+ people who have been shot or shot themselves.",
        "3 million know 2+ people at perceived risk of violence to themselves "
        "or others.",
    ],
}

# ---------------------------------------------------------------------------
# Page 2
# ---------------------------------------------------------------------------

# "What we learned:" -- four takeaways, transcribed exactly (incl. 19.4 million).
WHAT_WE_LEARNED = [
    "Broader experiences of violence are widespread. An estimated 19.4 million "
    "CA adults experience at least 1.",
    "Unlike most forms of direct victimization, gender was not associated with "
    "these broader experiences of violence.",
    "Unfavorable neighborhood conditions rooted in structural inequities "
    "disproportionately burden Black and Latinx communities; these same groups "
    "experience higher rates of violence in their communities and social "
    "networks.",
    "As with direct or witnessed victimization, these broader experiences of "
    "violence are likely to have far reaching social and health consequences, "
    "and we all have a stake in better understanding and preventing violence "
    "in its many forms.",
]

# GENDER finding (page 2) -- prose only, no chart, no numbers in source.
GENDER = {
    "heading": "Gender",
    "finding": "Women reported these broader experiences of violence as often as men.",
    "context": (
        "This is unlike most forms of direct victimization, for which men are "
        "at elevated risk."
    ),
}

# RACE/ETHNICITY (page 2) -- stacked bars on a 0%-50% axis, NO printed data
# labels and two UNLABELLED stacked experiences. Per-group values are APPROXIMATE
# group totals read off that axis (rounded), clearly marked approximate; the two
# contributing experiences are named in prose exactly as printed.
RACE_ETHNICITY = {
    "heading": "Race / ethnicity",
    "finding": "Black and Latinx respondents more often experienced:",
    "experiences": [
        "2+ sidewalk memorials in a week",
        'gunshots and shootings as a "big problem" in their neighborhood',
    ],
    "axis_note": (
        "The original chart stacks these two experiences on a 0%-50% axis but "
        "prints no numeric data labels and does not separate the two stacked "
        "values. The percentages shown here are approximate group totals read "
        "off that axis (rounded to the nearest few percent), not exact figures "
        "and not a per-experience breakdown."
    ),
    # (group, approximate combined total %) -- read off the 0%-50% axis.
    "rows": [
        ("Black", 45),
        ("Latinx", 45),
        ("Asian", 22),
        ("White", 22),
    ],
}

# AGE (page 2) -- two-line trend plot on a 5%-25% axis with four UNLABELLED age
# groupings and NO numeric data labels. Transcribe DIRECTION only; invent no
# per-point percentages and no age-bracket bounds.
AGE = {
    "heading": "Age",
    "note": (
        "The original is a line chart on a 5%-25% axis with four unlabelled age "
        "groupings and no numeric data labels, so only the direction of each "
        "trend is given here (no per-age percentages are stated)."
    ),
    "trends": [
        {
            "label": "Knew someone who had shot themselves",
            "direction": "Increased with age.",
        },
        {
            "label": "Knew someone at perceived risk of violence to themselves",
            "direction": "Was most common among younger respondents.",
        },
    ],
}

# GUN OWNERSHIP (page 2) -- EXACT percentages on a horizontal bar.
GUN_OWNERSHIP = {
    "heading": "Gun ownership",
    "metric": "Knows 2+ people at perceived risk of violence to others",
    "finding": (
        "Non-owners living with owners more often reported these broader "
        "experiences of violence in their social networks."
    ),
    # (group, exact %) -- printed labels in the source.
    "rows": [
        ("Non-owners living with owners", 11.2),
        ("Owners", 3.4),
        ("Non-owners", 3.9),
    ],
}

# Survey methodology box (page 2) -- standard CSaWS text.
METHODOLOGY = (
    "The California Safety and Wellbeing Survey (CSaWS) is an ongoing, "
    "statewide, probability-based Internet survey developed by the California "
    "Firearm Violence Research Center and administered by the research firm "
    "Ipsos. CSaWS asks questions on a wide range of topics related to firearm "
    "ownership and exposure to violence and its consequences. More than 2,500 "
    "California adults participate in CSaWS at each wave, and their answers are "
    "weighted to be statistically representative of the adult population of the "
    "state. The 2020 wave of CSaWS was administered from July 14-27, 2020, with "
    "funding from the State of California."
)

DISCLAIMER = (
    "The California Firearm Violence Research Center is housed at the UC Davis "
    "Violence Prevention Research Program. For more information, visit "
    "health.ucdavis.edu/vprp/ucfc or send an email to hs-vprp@ucdavis.edu. This "
    "content is solely the responsibility of the study's authors and does not "
    "necessarily represent the views of the California Firearm Violence "
    "Research Center."
)

# Clearly-labeled editorial addition (NOT part of the original infographic).
# Responsible inclusion given the brief references self-directed violence.
EDITOR_NOTE = {
    "heading": "About this accessible edition",
    "body": (
        "This is a faithful, accessible (WCAG 2.1 AA) digital re-creation of a "
        "two-page infographic published by the California Firearm Violence "
        "Research Center at UC Davis Health. Every figure printed in the "
        "original is transcribed exactly. The race/ethnicity chart in the "
        "original stacks two experiences on a 0%-50% axis with no printed data "
        "labels, so its values are given here as approximate group totals read "
        "from that axis and are clearly marked as approximate; the age chart "
        "prints no numeric data labels, so only the direction of each trend is "
        "stated. The peer-reviewed source study is linked for anyone who wants "
        "to verify the exact figures. This edition is not affiliated with or "
        "endorsed by UC Davis."
    ),
    "crisis": (
        "If you or someone you know is in crisis, call or text 988 (the U.S. "
        "Suicide and Crisis Lifeline), available 24/7. In an emergency, call "
        "911. This crisis resource is added by this accessible edition and was "
        "not part of the original infographic."
    ),
}
