# Image-model painting + adaptive dual-track workflow (Track A & Track B)

This skill uses a **photo-first, runtime-adaptive two-track workflow** anchored on the 7 reference
photographs in `assets/style-refs/`:

- **Track A (Direct Doodle Overlay):** for natural lifestyle, travel, street, snow, café, couple, or
  pet photos — paint **one** matching doodle template directly onto the user's photo (prioritizing
  `rings` and `human_tree` on full-body or legs-visible half-body solo shots).
- **Track B (Reference-Matched Winter Atmospheric Photoshoot + Doodle):** for photos unsuitable for
  direct overlay (ID/passport photos, tight headshots/大头照, formal studio/office shots, or scenes
  that cannot naturally carry a winter Christmas vibe) — generates a 35mm snowy film photoshoot
  preserving the user's exact face/identity with matching hand-drawn doodles.

## Runtime Auto-Adaptation (choose automatically based on your environment!)

| Runtime environment | Multi-photo batching (`N > 1`) | Track B mode | Post-processing |
|---|---|---|---|
| **Hosted / Interactive-Confirmation / No-Python** *(e.g. mobile/web AI creation apps with per-call credit confirmation like Seedream 5.0 Flash)* | **ALWAYS pack all `N` photos (Track A + Track B mixed) into ONE single native multi-image / batch tool call** (`tasks[]` / `prompts[]` / `count=N` / group generation) → 1 confirmation card outputs `N` separate standalone images! | **One-Step Direct (一步直出):** generate snowy film photoshoot + single doodle template in 1 pass (saves 50% credits & avoids leaking intermediate base photos in chat) | Skip `restore_original.py` when no local Python/shell exists; rely on strict original-preservation prompt for Track A |
| **Local Shell + Python** *(local CLI/IDE agent with `scripts/restore_original.py` & no confirmation card)* | Use 1 native batch call if supported; otherwise fire **parallel waves** (never sequential 1-by-1) | **Two-Step (两步法):** Step B1 clean photoshoot base (`/tmp/wdc_base_*.png`) → Step B2 doodle edit (`/tmp/wdc_edit_*.png`) | Run `scripts/restore_original.py` against `PHOTO` (Track A) or `/tmp/wdc_base_*.png` (Track B Step B2) to lock faces & non-doodle pixels pixel-exact |

---

## Native Single-Call Multi-Image Batch Execution (PREFERRED whenever `N > 1`!)

When the user uploads `N > 1` photos (or requests `N > 1` outputs from 1 photo) AND the image tool
supports generating multiple independent images in **ONE single tool call**:

### Case 1: The tool accepts a structured array (`tasks[]` / `prompts[]` / `requests[]`)
- Submit **all `N` tasks inside ONE single tool call** — each item carries its own input photo,
  matching `assets/style-refs/ref_*.jpg`, and filled Track A or Track B prompt.

### Case 2: The tool uses native group/multi-image generation (`count=N` / `num_images=N` / Seedream 组图模式)
- Pass **ONE single tool call** with `count = N` (or the tool's equivalent multi-image count
  parameter), attach the user's `N` input photos (plus the key `assets/style-refs/` style references
  if supported), and use the prompt template below so every output image is a **separate standalone
  full-frame photo** mapped 1-to-1 to its input photo:

```
Generate {N} SEPARATE, INDEPENDENT full-frame photographs — one standalone output image for each
assignment below. CRITICAL: Output {N} individual standalone photos (NEVER merge them into a 2x2
collage, grid, split-screen, or contact sheet).

Shared doodle visual language across all {N} outputs (matching the reference style):
naive, childlike phone sticker-app winter/Christmas doodles with soft fluffy crayon / cotton marker /
hazy glow strokes, generous untouched space (keep 70-85% of every photo completely clean), and
delicate tall-slender shaky handwritten lettering. STRICTLY FORBIDDEN across all outputs: cartoon
characters, emojis, glossy 3D stickers, sharp blinding lens-flare starbursts, or any unlisted
objects.

- Output Image 1 (based on User Photo 1 — {TRACK_A_OR_B_1}, template `{LOOK_1}`):
  {FILLED_SINGLE_IMAGE_SPEC_1}
- Output Image 2 (based on User Photo 2 — {TRACK_A_OR_B_2}, template `{LOOK_2}`):
  {FILLED_SINGLE_IMAGE_SPEC_2}
...
- Output Image {N} (based on User Photo {N} — {TRACK_A_OR_B_N}, template `{LOOK_N}`):
  {FILLED_SINGLE_IMAGE_SPEC_N}
```

*(Where each `{FILLED_SINGLE_IMAGE_SPEC_k}` concisely specifies:
- For **Track A:** "Keep User Photo k pixel-faithful (same face, expression, clothes, props, lighting, background, framing). Only ADD `{DOODLES_k}` + `{TEXT_RULE_k}`. Do not cover face or props."
- For **Track B (One-Step):** "Preserve the EXACT face/identity of the person in User Photo k, relaxed into a natural candid winter smile. Create a candid 35mm winter film travel photograph — `{WARDROBE_k}`, `{SCENE_BLUEPRINT_k}` — and overlay ONLY `{DOODLES_k}` + `{TEXT_RULE_k}` in naive fluffy crayon/marker sticker-app texture (70-85% clean photo).")*

---

## Track B — One-Step Prompt Template (Hosted / Interactive-Confirmation / No-Python Mode)

Use this **One-Step** template for Track B photos whenever running in a hosted/interactive-confirmation
or no-Python environment (so Track B takes only **1 call**, works seamlessly inside a single-call
multi-image batch, and never exposes intermediate base photos).
Pass **Image 1 = user's original photo** (identity reference) and **Image 2 = chosen
`assets/style-refs/ref_*.jpg`** (35mm winter film photography + doodle brush texture reference).

```
Create a candid, authentic 35mm winter film travel photograph starring the EXACT person(s) from the
first image, finished with restrained hand-drawn winter/Christmas doodles strictly matching the
second (reference) image's photography tone AND doodle brush texture.

1. Identity preservation (CRITICAL):
- Faithfully preserve the exact facial features, face shape, eyes, nose, lips, skin texture, age,
  gender, glasses (if worn), and natural hair color/character of the person(s) in the first image so
  they are unmistakably the same real person — NEVER turn them into a generic airbrushed AI model.
- Gently relax any stiff ID/studio expression into a warm, natural candid winter smile.

2. 35mm winter film photography layer (match the second image's film mood ONLY — never copy its people):
- Authentic Japanese/Nordic 35mm candid winter travel film aesthetic: natural overcast snow light or
  nostalgic retro flash mood, subtle organic film grain, softly lifted faded shadows, muted clean
  snowy palette, genuine lived-in realism (NEVER glossy studio retouching, NEVER HDR, NEVER gaudy
  red-and-green mall Christmas studio props).
- Wardrobe: {WARDROBE}.
- Scene, framing, and pose: {SCENE_BLUEPRINT}.

3. Restrained hand-drawn doodle layer (strictly match the second image's naive phone sticker-app
   brush texture, weight, and sparse restraint — keep 70-85% of the photo completely clean!):
- Doodles to add: {DOODLES}.
- {TEXT_RULE}
- Do not cover any face. STRICTLY FORBIDDEN: do NOT add any unlisted objects, cartoon characters,
  emojis, glossy 3D stickers, sharp blinding lens-flare starbursts, or extra decorations not
  explicitly listed above.
```

---

## Track B — Two-Step Prompt Template (Local Shell + Python Mode with `restore_original.py`)

Use this **Two-Step** workflow ONLY when local Python/shell is available and there is no per-call
user confirmation card:
- **Step B1:** generate `/tmp/wdc_base_<name>.png` (clean doodle-free 35mm winter photoshoot).
- **Step B2:** run the **Track A Doodle-Painting Prompt** on `/tmp/wdc_base_<name>.png` →
  `/tmp/wdc_edit_<name>.png` → `python3 <skill>/scripts/restore_original.py /tmp/wdc_base_<name>.png /tmp/wdc_edit_<name>.png -o OUT.png` (locks the photoshoot base & face pixel-exact!).

### Step B1 Prompt (Clean Photoshoot Base — NO doodles/text yet!)

```
Create a candid, authentic 35mm winter film travel photograph starring the EXACT person(s) from the
first image.

Identity preservation (CRITICAL):
- Faithfully preserve the exact facial features, face shape, eyes, nose, lips, skin texture, age,
  gender, glasses (if worn), and natural hair color/character of the person(s) in the first image so
  they are unmistakably the same real person — NEVER turn them into a generic airbrushed AI model.
- Gently relax any stiff ID/studio expression into a warm, natural, effortless candid winter smile
  or relaxed joyful expression.

Photographic style & atmosphere (match the second image's photography ONLY):
- Match the candid Japanese/Nordic 35mm winter film aesthetic of the second image: natural overcast
  snow light or retro flash mood, subtle organic 35mm film grain, gently lifted soft shadows, muted
  clean snowy palette, genuine candid lived-in realism (NEVER glossy studio retouching, NEVER HDR,
  NEVER cheesy red-and-green mall Christmas studio props).
- Wardrobe: {WARDROBE}.
- Scene, framing, and pose: {SCENE_BLUEPRINT}.

CRITICAL EXCLUSIONS:
- Copy ONLY the photographic mood, colour grade, winter snow atmosphere, and spatial breathing room
  from the second image — NEVER copy the people from the second image.
- Output a 100% CLEAN, UNEDITED photograph: DO NOT draw ANY hand-drawn doodles, crayon rings, stars,
  snowflakes, hearts, music notes, stickers, borders, frames, or text anywhere on the image.
```

---

## Adaptive `{WARDROBE}` & `{SCENE_BLUEPRINT}` Library (used by both 1-Step and 2-Step Track B)

### Adaptive `{WARDROBE}` guidance (customize naturally to Image 1's person)

- **Default effortless solo winter styling (female / soft style):** cozy cream or oat-white long
  puffer coat (or shearling winter jacket), soft knit beanie with pom-pom or natural windswept hair
  with a warm plaid wool scarf, knit mittens, wool skirt or light winter trousers and snow boots
  (subtle winter holiday warmth without looking like a costume).
- **Default effortless solo winter styling (male / neutral style):** charcoal or matte-black long
  down parka (or oatmeal wool coat), knit beanie or faux-fur earflap trapper hat (or natural
  hairstyle with a soft knit scarf), warm dark winter trousers and sturdy snow boots.
- **Couple / two people:** complementary cream/oat-white and charcoal/navy winter coats echoing the
  effortless tonal contrast in `assets/style-refs/`, cozy beanies/scarves, winter boots.
- *(Tip: if the person's distinctive hairstyle is a major part of their recognizability, keep their
  hair clearly visible — either hatless with a cozy scarf, or framing the face naturally beneath a
  loose beanie.)*

### Track B Scene Blueprints (`{SCENE_BLUEPRINT}`, matched 1-to-1 with the 8 templates)

| template | reference image | `{SCENE_BLUEPRINT}` |
|---|---|---|
| `rings` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **Snowy pine riverbank full-body candid (4:5 or 1:1):** standing naturally upright in powdery snow along a quiet winter river bordered by tall frost-dusted pine and spruce trees; soft overcast winter daylight with gentle faded 35mm film tone; full-body or knees-down portrait centered slightly left-of-center, body naturally angled with a warm candid smile and hands casually tucked in pockets or holding scarf; **generous uncluttered snow and riverbank breathing room on BOTH left and right sides of the body** (and clean open white snow in the lower-right area for handwritten text). |
| `human_tree` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **Snowy evergreen clearing upright full-body (4:5):** standing tall upright in fluffy snow along a peaceful winter evergreen forest path with frosted pine trees softly receding behind (subtle natural Christmas-forest serenity); natural crisp winter film daylight; full-body candid portrait centered cleanly, arms relaxed or playfully slightly out with a joyful smile; **generous clean pale sky / bright snowy headroom above the head (`top 22–28%` of frame open)** and **wide uncluttered breathing room on BOTH left and right sides** from shoulders down to snow boots so conical wrap loops and a star topper sit cleanly. |
| `snowfall` | `assets/style-refs/ref_5_snowfall.jpg` | **Blue-hour first-snow flash candid (4:5 or 1:1):** outdoors on a snowy winter twilight evening shot with nostalgic direct on-camera 35mm film flash; dreamy icy-blue winter twilight grade with fine natural falling snow dust in the air; candid medium or 3/4-body portrait in fluffy winter coat and knit hat/scarf, smiling warmly toward camera or looking back playfully over the shoulder; open dreamy snowy blue background with clean uncluttered lower-left and upper-corner space and face clearly lit. |
| `notes` | `assets/style-refs/ref_4_notes.jpg` | **Joyful snow-toss on wide snowy meadow (1:1 or 4:5):** vast open snowy meadow with distant snow-covered mountains and small snow-roofed timber cabins along the far horizon under a soft bright overcast winter sky; full-body candid sitting or standing happily in deep fluffy snow, **raising both hands joyfully and tossing a light spray of powdery snow upward into the wide empty sky**, head tilted up smiling; generous open pale sky directly above the raised hands and clean flat white snow along the bottom edge. |
| `confetti` | `assets/style-refs/ref_6_confetti.jpg` | **Minimalist snowy-field leisure canvas (1:1 or 4:5):** expansive untouched white snowfield with distant snowy mountain peaks and tiny snow-dusted wooden cottages far along the horizon, soft airy pastel 35mm film fade; playful relaxed full-body pose sitting or lying back peacefully in the snow in the **lower third** of the frame, smiling naturally; leaving a **large, serene, completely empty expanse of clean white snow across the center and middle-upper frame** as breathing space. |
| `mitten` | `assets/style-refs/ref_2_mitten.jpg` | **Wide cozy snow-valley full-body (1:1 or 4:5):** wide tranquil snow-covered valley with soft distant snow-dusted mountains under a pale muted winter sky, soft dreamy faded film tone; small-to-medium full-body candid figure(s) standing playfully in the **lower-center snow** (smiling back at camera, warming hands, or stepping lightly in snow) with **abundant uncluttered white snow and pale sky surrounding them on ALL 4 sides** (top, left, right, and below feet). |
| `poem` | `assets/style-refs/ref_7_poem.jpg` | **Dreamy high-key pastel winter sky (4:5 or 1:1):** luminous dreamy pastel snowy plain with distant cool blue-tinted mountain ridges sitting low along the middle-lower horizon and a **vast, bright, milky-white uncluttered winter sky filling the upper 55–60% of the frame**; small full-body figure(s) standing peacefully in the lower-center snow facing softly toward the light or each other; clean minimalist white snow in both bottom corners. |
| `starry` | `assets/style-refs/ref_8_starry.jpg` | **Alpine twilight snowfield horizon (1:1 or 4:5):** expansive alpine snowfield with subtle wooden ranch fences and dramatic snow-dusted mountains under a soft pale-cool winter twilight sky; candid medium-full upright figure standing naturally in the snowy foreground (arms stretched joyfully open to the winter air or gazing calmly with a soft smile), leaving **wide open mountain-and-sky space across the upper 45% of the frame** and clean snow on either side of the body. |

---

## Track A (and Track B Step B2) Doodle-Painting Prompt Template

Pass **Image 1 = `PHOTO` (Track A) OR `/tmp/wdc_base_<name>.png` (Track B Step B2)** and
**Image 2 = single matching `assets/style-refs/ref_*.jpg`**.

```
Edit the first image. Keep the photograph exactly as it is: same framing, same people, same faces,
expressions, clothes, props, colours, lighting and background. Do not redraw, retouch, restyle,
recolour, crop or resize anything.

Only ADD hand-drawn doodles on top, strictly matching the brush texture, weight, and sparse restraint
of the second (reference) image: naive, childlike phone sticker-app doodles with soft fluffy crayon /
marker strokes and generous untouched space (keep 70-85% of the photo completely clean). Copy ONLY
the doodle style from the reference image, never its people, objects, or scenery.

Doodles to add: {DOODLES}.
{TEXT_RULE}
Do not cover any face or key prop. STRICTLY FORBIDDEN: do NOT add any unlisted objects, cartoon
characters, emojis, glossy 3D stickers, sharp blinding lens-flare starbursts, or extra decorations
not explicitly listed above.
Keep the exact aspect ratio and framing of the first image.
```

`{TEXT_RULE}`:
- **English handwritten text (match the reference handwriting!):**
  ```
  Handwrite "{TEXT}" in {COLOUR} {BRUSH} in the empty {AREA}. Closely match the EXACT tall, slender,
  delicate handwritten lettering style of the reference image (tall thin upright stems on H/f/k/l/b,
  small cute round lowercase bowls, airy loose spacing, thin feathery crayon stroke, gentle organic
  finger-drawn tremor and slightly uneven baseline) — charming and effortless like ref_3_rings and
  ref_6_confetti, NEVER thick clunky comic font, NEVER distorted/messy, and NEVER rigid printed type.
  ```
- **Short Chinese text (in hosted/no-Python mode):**
  ```
  Handwrite "{TEXT}" in soft shaky {COLOUR} chalk/crayon handwriting in the empty {AREA}, slightly
  naive and uneven like ref_4_notes / ref_5_snowfall — NEVER printed computer fonts.
  ```
- **No text** (when stamping Chinese / extra-wobbly text afterwards with `make_doodle.py` in local
  Python mode):
  `No text or letters.`

---

## The 8 fixed doodle templates (pick ONE row — `rings` & `human_tree` preferred for full-body / legs-visible solo shots!)

| template | reference image | `{DOODLES}` |
|---|---|---|
| `rings` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **signature colourful fluffy rings (match ref_3_rings closely!):** 5–6 confident, smooth, hand-drawn fuzzy wool/crayon orbits in dusty pink, grass green, magenta pink, butter yellow, sky blue and white wrapping cleanly all the way around the subject(s) from chest down to legs/feet — every loop completes smooth rounded U-turns on BOTH the left and right sides (never broken wavy noodles or squiggly lines), with subtle hand-drawn imperfection (slightly varied gentle slant of ~2–6° mostly tilting slightly up-right, tiny natural left/right asymmetry so no two loops look cloned), thin airy semi-transparent furry line with a soft coloured outer glow, crisp 3D wrap occlusion (back arc fades behind the body, front arc sweeps smoothly across the front), plus 3 crisp fluffy white snowflakes with tiny dot accents perched on the loops |
| `human_tree` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **signature "human Christmas tree" (same fuzzy glowing loop texture as ref_3_rings):** 5–6 confident, smooth, hand-drawn fuzzy crayon orbits in grass green, soft pink, butter yellow, sky blue and white wrapping cleanly around the subject(s) from shoulders down to legs/feet — each loop completes smooth rounded U-turns on both left and right sides (never wiggly noodles) with subtle ~2–6° casual tilt and slight left/right asymmetry, overall tapering narrower near the shoulders and wider toward the feet in a playful conical Christmas-tree silhouette, crisp 3D wrap occlusion (back arc hidden behind the body, front arc sweeping smoothly across the front), **one soft glowing pale-yellow hand-drawn fuzzy star floating lightly above the head** as a tree topper, plus 2–3 crisp fluffy white snowflakes and 3–4 tiny soft red/yellow fuzzy dots perched along the loops |
| `mitten` | `assets/style-refs/ref_2_mitten.jpg` | a giant soft cloudy-white fluffy outline of a mitten framing the subject(s) with a blue knitted cuff at the bottom edge, 5–6 soft airbrushed blue polka dots and 4–5 small white fuzzy dots inside the empty space of the mitten (not on the people's clothes), one blue fluffy snowflake, and one sketchy white heart outline in an empty upper corner |
| `notes` | `assets/style-refs/ref_4_notes.jpg` | a loose upward trail of 7–9 small glowing white hand-drawn music notes rising from {HAND/MOUTH} into the empty upper space, plus 3 tiny blue crayon asterisks near the bottom |
| `snowfall` | `assets/style-refs/ref_5_snowfall.jpg` | **dreamy flash-snow bokeh (match ref_5_snowfall closely!):** varied-size soft out-of-focus translucent white circular bokeh snow discs drifting naturally across the frame (a delicate mix of 5–8 larger dreamy blurred round snow orbs, medium soft white circles, and fine snow dust, keeping the face 100% clear), 2–3 very soft matte hazy pale-blue-white 6-pointed hand-drawn stars gently glowing in the upper/side empty space (**soft blurry pastel matte texture like ref_5_snowfall, NEVER sharp blinding lens-flare starbursts or metallic spikes**), plus one tiny hand-drawn snowflake doodle and one tiny soft yellow ring tucked right beside the chalk title |
| `confetti` | `assets/style-refs/ref_6_confetti.jpg` | 6–8 tiny soft pastel fuzzy dots (pink, green, yellow, blue) lightly scattered in empty areas, 2 small crayon snowflakes (green and blue), and 1 small fuzzy pale-yellow star |
| `poem` | `assets/style-refs/ref_7_poem.jpg` | stacked pink fluffy hand-lettered single words (playful mixed case like `WinTer / SNow / LOVE`) in the open sky surrounded by a few tiny pink asterisks and dots, a delicate wavy white five-line music staff flowing gently away from the subject(s) with one green note and one blue treble clef, and two small blue crayon Christmas trees in the bottom corners |
| `starry` | `assets/style-refs/ref_8_starry.jpg` | 6–8 soft glowing pale-yellow five-pointed stars scattered in the upper empty space, plus delicate thin white pen curls and a few tiny white pin-prick stars near the subject(s) |

---

## Closed Christmas extras whitelist (ONLY 4 allowed; omit by default!)

Only append **at most 1–2** of these 4 motifs when the user asks for extra Christmas elements (all
drawn in the exact same naive fluffy-crayon / cotton-marker brush, never glossy or 3D):

1. **Santa hat (`santa_hat`)** *(only on a front/side head; NEVER combined with `mitten` or `human_tree`)*:
   `one naive fluffy red-and-white crayon Santa hat sitting lightly on the person's head (not covering the eyes)`
2. **Gift box (`gift`)**:
   `one small wobbly crayon gift box with a loose yellow ribbon bow in an empty corner`
3. **Candy cane (`candy_cane`)**:
   `one small hand-drawn white-and-red striped fluffy crayon candy cane in an empty corner`
4. **Snowman (`snowman`)**:
   `one tiny naive white marker/cotton snowman with an orange carrot nose and tiny red crayon scarf in an empty lower corner`

*(Note: Christmas trees `tree`, snowflakes `snowflake`, and stars `star` are already part of the 8 reference templates.)*
**Do NOT invent or add any element outside the 8 templates + these 4 items.**

---

## Local Python Restoration Reference (Local Shell Mode ONLY)

```bash
# Track A: base is user's original PHOTO
python3 <skill>/scripts/restore_original.py PHOTO /tmp/wdc_edit_<name>.png -o OUT.png \
    [--subjects "x0,y0,x1,y1;..."]

# Track B: base is the Step B1 clean photoshoot /tmp/wdc_base_<name>.png (NEVER the raw ID photo!)
python3 <skill>/scripts/restore_original.py /tmp/wdc_base_<name>.png /tmp/wdc_edit_<name>.png -o OUT.png \
    [--subjects "x0,y0,x1,y1;..."]
```

- `restore_original.py` writes **ONLY** `OUT.png` to `-o`; diagnostic `check.jpg` and `mask.png` go
  to `/tmp/winter_doodle_debug/`.
- Faint white stroke on snow/sky missed → `--keep "x0,y0,x1,y1"` or `--hi 18 --lo 8`.
- Unwanted model shift leaked through → `--drop "x0,y0,x1,y1"`.
- Weak alignment (`ecc < 0.8`), changed aspect ratio, or `> 35%` kept pixels → regenerate the doodle
  edit once or fall back to `scripts/make_doodle.py`.
