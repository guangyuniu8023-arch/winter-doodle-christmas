# Image-model painting + dual-track workflow (Track A & Track B)

This skill uses a **photo-first two-track workflow** anchored on the 7 reference photographs in
`assets/style-refs/`:

- **Track A (Direct Doodle Overlay):** for natural lifestyle, travel, street, snow, café, couple, or
  pet photos — paint **one** matching doodle template directly onto the user's photo, then run
  `scripts/restore_original.py` to restore every non-doodle pixel and all faces back to `PHOTO`.
- **Track B (Two-Step Atmospheric Photoshoot + Doodle):** for photos unsuitable for direct overlay
  (ID/passport photos, tight headshots/大头照, formal studio/office shots, or scenes that cannot
  naturally carry a winter Christmas mood):
  1. **Step B1:** generate a **clean, doodle-free 35mm winter/Christmas atmospheric film photoshoot**
     preserving the user's exact face/identity, styled and framed to match the chosen reference in
     `assets/style-refs/` (`/tmp/wdc_base_<name>.png`).
  2. **Step B2:** run the exact Track A doodle-painting pass on `/tmp/wdc_base_<name>.png`, then run
     `scripts/restore_original.py /tmp/wdc_base_<name>.png /tmp/wdc_edit_<name>.png -o OUT.png` to
     lock the clean photoshoot base & face pixel-exact while preserving the crisp naive doodle
     strokes.

---

## Step-by-step execution (supports single photo & batch-parallel multi-photo)

> **Multi-photo batch-parallel rule (`N > 1`):** Do **NOT** run photos one-by-one sequentially, and
> do **NOT** pack multiple photos into a single grid/collage generation call. Run each stage below
> **in parallel across the entire batch**:
> - **Wave 0:** inspect all `N` photos in parallel and finalize the full Track A / Track B + template + text table.
> - **Wave 1 (Track B only):** fire ALL Track B Step B1 clean-photoshoot calls in parallel in one turn → inspect all `/tmp/wdc_base_*.png` in parallel.
> - **Wave 2 (all `N` photos):** fire ALL Track A doodle edits + ALL Track B Step B2 doodle edits in parallel in one turn.
> - **Wave 3:** batch-run `restore_original.py` for all `N` outputs in one shell call → inspect all `check.jpg` files in parallel → deliver all `N` final `OUT.png` files together.

1. **Inspect & triage ALL input photos first (before calling any image tool):**
   - Classify each photo as **Track A** or **Track B** (see Step 1 Triage Gate in `SKILL.md`).
   - Assign **1 template** per photo:
     - Full-body or legs-visible half-body solo photos (Track A) and Track B solo photoshoots
       **prioritize `rings` and `human_tree`**.
     - For multi-photo batches, aim for distinct templates & distinct texts **without ever forcing
       an ill-fitting template** ("效果好优先于凑不重样"). Every photo gets fresh, scene-matched
       handwritten text.
2. **If Track B → Run Step B1 first (clean photoshoot base; parallel across all Track B photos in a batch):**
   - Pass **Image 1 = user's original photo** (identity reference) and **Image 2 = chosen
     `assets/style-refs/ref_*.jpg`** (35mm film tone, snow atmosphere, and framing guide ONLY — NO
     doodles/text yet!).
   - Use the **Track B — Step B1 Prompt Template** + matching **Scene Blueprint** below.
   - Save to `/tmp/wdc_base_<name>.png` (NEVER deliver to user).
   - Open `/tmp/wdc_base_<name>.png` internally to verify: authentic resemblance to the user,
     natural 35mm film texture (not plastic AI CGI), zero stray doodles/text, and generous breathing
     room for the chosen template. If face identity drifted or framing is awkward, regenerate Step
     B1 **once** before moving to Step B2.
3. **Paint doodles ONCE per photo (Track A, or Track B Step B2; fire ALL `N` calls in parallel for multi-photo batches):**
   - Pass:
     - **Image 1:** `PHOTO` (Track A) **OR** `/tmp/wdc_base_<name>.png` (Track B Step B2),
     - **Image 2:** the single matching reference image from `assets/style-refs/` (doodle brush
       texture, restraint, and handwriting reference ONLY),
     - the filled **Doodle-Painting Prompt Template** below, customized with exact locations of
       empty space, pose/hands, and props to avoid in Image 1.
   - Save raw edit to `/tmp/wdc_edit_<name>.png` (NEVER in the final deliverable folder).
4. **Restore the base photo everywhere outside the doodles:**
   ```bash
   # Track A: base is user's original PHOTO
   python3 <skill>/scripts/restore_original.py PHOTO /tmp/wdc_edit_<name>.png -o OUT.png \
       [--subjects "x0,y0,x1,y1;..."]

   # Track B: base is the Step B1 clean photoshoot /tmp/wdc_base_<name>.png (NEVER the raw ID photo!)
   python3 <skill>/scripts/restore_original.py /tmp/wdc_base_<name>.png /tmp/wdc_edit_<name>.png -o OUT.png \
       [--subjects "x0,y0,x1,y1;..."]
   ```
   - `restore_original.py` writes **ONLY** `OUT.png` to `-o`; diagnostic `check.jpg` and `mask.png`
     are written to `/tmp/winter_doodle_debug/` (printed in JSON).
   - Open `/tmp/winter_doodle_debug/...check.jpg` internally to verify, and **deliver ONLY `OUT.png`**
     to the user.
5. **Fix-ups if needed:**
   - Faint white doodle on bright snow/sky got dropped → add `--keep "x0,y0,x1,y1"` over that box,
     or lower `--hi 18 --lo 8`.
   - Minor model nudge on clothes/background leaked through → add `--drop "x0,y0,x1,y1"`.
   - Faces are always restored pixel-exact from the base photo (`PHOTO` in Track A, `wdc_base` in
     Track B); pass `--allow-face-edits` only if a doodle intentionally touches a face (rare).
   - Warnings about weak alignment (`ecc < 0.8`), changed aspect ratio, or `> 35%` kept pixels mean
     the doodle pass re-framed or repainted the scene → regenerate the doodle pass **once** with a
     stricter prompt, or fall back to `scripts/make_doodle.py`.
6. **Chinese text & extra-shaky handwriting:** if the text is in Chinese (or if English letters look
   too printed), ask the doodle pass for `No text or letters.` and stamp the text onto `OUT.png`
   afterwards using `scripts/make_doodle.py` (elastic hand-tremor warp + monoline brush).

---

## Track B — Step B1 Prompt Template (Clean 35mm Winter/Christmas Atmospheric Photoshoot)

Use ONLY for **Track B** photos (ID/passport photos, tight headshots, formal/incompatible scenes).
Pass **Image 1 = user's original photo** and **Image 2 = chosen `assets/style-refs/ref_*.jpg`**.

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
  hair clearly visible — either hatless with a cozy scarf, or with their hair framing the face
  naturally beneath a loose beanie.)*

### Track B Scene Blueprints (`{SCENE_BLUEPRINT}`, matched 1-to-1 with the 8 templates)

Pick the row matching your assigned template so Step B1 builds the **exact framing & breathing room**
that makes Step B2 doodles look effortless:

| template | reference image | `{SCENE_BLUEPRINT}` (clean photo ONLY — no doodles yet!) |
|---|---|---|
| `rings` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **Snowy pine riverbank full-body candid (4:5 or 1:1):** standing naturally upright in powdery snow along a quiet winter river bordered by tall frost-dusted pine and spruce trees; soft overcast winter daylight with gentle faded 35mm film tone; full-body or knees-down portrait centered slightly left-of-center, body naturally angled with a warm candid smile and hands casually tucked in pockets or holding scarf; **generous uncluttered snow and riverbank breathing room on BOTH left and right sides of the body** (and clean open white snow in the lower-right area for future handwritten text). |
| `human_tree` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **Snowy evergreen clearing upright full-body (4:5):** standing tall upright in fluffy snow along a peaceful winter evergreen forest path with frosted pine trees and soft snowy pines softly receding behind (subtle natural Christmas-forest serenity); natural crisp winter film daylight; full-body candid portrait centered cleanly, arms relaxed or playfully slightly out with a joyful smile; **generous clean pale sky / bright snowy headroom above the head (`top 22–28%` of frame open)** and **wide uncluttered breathing room on BOTH left and right sides** from shoulders down to snow boots so conical wrap loops and a star topper will sit cleanly. |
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
characters, emojis, glossy 3D stickers, or extra decorations not explicitly listed above.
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
- **No text** (when stamping Chinese / extra-wobbly text afterwards with `make_doodle.py`):
  `No text or letters.`

---

## The 8 fixed doodle templates (pick ONE row — `rings` & `human_tree` preferred for full-body / legs-visible solo shots!)

| template | reference image | `{DOODLES}` |
|---|---|---|
| `rings` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **signature colourful fluffy rings (match ref_3_rings closely!):** 5–6 confident, smooth, hand-drawn fuzzy wool/crayon orbits in dusty pink, grass green, magenta pink, butter yellow, sky blue and white wrapping cleanly all the way around the subject(s) from chest down to legs/feet — every loop completes smooth rounded U-turns on BOTH the left and right sides (never broken wavy noodles or squiggly lines), with subtle hand-drawn imperfection (slightly varied gentle slant of ~2–6° mostly tilting slightly up-right, tiny natural left/right asymmetry so no two loops look cloned), thin airy semi-transparent furry line with a soft coloured outer glow, crisp 3D wrap occlusion (back arc fades behind the body, front arc sweeps smoothly across the front), plus 3 crisp fluffy white snowflakes with tiny dot accents perched on the loops |
| `human_tree` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **signature "human Christmas tree" (same fuzzy glowing loop texture as ref_3_rings):** 5–6 confident, smooth, hand-drawn fuzzy crayon orbits in grass green, soft pink, butter yellow, sky blue and white wrapping cleanly around the subject(s) from shoulders down to legs/feet — each loop completes smooth rounded U-turns on both left and right sides (never wiggly noodles) with subtle ~2–6° casual tilt and slight left/right asymmetry, overall tapering narrower near the shoulders and wider toward the feet in a playful conical Christmas-tree silhouette, crisp 3D wrap occlusion (back arc hidden behind the body, front arc sweeping smoothly across the front), **one soft glowing pale-yellow hand-drawn fuzzy star floating lightly above the head** as a tree topper, plus 2–3 crisp fluffy white snowflakes and 3–4 tiny soft red/yellow fuzzy dots perched along the loops |
| `mitten` | `assets/style-refs/ref_2_mitten.jpg` | a giant soft cloudy-white fluffy outline of a mitten framing the subject(s) with a blue knitted cuff at the bottom edge, 5–6 soft airbrushed blue polka dots and 4–5 small white fuzzy dots inside the empty space of the mitten (not on the people's clothes), one blue fluffy snowflake, and one sketchy white heart outline in an empty upper corner |
| `notes` | `assets/style-refs/ref_4_notes.jpg` | a loose upward trail of 7–9 small glowing white hand-drawn music notes rising from {HAND/MOUTH} into the empty upper space, plus 3 tiny blue crayon asterisks near the bottom |
| `snowfall` | `assets/style-refs/ref_5_snowfall.jpg` | soft out-of-focus white bokeh snowflakes of varied sizes drifting gently across the frame (keeping the face completely clear), 2–3 pale glowing six-pointed stars in the upper corners, plus one tiny snowflake doodle and a tiny yellow circle next to the title |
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
