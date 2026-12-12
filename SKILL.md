---
name: winter-doodle-christmas
description: >-
  Add hand-drawn winter / Christmas doodles on top of any photo in the exact cohesive
  "fluffy crayon + soft marker" sticker-app aesthetic of the reference photos (毛绒笔/棉花笔/蜡笔/
  柔光): one restrained visual template per photo — featuring signature coloured fluffy crayon rings
  and "human Christmas tree" wrapped-line spirals around the subject, plus giant cotton mitten,
  rising music notes, bokeh first snow, crayon phrase with pastel dots, pink stacked words + staff +
  trees, or glowing stars + thin script. Uses the image-generation/editing model to paint the doodles
  naturally with the chosen reference as style guide, then runs scripts/restore_original.py to restore
  every non-doodle pixel and all faces back to the exact original photograph. Includes a pure-script
  fallback (make_doodle.py) with shaky hand-drawn lettering. Use for requests like 「给照片加圣诞涂鸦」,
  「加和参考图一样的笔触和圣诞小元素」, 「冬日手绘涂鸦」, "add Christmas doodles to my photo".
license: "MIT"
---

# Winter Doodle Christmas

Turns any uploaded photo into a hand-doodled winter/Christmas post matching one of the 8 reference
images in [assets/style-refs/](assets/style-refs/).

**Core workflow (image-model paint + original-photo restoration):**
1. **Image model draws the doodles** directly onto the photo using **one** matching reference image as
   a style guide — giving natural brush texture, organic handwriting, and realistic occlusion around
   hair, clothes, bouquets, and hands.
2. **Preset script restores the original photo** (`scripts/restore_original.py`): aligns the edited
   image back to the original, removes global colour drift, extracts **only** the doodle strokes, and
   restores every non-doodle pixel and **every face** back to the original photograph.

Requirements for the restoration script: `python3` with `pillow numpy opencv-python-headless
scikit-image` (+ optional `onnxruntime`, see `requirements.txt`). `<skill>` below means this folder.

## Restraint & strict whitelist rules (read first — never invent weird motifs!)

Every reference photo in `assets/style-refs/` uses **one single fixed template** and leaves **70–85%
of the photo completely untouched**. Follow these rules strictly:

1. **Pick EXACTLY ONE template (1 of the 8 reference looks) per photo.** Never combine two looks (e.g.
   never stack `mitten` + `snowfall` or `rings` + `confetti`) unless the user explicitly asks. When in
   doubt, strictly pick one of the 8 templates as-is and add nothing extra.
2. **CLOSED ELEMENT WHITELIST — NEVER draw anything outside this list:**
   - **Template-native elements (10 types):** coloured fluffy crayon rings / conical human-tree spiral,
     cotton mitten frame, music notes / five-line staff, bokeh snowfall, snowflakes, stars, fuzzy dots,
     asterisks / crosses / tiny rings / pen curls, hand-drawn heart, crayon Christmas tree.
   - **Core Christmas extras (ONLY 4 allowed, off by default, max 1–2 only when requested):**
     `santa_hat` (fluffy red-white Santa hat), `gift` (crayon gift box), `candy_cane` (red-white candy
     cane), `snowman` (simple white snowman).
   - **STRICTLY FORBIDDEN:** white house outlines (`house` is removed), plus anything outside the
     whitelist above (no reindeer, antlers, gingerbread men, cocoa mugs, bells, stockings, wreaths,
     fairy lights, hanging baubles, scarves, holly, cartoon characters, emojis, 3D glossy stickers,
     or improvised props).
3. **Never stack conflicting elements:**
   - Never put a Santa hat on top of `mitten` or `human_tree` (the hat collides with the mitten top or
     the tree topper star).
   - Never cover faces, eyes, or key props (such as a flower bouquet or a pet's face).
4. **Match the template to the photo's framing (and prefer `rings` / `human_tree` whenever it fits!):**
   - **Signature / preferred templates — `rings`（彩色毛绒圆环）& `human_tree`（人形圣诞树）:**
     whenever the photo shows an upright person, hugging couple, or sitting pet with visible torso/body
     and breathing room on both sides (works for both full-body and medium/half-body portraits!),
     **`rings` or `human_tree` is the top-priority default choice** (choose `human_tree` for a playful
     Christmas-tree cone + glowing star above the head, or `rings` for the classic `ref_3_rings` wrap)
     unless the user asks for another template or another framing clearly fits better.
   - **Close-up / tight half-body portrait** (subject > 45% width, or head near the top `y0 < 0.25`):
     pick `rings` (if torso + side margins exist), `snowfall`, `confetti`, or `starry`. **FORBIDDEN**:
     `mitten`, `poem`.
   - **Medium / full-body subject in an open scene**: all 8 templates work; `rings` and `human_tree`
     are preferred for upright portraits/couples, while `mitten`, `notes`, `poem`, and `starry` fit wide/scenic poses.
5. **Reference-faithful handwritten lettering:** closely replicate the tall, slender, delicate
   handwriting in `ref_3_rings.jpg` / `ref_6_confetti.jpg` (tall thin ascenders, cute small lowercase
   bowls, airy spacing, gentle organic finger-drawn tremor, thin crayon/fluffy texture) — never chunky
   cartoon fonts or rigid printed type. Let the **image model** write English text directly while looking
   at the reference image (it reproduces the reference hand far more faithfully); use `make_doodle.py`
   only for Chinese text or touch-ups (now defaulted to open airy `AnnieUseYourTelescope` with subtle hand
   tremor).
   - For **`rings` / `human_tree`**: loops MUST be **casually hand-swept, unevenly tilted, asymmetrical
     open loops** with thin airy semi-transparent fluffy strokes — NEVER neat parallel geometric ovals.
6. **Multi-photo batch rule (多图不重样 + 优先彩环):** when the user uploads **multiple photos** at once:
   - Inspect **all** photos first and assign **a distinct template to every photo** — never reuse the
     same template, main element, or handwritten phrase across photos in the same set (up to 8 photos;
     only wrap around if > 8).
   - **Priority allocation:** first pick the best full-body or medium-shot upright photo(s) with side
     breathing room for **`rings`** (and a second suitable full-body/medium upright shot for
     **`human_tree`**), then assign each remaining photo its best **unused** template matching its
     framing (`snowfall`, `confetti`, `starry`, `notes`, `poem`, `mitten`).

## The 8 templates (pick ONE — `rings` & `human_tree` preferred!)

| `look` | Reference file | What it draws (nothing more!) | Best for |
|---|---|---|---|
| `rings` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **signature colourful fluffy rings:** 5–6 thin irregular fluffy crayon rings spiralling round the body from chest to feet (back half hidden behind body, front half in front), 3 white fluffy snowflakes perched on the rings, 1 shaky blue crayon phrase (`&` in white) | **preferred default** for any upright person, hugging couple, or pet with visible torso and space on both sides |
| `human_tree` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **signature "human Christmas tree":** 5–6 conical fluffy crayon rings (green, pink, yellow, blue, white) spiralling round the body — narrower at shoulders, wider toward feet — with 3D front/back occlusion, **one glowing pale-yellow fuzzy star hovering right above the head** as a tree topper, 2–3 white snowflakes & tiny ornament dots on the rings, 1 shaky crayon phrase | **preferred Christmas default** for upright standing/hugging people or pets with space above the head and on both sides |
| `mitten` | `assets/style-refs/ref_2_mitten.jpg` | giant soft white cotton mitten around the subjects + blue knitted cuff, ~6 airbrushed blue polka dots & white dots (off clothes), 1 blue snowflake, 1 white heart with caps text | small/medium full-body subjects in an open landscape (never close-ups) |
| `notes` | `assets/style-refs/ref_4_notes.jpg` | loose trail of white glowing music notes rising from a raised hand/mouth, 1 bottom line of chalk text + 3 blue asterisks | someone singing, throwing snow, or raising a hand with empty sky above |
| `snowfall` | `assets/style-refs/ref_5_snowfall.jpg` | soft bokeh snowflakes of varied sizes, 2–3 pale glowing 6-point stars, 1 short chalk title (`first snow` / `初雪`) + tiny snowflake & yellow ring | close-up portraits, indoor/night/flash shots |
| `confetti` | `assets/style-refs/ref_6_confetti.jpg` | 1 short blue crayon phrase in open space, ~8 tiny pastel fuzzy dots, 2 small crayon snowflakes, 1 small yellow star | calm open scenes OR close-up portraits with one clean empty area |
| `poem` | `assets/style-refs/ref_7_poem.jpg` | stacked pink fluffy single words (mixed case like `WinTer / SNow / LOVE`), pink asterisks, white wavy music staff with coloured notes, 2 blue crayon Christmas trees in bottom corners | small full-body subjects + large empty sky/snow (never close-ups) |
| `starry` | `assets/style-refs/ref_8_starry.jpg` | 6–9 soft glowing pale-yellow stars in the upper space, delicate thin white script words with pen curls near each person | open landscape or portrait with clean upper space |

## Workflow (default: image model + original restoration)

1. **Inspect the photo(s).** Open **every** uploaded photo before making any plan and note for each:
   - framing (tight close-up vs. medium half-body vs. full-body with open background),
   - subject positions and faces,
   - where clean empty space sits (sky, snow, plain wall),
   - lighting/mood (bright snowy outdoor vs. warm indoor vs. night/flash).
2. **Assign ONE distinct template per photo** (from the table above, strictly honouring the close-up vs.
   full-body rule):
   - **If multiple photos were uploaded:** first lay out a non-repeating assignment across the whole batch
     so **no two photos share the same template, main motif, or handwritten phrase** (up to 8 photos):
     1. Find the best **full-body or medium-shot** upright photo(s) with side breathing room and assign
        **`rings`** first (and **`human_tree`** to a second suitable full-body/medium upright shot if present).
     2. Match each remaining photo to its best **unused** template (`snowfall`, `confetti`, `starry`,
        `notes`, `poem`, `mitten`).
   - **If a single photo was uploaded:** prefer `rings` or `human_tree` for upright full-body/medium shots
     with side space; otherwise match the framing. Follow any template or core extra the user explicitly names.
3. **Choose short handwritten text** (if the look uses text):
   - Use user-supplied text verbatim.
   - Otherwise write a warm, playful short English phrase (2–8 words): e.g. `Have fun, be silly & keep warm`,
     `WOULD LIKE TO SPEND THIS WINTER WITH YOU`, `first snow`, `stay cozy`, or `Winter / Snow / Love / White / dream`.
   - For **Chinese text**, image models often garble characters: ask the image model for `No text or letters.`
     and add the Chinese text cleanly afterwards in step 6 with `make_doodle.py`.
4. **Generate the doodled edit with the image model** (read full prompts in
   [references/ai-paint-mode.md](references/ai-paint-mode.md)):
   - Pass **Image 1 = user's original photo** (base to edit) and **Image 2 = the single matching file
     from `assets/style-refs/`** (style reference only — do not copy its people or scenery).
   - Explicitly instruct the model: keep the photograph's framing, people, faces, clothes, lighting, and
     background unchanged; **only add** the chosen look's restrained doodles in the reference's brush style;
     do not cover any face; keep 70–85% of the photo clean; match the original aspect ratio.
5. **Restore the original photo everywhere outside the doodles:**
   ```bash
   python3 <skill>/scripts/restore_original.py PHOTO MODEL_EDIT.png -o OUT.png \
       [--subjects "x0,y0,x1,y1;..."]
   ```
   - Passing `--subjects` (normalised `x0,y0,x1,y1` boxes) makes the script stricter on the people's
     bodies so minor clothes/texture changes by the model are rejected while bold doodles stay.
   - Detected faces are **always** restored pixel-exact from the original photo (unless `--allow-face-edits`).
   - Faint white strokes on bright snow/sky are preserved automatically via smooth-background high-pass
     detection; if any subtle white doodle was still dropped, pass `--keep "x0,y0,x1,y1"`; if an unwanted
     model artifact was kept, pass `--drop "x0,y0,x1,y1"`.
6. **Visual inspection (mandatory).** Open `OUT.check.jpg` (4-up: original | aligned model edit |
   final result | red = kept model pixels) and verify:
   - **original intact:** faces, expressions, clothes, and background match the original photo;
   - **restraint:** matches the matching reference image in density — not overcrowded, no stacked looks;
   - **clean text & shapes:** check EVERY SINGLE LETTER for missing/garbled characters (regenerate if any letter is missing or misspelled), confirm no weird extra limbs/artifacts, and verify no doodle blocks a face;
   - **hand-drawn feel:** for `rings` / `human_tree`, confirm loops are loosely tilted, uneven, and open-ended (not stiff parallel geometric ellipses);
   - **no serious warnings** from `restore_original.py` (weak alignment, aspect-ratio change, or >35% kept
     pixels → regenerate once with a stricter prompt, or fall back to pure-script mode).
   - Optional text touch-up: if Chinese text or exact lettering is needed, run `make_doodle.py OUT.png -o FINAL.png --spec text_only.json` to stamp just the handwritten text in matching crayon/chalk brush.
7. **Deliver** `OUT.png` (same full resolution as the original photo) and briefly state which single
   look/reference was chosen and what was added.

## Pure-script fallback mode (`scripts/make_doodle.py`)

Use only when no image-editing model is available, the user explicitly asks for pure code rendering,
or you want to overlay exact text / an extra line-art motif on top of `OUT.png`:

```bash
python3 <skill>/scripts/make_doodle.py PHOTO --grid /tmp/grid.jpg
python3 <skill>/scripts/make_doodle.py PHOTO -o OUT.png --look rings \
    --subjects "0.31,0.47,0.52,0.91;0.46,0.48,0.69,0.91" --text "Have fun, be silly\n&\nkeep warm"
```

Full script options & element schema: [references/spec-reference.md](references/spec-reference.md).
Image-model prompt templates per look: [references/ai-paint-mode.md](references/ai-paint-mode.md).
Line-art import for custom motifs in script mode: [references/imagegen-lineart.md](references/imagegen-lineart.md).
Reference style breakdown: [references/style-guide.md](references/style-guide.md).

Self-test: `python3 <skill>/scripts/selftest.py`.
