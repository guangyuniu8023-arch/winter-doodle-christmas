---
name: winter-doodle-christmas
description: >-
  Create restrained, hand-drawn winter / Christmas doodle photos in the exact cohesive
  "fluffy crayon + soft marker" sticker-app aesthetic of the reference photos (毛绒笔/棉花笔/蜡笔/
  柔光). Always inspects and triages EVERY input photo first into two tracks:
  (Track A — Direct Doodle Overlay) for natural lifestyle/travel/winter/portrait photos, prioritizing
  coloured fluffy rings (`rings`) and human Christmas tree (`human_tree`) for full-body or
  legs-visible half-body solo photos, then restoring every non-doodle pixel and all faces via
  scripts/restore_original.py;
  (Track B — Two-Step Atmospheric Photoshoot + Doodle) for photos unsuitable for direct overlay
  (ID/passport photos, tight headshots/大头照, formal studio/office shots, or scenes that cannot
  naturally carry a winter Christmas vibe), first generating a clean reference-matched 35mm snowy
  film photoshoot preserving the user's exact face/identity, then overlaying a single matching doodle
  template and restoring the clean photoshoot base & face via scripts/restore_original.py.
  Preserves strict 1-to-1 output count (1 photo -> 1 output; N photos -> N outputs) with
  quality-first variety across multi-photo batches. Use for requests like 「给照片加圣诞涂鸦」,
  「加和参考图一样的笔触和圣诞小元素」, 「冬日手绘涂鸦」, 「证件照/大头照做圣诞涂鸦写真」,
  "add Christmas doodles to my photo".
license: "MIT"
---

# Winter Doodle Christmas

Turns uploaded photo(s) into cohesive, restrained hand-doodled winter/Christmas works matching the
exact visual language of [assets/style-refs/](assets/style-refs/) — both the **35mm snowy film
atmosphere** and the **naive fluffy-crayon / cotton-marker / soft-glow doodles**.

## Hard rules (read first — never violate)

1. **STRICT 1-TO-1 OUTPUT COUNT (1 张输入图 = 严格 1 张最终成品图):**
   - **1 input photo → deliver EXACTLY 1 final image (`OUT.png`).**
   - **`N` input photos → deliver EXACTLY `N` final images (1 per photo).**
   - **NEVER** deliver 2 unsolicited variants for the same input photo unless the user explicitly
     asks for multiple outputs from one photo (e.g., "用这张图给我出 3 张不同风格").
   - **NEVER** show or deliver intermediate files (`wdc_base_*.png`, `wdc_edit_*.png`, `check.jpg`,
     `mask.png`) to the user — keep ALL intermediate/debug artifacts in `/tmp/` and deliver ONLY the
     final restored `OUT.png`.

2. **PHOTO-FIRST TRIAGE BEFORE GENERATION (必须先看图分诊：先判 A/B 轨道，再选模板):**
   - Visually inspect EVERY input photo FIRST and diagnose:
     **(1) Suitability for direct overlay (Track A vs. Track B)**,
     **(2) Subject count & framing** (full-body solo / legs-visible half-body solo / tight headshot /
     couple / pet / wide scenic),
     **(3) Pose, action, lighting, props, and empty breathing space**.
   - **NEVER** force cheap-looking direct doodles onto a passport/ID photo, tight headshot, or
     sterile formal shot — route it to **Track B** to create a full reference-matched winter
     atmospheric photoshoot + doodles.
   - **NEVER** blindly default to one template or copy-paste the same text onto every photo.

3. **FULL-BODY / LEGS-VISIBLE SOLO PRIORITY (全身 / 露腿半身单人照优先彩环 & 人形圣诞树):**
   - Whenever an input photo is a **full-body solo portrait** or a **half-body solo portrait where
     legs are visible** (at least thighs/knees visible, upright stance, with basic side breathing
     room) — **PRIORITIZE `rings` (彩色毛绒圆环) and `human_tree` (人形圣诞树)** over other
     templates (unless the user explicitly requests a different style).

4. **ONE TEMPLATE PER PHOTO & CLOSED WHITELIST (单图单风格 + 克制留白 + 严禁白名单外元素):**
   - Pick **EXACTLY ONE** of the 8 templates below per final image. Never stack two templates on one
     photo.
   - Leave **70–85% of the photo completely clean**.
   - **Allowed elements ONLY:**
     - The 10 template-native elements: smooth fuzzy crayon rings / conical human-tree spiral,
       cotton mitten frame, music notes / five-line staff, bokeh snowfall, snowflakes, stars, fuzzy
       dots, asterisks / crosses / tiny rings / pen curls, hand-drawn heart, crayon Christmas tree.
     - Only **4 optional core Christmas extras** (OFF by default; add max 1–2 ONLY when the user
       explicitly asks for extra Christmas items): `santa_hat`, `gift`, `candy_cane`, `snowman`.
   - **STRICTLY FORBIDDEN:** `house` (removed), reindeer, antlers, gingerbread men, cocoa mugs,
     bells, stockings, wreaths, fairy lights, hanging baubles, scarves, holly, cartoon characters,
     emojis, glossy 3D stickers, or any improvised object outside the whitelist.
   - Never put `santa_hat` on top of `mitten` or `human_tree`, and never cover faces or key props.

5. **QUALITY-FIRST MULTI-PHOTO DIVERSITY (多图尽量不重样，但「效果好」永远优先于「凑不重样」):**
   - When multiple photos are uploaded, inspect **ALL** photos first and independently triage each
     one into **Track A** or **Track B** (mixed batches are fully supported).
   - **Global allocation strategy:**
     1. First assign **`rings`** and **`human_tree`** to the strongest eligible **full-body /
        legs-visible solo photos** (and Track B solo photoshoots) — e.g., #1 → `rings`, #2 →
        `human_tree`.
     2. For each remaining **Track A** photo, pick the best **unused** template from the templates
        that **genuinely fit** its framing, pose, and scene. **NEVER force an awkward or mismatched
        template just to avoid a repeat** (e.g., never force `mitten`, `poem`, or `notes` onto a
        photo whose pose/framing does not support it). If all genuinely fitting templates have
        already been used in the batch, reuse the best-fitting template with a **fresh handwritten
        phrase** and natural placement/color variation.
     3. For multiple **Track B** photos (or when the user asks for multiple outputs from 1 photo),
        because Step B1 controls the snow scene & pose, assign **distinct, genuinely complementary
        templates** across the set (starting with `rings` and `human_tree`, then e.g. `snowfall`,
        `notes`, `confetti`, `starry`, `mitten`, `poem`).
   - **Every photo in a batch MUST have distinct, scene-matched handwritten text** (never repeat the
     same phrase twice in one batch).

6. **BATCH-PARALLEL EXECUTION FOR MULTI-PHOTO INPUTS (多图禁止逐张串行，必须分阶段整批并发):**
   - When the user uploads `N > 1` photos (or requests `N > 1` outputs), **NEVER** process them one
     by one sequentially (finish #1 before starting #2) when your environment supports parallel tool
     calls, and **NEVER** pack multiple photos into a single collage/grid generation call (which
     ruins resolution, bleeds faces, and breaks `restore_original.py`).
   - Instead, execute **all `N` photos in synchronized parallel waves**:
     - **Wave 0:** inspect all `N` input photos in parallel and finalize the full batch plan.
     - **Wave 1 (only if Track B photos exist):** launch ALL Track B Step B1 clean-photoshoot calls
       **in parallel in one turn**, then inspect all `/tmp/wdc_base_*.png` in parallel.
     - **Wave 2 (all `N` photos together):** launch ALL Track A doodle edits + ALL Track B Step B2
       doodle edits **in parallel in one turn** (all `N` image-editing calls simultaneously).
     - **Wave 3 (batch restore & parallel QA):** run `scripts/restore_original.py` across all `N`
       images in a single batched command, open all `N` `check.jpg` files **in parallel**, and
       deliver all `N` final `OUT.png` files together.

---

## Step 1: Two-Track Triage Gate (先判断走轨道 A 还是轨道 B)

Inspect each input photo and check Track B triggers first (unless the user explicitly says "只在我原图上加涂鸦，不要换背景/衣服"):

### Route to **Track B — Atmospheric Winter Photoshoot + Doodles (两步法氛围写真重绘)** if ANY of these apply:
- **ID / Passport / Resume / Badge photo (证件照 / 登记照 / 工牌照):** plain white/blue/red/grey
  studio backdrop, stiff straight-on posture, formal suit/shirt/uniform, flat studio lighting.
- **Tight headshot / extreme close-up (大头照 / 极紧特写):** face fills most of the frame
  (roughly `> 50%` width or cropped near neck/chin/top of shoulders) leaving no torso, scene, or
  breathing room for clean doodles without crowding the face.
- **Formal or atmosphere-incompatible scene (过于正式或无法自然融入圣诞冬日氛围):** sterile
  office/meeting room/cubicle, hospital/exam hall, harsh fluorescent snapshot, heavy clutter with
  zero seasonal mood, or stark summer/beach/swimwear where naive snow doodles would look like cheap
  pasted stickers.

### Route to **Track A — Direct Doodle Overlay + Original Restoration (原图直涂 + 保原图)** otherwise:
- Natural candid/lifestyle/travel/street/outdoor/snow photos, cozy warm cafés/home interiors,
  night/flash portraits, couples/friends interacting, pets, or portraits with natural atmosphere and
  breathing room.

---

## Step 2: Template Selection Decision Tree

### For **Track A** photos (follow strictly in order!)

1. **Did the user name a specific style or reference?** (e.g. "像第三张那样", "人形圣诞树", "加初雪")
   → Use that exact template (if physically compatible with the photo).
2. **Is it a FULL-BODY SOLO photo OR a LEGS-VISIBLE HALF-BODY SOLO photo?** *(upright single person
   with visible torso + at least thighs/knees/legs visible, and basic space on left & right sides)*
   → **HIGHEST PRIORITY: pick `rings` or `human_tree`!**
   - Generous empty space above the head (`y0 >= 0.16`) for a glowing star topper & festive
     Christmas-tree silhouette → **`human_tree`**.
   - Tighter headroom (`y0 < 0.16`) OR classic effortless winter portrait feel → **`rings`**.
   *(Only override if the person's unmistakably dominant action is throwing snow / singing / raising
   hands into a huge empty sky where `notes` is dramatically better, or in a multi-photo batch where
   both `rings` and `human_tree` are already used and another template genuinely shines here.)*
3. **Is someone actively raising a hand, throwing snow, singing, or gesturing upward into open sky?**
   → **`notes`** (loose glowing white music notes rising from that exact hand/mouth into open sky +
   1 bottom line of chalk text).
4. **Is it an upright full-body / legs-visible couple, hugging pair, or sitting pet with side breathing room?**
   - Festive silhouette + clean space above heads → **`human_tree`**.
   - Classic winter portrait / hugging couple / tighter headroom → **`rings`**.
5. **Is the subject small/medium inside a wide open scene (snowfield, mountains, park, huge sky)?**
   - Huge pale/bright empty sky directly above small subject(s) → **`poem`**.
   - Cozy person/couple in wide open snow/field with generous room on all 4 sides → **`mitten`**.
   - Two people standing apart in wide scenery, or open horizon/twilight sky above → **`starry`**.
   - Lying down, sitting wide, or minimalist calm snow/ground with one big empty area → **`confetti`**.
6. **Is it an atmospheric close-up / upper-body lifestyle portrait (NOT an ID photo or extreme headshot — e.g. café, holding flowers, winter street upper-body)?**
   - **FORBIDDEN:** `mitten`, `poem`, `human_tree`.
   - Warm indoor / dim / night / flash / busy background → **`snowfall`** (bokeh snow + pale 6-point
     stars + short title in clearest corner, face 100% clear).
   - Upright upper-body with visible torso and clean breathing space on BOTH left & right sides → **`rings`**.
   - Clean empty wall / window / corner on one side → **`confetti`**.
   - Clean open or dark upper space above the person → **`starry`**.

### For **Track B** photos (Atmospheric Photoshoot + Doodles)

Because Step B1 composes a brand-new reference-matched snowy film scene around the user's real face
and identity, **choose the template that looks best and maximizes genuine variety**:
- **Single Track B photo (solo):** prioritize **`rings`** (snowy pine riverbank candid full-body) or
  **`human_tree`** (snowy evergreen clearing upright full-body with headroom for the glowing star)
  — pick `human_tree` when the user emphasizes Christmas atmosphere, or `rings` for iconic effortless
  winter style.
- **Single Track B photo (couple/two people):** prioritize **`rings`** (cozy snowy riverbank embrace,
  like `ref_3_rings.jpg`) or **`mitten`** / **`snowfall`** depending on mood.
- **Multiple Track B photos (or user asks for a multi-photo set from 1 photo):** build a cohesive
  editorial winter series with **distinct scenes & templates** — starting with **`rings`** and
  **`human_tree`**, then rotating naturally through **`snowfall`** (blue-hour flash first snow),
  **`notes`** (tossing snow in wide snowy meadow), **`confetti`** (playful snow-field canvas),
  **`starry`** (alpine twilight snowfield), **`mitten`** (wide cozy snowy valley), and **`poem`**
  (dreamy high-key pastel winter sky).

---

## The 8 fixed templates (pick ONE per photo)

| `look` | Reference file | What it draws (nothing more!) |
|---|---|---|
| `rings` ⭐ | `assets/style-refs/ref_3_rings.jpg` | 5–6 smooth, confident, fuzzy-bristled colourful crayon loops wrapping round the body (both left & right U-turns intact, subtle 2–6° slant, back arc hidden behind body, front arc in front), 3 white fluffy snowflakes on loops, 1 slender blue crayon phrase (`&` in white) |
| `human_tree` ⭐ | `assets/style-refs/ref_3_rings.jpg` | Same smooth fuzzy-bristled wrap loops tapering narrower at shoulders → wider at feet in a Christmas-tree cone (3D body occlusion), **1 glowing pale-yellow fuzzy star floating above the head**, 2–3 white snowflakes & 3–4 tiny soft dots on loops, 1 slender crayon phrase |
| `mitten` | `assets/style-refs/ref_2_mitten.jpg` | Giant cloudy-white cotton mitten framing the subject(s) + blue knit cuff at bottom, 5–6 soft airbrushed blue polka dots & white dots (never on clothes), 1 blue snowflake, 1 white sketchy heart with caps text |
| `notes` | `assets/style-refs/ref_4_notes.jpg` | Loose trail of 7–9 glowing white music notes rising from the raised hand/mouth, 1 bottom line of chalk text + 3 blue asterisks |
| `snowfall` | `assets/style-refs/ref_5_snowfall.jpg` | Soft out-of-focus bokeh snowflakes of varied sizes (face clear), 2–3 pale glowing 6-point stars, 1 short chalk title (`first snow` / `初雪`) + tiny snowflake & yellow ring |
| `confetti` | `assets/style-refs/ref_6_confetti.jpg` | 1 short slender blue crayon phrase in open space, 6–8 tiny pastel fuzzy dots, 2 small crayon snowflakes, 1 small yellow star |
| `poem` | `assets/style-refs/ref_7_poem.jpg` | Stacked pink fluffy single words (mixed case like `WinTer / SNow / LOVE`) + tiny pink asterisks/dots, wavy white 5-line music staff with coloured notes, 2 small blue crayon Christmas trees in bottom corners |
| `starry` | `assets/style-refs/ref_8_starry.jpg` | 6–8 soft glowing pale-yellow 5-point stars in upper space, delicate thin white script words with pen curls near each person |

---

## Execution Workflow

> **Multi-photo concurrency rule:** For `N > 1` photos, execute each phase below across **ALL `N`
> photos in parallel waves** (Wave 0 inspect all → Wave 1 all Track B Step B1 in parallel → Wave 2
> all `N` Track A + Track B Step B2 doodle edits in parallel → Wave 3 batch `restore_original.py` +
> parallel `check.jpg` QA → deliver all `N` final `OUT.png` files together). Never serialize photo
> by photo, and never merge multiple photos into one collage call.

### Phase 0: Inspect & Plan ALL Input Photos First (before any image-model call)

For every input photo, write down an internal diagnosis:
- `(a) Track`: **Track A** (Direct Overlay) or **Track B** (Two-Step Atmospheric Photoshoot) + concise reason;
- `(b) Subject & framing`: solo/couple/pet, full-body / legs-visible half-body / upper-body / tight headshot / ID photo, key props to protect;
- `(c) Chosen 1 template`: following the Decision Tree + quality-first batch plan;
- `(d) Scene-matched short handwritten text`:
  - Use user-supplied text verbatim if given.
  - Otherwise tailor a fresh, warm English phrase (2–7 words) matching THIS photo's mood (e.g., `Have fun, be silly & keep warm`, `merry & bright`, `stay cozy`, `winter magic`, `first snow`, `warm winter days`, `spend this winter with you`, `snow day`).
  - For **Chinese text**, ask the image model for `No text or letters.` and stamp the Chinese text onto `OUT.png` afterwards with `scripts/make_doodle.py`.

---

### Track A Execution (Direct Doodle Overlay + Pixel-Exact Original Restoration)

1. **Paint doodles ONCE** using the Track A prompt in [references/ai-paint-mode.md](references/ai-paint-mode.md):
   - Pass **Image 1 = user's original photo** and **Image 2 = single matching `assets/style-refs/ref_*.jpg`** (doodle style guide ONLY).
   - Give photo-specific placement instructions (exact empty corner for text, exact raised hand/mouth for `notes`, exact props to leave untouched).
   - Save raw edit to `/tmp/wdc_edit_<name>.png`.
2. **Restore the original photo everywhere outside the doodles:**
   ```bash
   python3 <skill>/scripts/restore_original.py PHOTO /tmp/wdc_edit_<name>.png -o OUT.png \
       [--subjects "x0,y0,x1,y1;..."]
   ```
   - `restore_original.py` writes **ONLY** `OUT.png` to the output path; `check.jpg` and `mask.png`
     go automatically into `/tmp/winter_doodle_debug/`.
   - Faces are always restored pixel-exact from `PHOTO` (unless `--allow-face-edits`).
   - Use `--keep "x0,y0,x1,y1"` if a faint white stroke on snow/sky was missed, or `--drop "x0,y0,x1,y1"`
     if an unwanted model shift leaked through.
3. **Mandatory visual QA (internal only)** → proceed to Phase 3 below.

---

### Track B Execution (Two-Step Reference-Matched Atmospheric Photoshoot + Doodle + Base Restoration)

**Why two steps?** Separating photoshoot generation (Step B1) from doodle painting + restoration (Step B2) keeps 100% of the model's focus on facial likeness and authentic 35mm snowy film realism first, then applies exact naive sticker-app brush texture while using `restore_original.py` to lock the photoshoot face and film texture pixel-exact without doodle-induced face drift!

1. **Step B1 — Generate the clean snowy film photoshoot base (`/tmp/wdc_base_<name>.png`):**
   - Use the **Track B Step B1 prompt + matching Scene Blueprint** in [references/ai-paint-mode.md](references/ai-paint-mode.md).
   - Pass **Image 1 = user's original photo** (STRICT identity/face/hair/age/glasses reference) and
     **Image 2 = matching `assets/style-refs/ref_*.jpg`** (STRICTLY for 35mm winter film tone,
     lighting, snow atmosphere, wardrobe feel, and framing/breathing room — **NO people copied, NO
     doodles, NO text yet!**).
   - Save clean photoshoot base to `/tmp/wdc_base_<name>.png` (NEVER deliver this file to the user).
   - **Internal Base Check (mandatory before Step B2):** open `/tmp/wdc_base_<name>.png` and verify:
     - strong, natural facial resemblance to the user in Image 1 (no generic AI beauty-filter face);
     - authentic 35mm candid winter film texture matching `assets/style-refs/` (not glossy studio CGI);
     - zero stray doodles/text baked in prematurely;
     - ideal framing & empty breathing room for the chosen template (e.g., full-body / legs-visible
       with left+right side space and clean headroom for `rings`/`human_tree`).
     - If identity drifted noticeably or framing blocks the planned template, regenerate Step B1
       **once** before proceeding.
2. **Step B2 — Paint the single doodle template onto `/tmp/wdc_base_<name>.png` & restore the base:**
   - Run the exact **Track A** doodle-painting prompt in [references/ai-paint-mode.md](references/ai-paint-mode.md),
     passing **Image 1 = `/tmp/wdc_base_<name>.png`** and **Image 2 = the same `assets/style-refs/ref_*.jpg`**
     (doodle texture, restraint, and handwriting style reference).
   - Save raw edit to `/tmp/wdc_edit_<name>.png`.
   - Run `restore_original.py` against **`/tmp/wdc_base_<name>.png`** (NOT the original ID photo!):
     ```bash
     python3 <skill>/scripts/restore_original.py /tmp/wdc_base_<name>.png /tmp/wdc_edit_<name>.png -o OUT.png \
         [--subjects "x0,y0,x1,y1;..."]
     ```
   - This locks every non-doodle pixel AND the face of the clean photoshoot base pixel-exact while
     keeping only the naive fluffy-crayon / cotton-marker / glow doodle strokes!
3. **Mandatory visual QA (internal only)** → proceed to Phase 3 below.

---

### Phase 3: Mandatory Visual QA & Clean Delivery

1. **Inspect `/tmp/winter_doodle_debug/...check.jpg` (internal only — NEVER deliver):**
   - **Track A:** original face, clothes, props, and background are 100% intact.
   - **Track B:** face strongly resembles the original user, photography feels like an authentic
     35mm winter film candid (matching `assets/style-refs/`), and Step B2 did not smudge or warp
     the photoshoot face/clothes.
   - **Both tracks:**
     - sparse restraint matching the reference (**70–85% clean photo**, strictly 1 template, zero
       forbidden elements);
     - **every single English letter** spelled cleanly with zero missing/garbled strokes;
     - for `rings` / `human_tree`: smooth, confident wrapped loops with fuzzy bristly edges, intact
       left & right U-turns, and crisp 3D front/back body occlusion (never wavy spaghetti);
     - if clearly broken (misspelled letter, broken rings, >35% kept pixels, overcrowded, or weak
       alignment), regenerate the doodle edit **once** and overwrite `OUT.png` (still only 1 final
       file!).
   - Optional Chinese text touch-up: stamp authentic shaky Chinese handwriting onto `OUT.png` with
     `scripts/make_doodle.py`.
2. **Deliver ONLY the 1 final `OUT.png` per input photo.** Briefly tell the user for each photo
   which track (**原图直涂** vs. **氛围写真重绘**) and which single template were chosen and why.

---

## Pure-script fallback mode (`scripts/make_doodle.py`)

Use ONLY when no image-editing model is available, the user explicitly asks for pure code rendering,
or you need to stamp Chinese text onto `OUT.png`:

```bash
python3 <skill>/scripts/make_doodle.py PHOTO --grid /tmp/grid.jpg
python3 <skill>/scripts/make_doodle.py PHOTO -o OUT.png --look rings \
    --subjects "0.31,0.47,0.52,0.91;0.46,0.48,0.69,0.91" --text "Have fun, be silly\n&\nkeep warm"
```

References: [references/ai-paint-mode.md](references/ai-paint-mode.md) ·
[references/spec-reference.md](references/spec-reference.md) ·
[references/style-guide.md](references/style-guide.md) ·
[references/imagegen-lineart.md](references/imagegen-lineart.md).
Self-test: `python3 <skill>/scripts/selftest.py`.
