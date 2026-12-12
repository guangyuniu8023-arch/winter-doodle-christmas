---
name: winter-doodle-christmas
description: >-
  Add hand-drawn winter / Christmas doodles on top of any photo in the exact cohesive
  "fluffy crayon + soft marker" sticker-app aesthetic of the 8 reference photos (毛绒笔/棉花笔/蜡笔/
  白色马克笔/柔光): one restrained visual theme per photo (white house outline, giant cotton mitten,
  coloured crayon rings wrapped round the body, rising music notes, bokeh first snow, crayon phrase
  with pastel dots, pink stacked words + staff + trees, or glowing stars + thin script).
  Uses the image-generation/editing model to paint the doodles naturally with the chosen reference
  as style guide, then runs scripts/restore_original.py to restore every non-doodle pixel and all
  faces back to the exact original photograph. Includes a pure-script fallback (make_doodle.py) for
  text touch-ups or offline rendering. Use for requests like 「给照片加圣诞涂鸦」,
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
   - **Reference-native elements (11 types, from the 8 templates):** white house outline, cotton mitten
     frame, coloured crayon rings, music notes / five-line staff, bokeh snowfall, snowflakes, stars,
     fuzzy dots, asterisks / crosses / tiny rings / pen curls, hand-drawn heart, crayon Christmas tree.
   - **Core Christmas extras (ONLY 4 allowed, off by default, max 1–2 only when requested):**
     `santa_hat` (fluffy red-white Santa hat), `gift` (crayon gift box), `candy_cane` (red-white candy
     cane), `snowman` (simple white snowman).
   - **STRICTLY FORBIDDEN:** anything outside the whitelist above (no reindeer, antlers, gingerbread men,
     cocoa mugs, bells, stockings, wreaths, fairy lights, hanging baubles, scarves, holly, cartoon
     characters, emojis, 3D glossy stickers, or improvised props).
3. **Never stack conflicting elements:**
   - Never put a Santa hat on top of a frame template (`house` or `mitten`).
   - Never cover faces, eyes, or key props (such as a flower bouquet or a pet's face).
4. **Match the template to the photo's framing (never force a frame onto a close-up):**
   - **Close-up / half-body portrait** (subject > 45% width, or head near the top `y0 < 0.25`, e.g.
     selfie, holding flowers, café portrait): **ONLY** pick `snowfall`, `confetti`, or `starry` (or
     `rings` only if clear torso + space on both sides). **FORBIDDEN**: `mitten`, `house`, `poem`.
   - **Medium / full-body subject in an open scene**: all 8 templates work; `house`, `mitten`, `rings`,
     `notes`, `poem`, and `starry` shine here.
5. **Shaky hand-drawn lettering (中等手写抖动):** text MUST look scribbled with a finger/crayon on a
   phone screen — slightly wavy/shaky stems, uneven letter heights, bouncing baselines, gentle random
   tilt, fibrous brush strokes (like `ref_6_confetti` and `ref_7_poem`). Never neat computer fonts or
   smooth calligraphy. For guaranteed shaky hand-drawn texture (or Chinese text), ask the image model for
   `No text or letters.` and stamp the text afterwards with `scripts/make_doodle.py` (which applies a
   two-scale elastic hand-tremor warp + monoline brush automatically).

## The 8 looks (1 per reference — pick ONE)

| `look` | Reference file | What it draws (nothing more!) | Best for |
|---|---|---|---|
| `house` | `assets/style-refs/ref_1_house.jpg` | white marker house outline framing the subjects (+chimney smoke, window, door), 2–3 sketchy stars with red zig-zag, tiny `*` `x` (no text) | full-body 1–3 people/pet standing with generous margin on left, right, and top |
| `mitten` | `assets/style-refs/ref_2_mitten.jpg` | giant soft white cotton mitten around the subjects + blue knitted cuff, ~6 airbrushed blue polka dots & white dots (off clothes), 1 blue snowflake, 1 white heart with caps text | small/medium full-body subjects in an open landscape (never close-ups) |
| `rings` | `assets/style-refs/ref_3_rings.jpg` | 5–6 thin irregular fluffy crayon rings wrapped round the body (back half hidden behind people, front half in front), 3 white snowflakes on the rings, 1 blue crayon phrase (`&` in white) | upright person or hugging couple with space on both sides of the body |
| `notes` | `assets/style-refs/ref_4_notes.jpg` | loose trail of white glowing music notes rising from a raised hand/mouth, 1 bottom line of chalk text + 3 blue asterisks | someone singing, throwing snow, or raising a hand with empty sky above |
| `snowfall` | `assets/style-refs/ref_5_snowfall.jpg` | soft bokeh snowflakes of varied sizes, 2–3 pale glowing 6-point stars, 1 short chalk title (`first snow` / `初雪`) + tiny snowflake & yellow ring | close-up portraits, indoor/night/flash shots |
| `confetti` | `assets/style-refs/ref_6_confetti.jpg` | 1 short blue crayon phrase in open space, ~8 tiny pastel fuzzy dots, 2 small crayon snowflakes, 1 small yellow star | calm open scenes OR close-up portraits with one clean empty area |
| `poem` | `assets/style-refs/ref_7_poem.jpg` | stacked pink fluffy single words (mixed case like `WinTer / SNow / LOVE`), pink asterisks, white wavy music staff with coloured notes, 2 blue crayon Christmas trees in bottom corners | small full-body subjects + large empty sky/snow (never close-ups) |
| `starry` | `assets/style-refs/ref_8_starry.jpg` | 6–9 soft glowing pale-yellow stars in the upper space, delicate thin white script words with pen curls near each person | open landscape or portrait with clean upper space |

## Workflow (default: image model + original restoration)

1. **Inspect the photo.** Open it and note:
   - framing (close-up/half-body vs. full-body with open background),
   - subject positions and faces,
   - where clean empty space sits (sky, snow, plain wall),
   - lighting/mood (bright snowy outdoor vs. warm indoor vs. night/flash).
2. **Pick ONE look** from the table above (strictly honour the close-up vs. full-body rule). If the
   user named a reference ("像第三张那样" → `rings`) or requested specific Christmas motifs ("加个圣诞帽"),
   follow their request while keeping everything else sparse.
3. **Choose short handwritten text** (if the look uses text; skip for `house` unless requested):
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
   - **clean text & shapes:** no garbled letters, no weird extra limbs/artifacts, no doodle blocking a face;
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
