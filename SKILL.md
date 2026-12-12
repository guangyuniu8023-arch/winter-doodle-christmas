---
name: winter-doodle-christmas
description: >-
  Add hand-drawn winter / Christmas doodles on top of any photo in the exact cohesive
  "fluffy crayon + soft marker" sticker-app aesthetic of the reference photos (毛绒笔/棉花笔/蜡笔/
  柔光): analyzes each input photo's framing, pose, lighting, and empty space first, then picks ONE
  matching visual template from 8 fixed styles (coloured fluffy rings, human Christmas tree, cotton
  mitten, rising music notes, bokeh first snow, crayon phrase with pastel dots, pink stacked words +
  staff + trees, or glowing stars + thin script) and outputs EXACTLY ONE final image per input photo.
  Uses the image-editing model with the chosen reference as style guide, then runs
  scripts/restore_original.py to restore every non-doodle pixel and all faces back to the original
  photograph. Use for requests like 「给照片加圣诞涂鸦」, 「加和参考图一样的笔触和圣诞小元素」,
  「冬日手绘涂鸦」, "add Christmas doodles to my photo".
license: "MIT"
---

# Winter Doodle Christmas

Turns uploaded photo(s) into restrained, hand-doodled winter/Christmas posts matching the aesthetic of
[assets/style-refs/](assets/style-refs/).

## Hard rules (read first — never violate)

1. **STRICT 1-TO-1 OUTPUT COUNT (1 张输入图 = 严格 1 张最终成品图):**
   - **1 input photo → call the image-editing model ONCE and deliver EXACTLY ONE final image (`OUT.png`).**
   - **`N` input photos → deliver EXACTLY `N` final images (1 per photo).**
   - **NEVER** generate 2 options/variants for the same photo (e.g. do NOT output both `rings` and
     `human_tree` for 1 photo) unless the user explicitly asks for multiple versions.
   - **NEVER** show or deliver the raw `MODEL_EDIT` file, `check.jpg`, or `mask.png` to the user — keep
     all intermediate/debug files in `/tmp/` and deliver ONLY the final restored `OUT.png`.
2. **PHOTO-FIRST JUDGMENT (必须先看图分析，禁止盲套固定模板):**
   - You MUST visually inspect every input photo and diagnose its **framing, pose/action, empty space,
     props, and lighting** BEFORE choosing a template, placement, and text.
   - Do **NOT** blindly default to `rings` or copy the same phrase onto every photo. Match the template
     strictly to what is actually happening in the photo using the **Decision Tree** below.
3. **ONE TEMPLATE PER PHOTO & CLOSED WHITELIST (克制 + 严禁奇怪元素):**
   - Pick **EXACTLY ONE** of the 8 templates below. Never combine two templates on one photo.
   - Leave **70–85% of the photo completely clean**.
   - **Allowed elements ONLY:**
     - The 10 template-native elements: smooth fuzzy crayon rings / conical human-tree spiral, cotton
       mitten frame, music notes / five-line staff, bokeh snowfall, snowflakes, stars, fuzzy dots,
       asterisks / crosses / tiny rings / pen curls, hand-drawn heart, crayon Christmas tree.
     - Only **4 optional core Christmas extras** (OFF by default; add max 1–2 ONLY when the user asks
       for Christmas items): `santa_hat`, `gift`, `candy_cane`, `snowman`.
   - **STRICTLY FORBIDDEN:** `house` (removed), reindeer, antlers, gingerbread men, cocoa mugs, bells,
     stockings, wreaths, fairy lights, hanging baubles, scarves, holly, cartoon characters, emojis,
     glossy 3D stickers, or any improvised object outside the whitelist.
   - Never put `santa_hat` on top of `mitten` or `human_tree`, and never cover faces or key props.
4. **MULTI-PHOTO BATCH RULE (多图不重样 + 优先彩环):**
   - When the user uploads **multiple photos**, inspect **ALL** photos first and assign a **different**
     template and **different** handwritten text to each photo (no repeats up to 8 photos).
   - **Batch priority:** first assign **`rings`** to the best full-body or medium-shot upright photo
     with side breathing room (and **`human_tree`** to a second suitable full-body/medium upright shot
     if present), then match every remaining photo to its best **unused** template via the Decision Tree.

## Photo-First Decision Tree (follow in order!)

For each photo, inspect it and trace down this tree to pick **ONE** template:

1. **Did the user name a specific style or reference?** (e.g. "像第三张那样", "人形圣诞树", "加初雪")
   → Use that exact template.
2. **Is it a tight close-up / upper-body portrait?** *(subject > 45% width, OR head top `y0 < 0.25`, e.g. selfie, holding flowers, café portrait)*
   - **FORBIDDEN:** `mitten`, `poem`, `human_tree`.
   - Warm indoor / dark / night / flash / busy background → **`snowfall`** (bokeh snow + short title in clearest corner, face 100% clear).
   - Upright half-body with clear space on BOTH left & right sides + visible torso → **`rings`**.
   - Calm/clean empty wall or corner on one side → **`confetti`** (short phrase in the clean space + tiny pastel dots & 2 snowflakes).
   - Clean open/dark upper space above the person → **`starry`**.
3. **Is someone raising a hand, throwing snow, singing, or gesturing upward into open sky?**
   → **`notes`** (white music notes rising directly from that exact hand/mouth into the empty sky + 1 bottom line of text).
4. **Is it a full-body or medium-shot upright person, hugging couple, or sitting pet with breathing room on both sides?**
   - Want a festive Christmas silhouette and there is empty space above the head for a star → **`human_tree`** (tapered conical fuzzy rings + glowing yellow star above head).
   - Classic winter portrait / hugging couple / limited headroom → **`rings`** (5–6 smooth fuzzy crayon rings wrapped round the body + 3 white snowflakes + side/top phrase).
5. **Is the subject small/medium in a wide open scene (snowfield, mountain, beach, park, huge sky)?**
   - Huge pale/bright empty sky directly above small subject(s) → **`poem`** (stacked pink fluffy words in the sky + wavy staff + 2 bottom crayon trees).
   - Cozy couple/person standing in wide open snow/field with plenty of room all around → **`mitten`** (giant white cotton mitten framing them + blue knit cuff + airbrushed blue dots off clothes + heart text).
   - Two people standing apart in wide scenery, or open horizon above them → **`starry`** (soft glowing yellow stars above + thin white script near each person).
   - Lying down, sitting wide, or a very calm scene with one large empty area → **`confetti`**.

## The 8 fixed templates (pick ONE)

| `look` | Reference file | What it draws (nothing more!) |
|---|---|---|
| `rings` | `assets/style-refs/ref_3_rings.jpg` | 5–6 smooth, confident, fuzzy-bristled colourful crayon loops wrapping round the body (both left & right U-turns intact, subtle 2–6° slant, back arc hidden behind body, front arc in front), 3 white fluffy snowflakes on loops, 1 slender blue crayon phrase (`&` in white) |
| `human_tree` | `assets/style-refs/ref_3_rings.jpg` | Same smooth fuzzy-bristled wrap loops tapering narrower at shoulders → wider at feet in a Christmas-tree cone (3D body occlusion), **1 glowing pale-yellow fuzzy star floating above the head**, 2–3 white snowflakes & 3–4 tiny soft dots on loops, 1 slender crayon phrase |
| `mitten` | `assets/style-refs/ref_2_mitten.jpg` | Giant cloudy-white cotton mitten framing the subject(s) + blue knit cuff at bottom, 5–6 soft airbrushed blue polka dots & white dots (never on clothes), 1 blue snowflake, 1 white sketchy heart with caps text |
| `notes` | `assets/style-refs/ref_4_notes.jpg` | Loose trail of 7–9 glowing white music notes rising from the raised hand/mouth, 1 bottom line of chalk text + 3 blue asterisks |
| `snowfall` | `assets/style-refs/ref_5_snowfall.jpg` | Soft out-of-focus bokeh snowflakes of varied sizes (face clear), 2–3 pale glowing 6-point stars, 1 short chalk title (`first snow` / `初雪`) + tiny snowflake & yellow ring |
| `confetti` | `assets/style-refs/ref_6_confetti.jpg` | 1 short slender blue crayon phrase in open space, 6–8 tiny pastel fuzzy dots, 2 small crayon snowflakes, 1 small yellow star |
| `poem` | `assets/style-refs/ref_7_poem.jpg` | Stacked pink fluffy single words (mixed case like `WinTer / SNow / LOVE`) + tiny pink asterisks/dots, wavy white 5-line music staff with coloured notes, 2 small blue crayon Christmas trees in bottom corners |
| `starry` | `assets/style-refs/ref_8_starry.jpg` | 6–8 soft glowing pale-yellow 5-point stars in upper space, delicate thin white script words with pen curls near each person |

## Workflow (default: image model + original restoration)

1. **Inspect & diagnose EVERY input photo first** (before calling any image tool):
   - Note explicitly for each photo: `(a) framing & subject box`, `(b) pose / gesture / key props to keep clear`, `(c) exact empty space location`, `(d) chosen 1 template (from Decision Tree) & reason`, `(e) scene-matched short text`.
   - If multiple photos were uploaded, finalize the full non-repeating assignment table first (full-body/medium upright shot → `rings` first, second suitable shot → `human_tree`, rest → distinct unused templates).
2. **Tailor the short handwritten text to THIS photo's mood** (never blindly repeat one default quote):
   - Use user-supplied text verbatim if provided.
   - Otherwise write a short, warm, scene-matched English phrase (2–7 words): e.g. indoor café/warm light → `stay cozy` / `warm winter`; couple/romantic → `spend this winter with you`; flowers/portrait → `winter bloom` / `merry & bright`; snowy pet/play → `first snow` / `snow day`; friends/laughing → `Have fun, be silly & keep warm`.
   - For **Chinese text**, ask the image model for `No text or letters.` and stamp the Chinese text afterwards with `make_doodle.py`.
3. **Call the image-editing model ONCE per input photo** (use templates in [references/ai-paint-mode.md](references/ai-paint-mode.md)):
   - Pass **Image 1 = user's original photo** and **Image 2 = the single matching reference file from `assets/style-refs/`** (style reference ONLY).
   - Write concrete, photo-specific placement instructions based on your Step 1 diagnosis (e.g., exact empty corner for text, exact hand/mouth for `notes`, exact props like a bouquet/mug to leave untouched).
   - Save the raw model edit in `/tmp/model_edit_<name>.png` (NOT in the user's final deliverable folder).
4. **Restore the original photo everywhere outside the doodles:**
   ```bash
   python3 <skill>/scripts/restore_original.py PHOTO /tmp/model_edit_<name>.png -o OUT.png \
       [--subjects "x0,y0,x1,y1;..."]
   ```
   - `restore_original.py` writes **ONLY** `OUT.png` to the output path; diagnostic `check.jpg` and `mask.png` are automatically placed in `/tmp/winter_doodle_debug/` (paths printed in JSON).
   - Faces are always restored pixel-exact from the original photo (unless `--allow-face-edits`).
   - Faint white strokes on bright snow/sky are preserved automatically; use `--keep "x0,y0,x1,y1"` if a faint stroke was missed, or `--drop "x0,y0,x1,y1"` if an unwanted model change leaked through.
5. **Visual inspection (mandatory — internal only):** open the `/tmp/winter_doodle_debug/...check.jpg` path printed by the script and verify:
   - original faces, clothes, props, and background are intact;
   - sparse density matching the reference (70–85% photo clean, only 1 template);
   - **every single English letter** is spelled cleanly with zero missing/garbled letters;
   - for `rings` / `human_tree`: smooth complete wrapped loops with fuzzy bristly edges and clean 3D occlusion (never wavy spaghetti);
   - if something is clearly broken (missing letter, strong misalignment, >35% kept pixels, or overcrowded), regenerate **once** and overwrite `OUT.png` (still only 1 final file!).
   - Optional Chinese text touch-up: stamp text onto `OUT.png` with `make_doodle.py`.
6. **Deliver ONLY the 1 final `OUT.png` per input photo** (never attach the raw model edit or `check.jpg`). Briefly mention which single template was matched to the photo's content.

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
