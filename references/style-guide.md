# Style guide: what each reference does

The 7 references in `assets/style-refs/` share one unmistakable dual visual language:
1. **Photography layer:** candid 35mm Japanese/Nordic winter travel film photography (soft faded
   shadows, subtle film grain, cool overcast snow light or nostalgic blue-hour flash, effortless
   cozy winter coats/beanies/scarves, generous snow/sky breathing room — NEVER glossy AI plastic or
   gaudy shopping-mall Christmas studio backdrops).
2. **Doodle layer:** naive, slightly wobbly hand-drawn doodles made with a phone sticker-app brush
   (fluffy crayon, cotton marker, soft glow, thin pen). Doodles interact organically with the people
   — framing them, wrapping round them in 3D, rising from their hands or mouths, or floating in open
   sky — and never cover faces.

When an input photo is already suitable (Track A), keep the original photograph 100% untouched and
render the doodle layer deterministically with `scripts/make_doodle.py` (ZERO image-model calls).
When an input photo is unsuitable for direct overlay — such as an ID/passport photo, tight headshot
(大头照), or sterile formal shot (Track B) — Step B1 uses the image model ONLY to generate the
clean **photography layer** in this exact 35mm winter film aesthetic around the user's true
face/identity, and Step B2 renders the **doodle layer** deterministically via `scripts/make_doodle.py`.

| # | file | photography & framing DNA | doodle composition | brushes | palette |
|---|---|---|---|---|---|
| 2 | `ref_2_mitten.jpg` | wide snowy valley & distant snow mountains, soft muted fade, small full-body figure(s) with generous space on all 4 sides | giant mitten frames the subject(s); knitted cuff at bottom; fuzzy blue polka dots & dendritic snowflake inside; white fuzzy dots; heart in corner with caps text | fluffy white outline, fluffy blue fills, sketch heart | white, sky blue, soft fade |
| 3 | `ref_3_rings.jpg` | ⭐ **signature `rings` & `human_tree`:** snowy pine riverbank / evergreen clearing, soft overcast film tone, full-body or legs-visible upright portrait with side breathing room | 5–6 open fluffy crayon rings spiral round the upright body from chest to legs/feet (back half hidden behind body); in `human_tree`, rings taper narrower-top to wider-bottom with a glowing yellow star floating above the head; white snowflakes on loops; shaky blue crayon text (`&` in white) | fluffy / crayon / glow | pink, green, yellow, blue, white |
| 4 | `ref_4_notes.jpg` | vast snowy meadow with distant mountains & wooden cabins, bright pale sky, joyful upward snow-toss / raised-hand gesture | music notes rise in a loose trail from the raised hand/mouth; one line of hand-lettered text at bottom with blue asterisks | white marker with glow, chalk text | white + blue |
| 5 | `ref_5_snowfall.jpg` | blue-hour / snowy twilight flash candid, dreamy icy-blue film tone, lively medium/3/4 portrait | flash snow: varied-size soft out-of-focus bokeh snow orbs & fine dust (face clear), soft matte hazy pale 6-point stars (never sharp blinding lens-flare spikes), a short title (`first snow` / `初雪`) with a little snowflake and yellow ring | glow + chalk | icy blue grade |
| 6 | `ref_6_confetti.jpg` | expansive pure white snowfield with far snowy mountains & timber huts, subject relaxed in lower third leaving huge clean snow canvas | big centred slender crayon text in empty snow; pastel fuzzy dots, 2 crayon snowflakes, 1 small yellow star | crayon + fluffy dots | blue text, pastel confetti |
| 7 | `ref_7_poem.jpg` | dreamy high-key pastel snowy plain with huge luminous white sky filling upper 55–60% above small subject(s) | stacked pink fluffy words in sky with asterisks/dots; wavy white 5-line staff with coloured notes; two blue crayon Christmas trees in bottom corners | fluffy pink, sketch staff, crayon trees | pink, blue, green, yellow; dreamy pastel grade |
| 8 | `ref_8_starry.jpg` | alpine snowfield, ranch fences & snow-dusted mountains under pale winter twilight sky | soft yellow glowing stars over mountains/sky; thin white script notes with pen curls near each person | glow stars, thin sketch script | pale yellow + white |

## Rules of thumb

- **Triage first (Track A vs. Track B):** never slap cheap-looking doodles onto an ID photo, tight
  headshot, or formal office shot — route those to Track B (two-step winter photoshoot + doodle).
- **Solo full-body / legs-visible priority:** for full-body solo photos and legs-visible half-body
  solo photos, prioritize `rings` and `human_tree` first.
- **One photo = ONE single look.** Never stack two looks together (e.g. no `mitten` + `snowfall`, no
  `rings` + `confetti`) unless the user explicitly asks to combine them.
- **Quality beats forced variety:** in multi-photo batches, avoid repeats whenever genuinely fitting
  templates exist, but NEVER force an ill-fitting look (like `mitten` or `poem` on an indoor
  portrait) just to avoid repeating a template.
- **One frame or one wrap at most** (`rings` / `human_tree` / `mitten`), and `mitten` only when the
  full subject has generous room around all 4 sides. For atmospheric close-up half-body portraits,
  stick to `snowfall`, `confetti`, `starry`, or `rings` (only when visible torso + clear left/right
  breathing space exist).
- **Text is short** and handwritten: 1 phrase or a vertical stack of single words. Never more than
  one text block per photo, except `starry` (one tiny block per person).
- **Scale:** small marks ≈ 1.5–3% of the short side, stars/snowflakes 3–10%, frames span the
  subjects.
- **Density:** keep it sparse — match the matching reference image, leaving **70–85% of the photo
  clean**.
- **Closed element whitelist (never improvise):** only use the 10 template-native elements from the
  8 templates (`house` is removed), plus at most 1–2 of the 4 allowed core Christmas extras
  (`santa_hat`, `gift`, `candy_cane`, `snowman`) when explicitly requested. Never put a Santa hat on
  top of `mitten` or `human_tree`.
- **Shaky hand-drawn lettering:** letters should show natural hand tremor (slightly curved stems,
  gently bouncing baselines, uneven heights), never ruler-straight printed typography.
- **Colour grade** only nudges the mood: `film` (cool fade), `soft` (light fade), `dreamy`
  (pink-blue pastel + bloom), `icy` (blue flash snow). Use `none` when the photo already looks
  right.
