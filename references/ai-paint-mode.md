# Image-model painting + original-photo restoration (default workflow)

The image model paints **one** fixed template from the 8 references onto the user's photo (using the
matching file from `assets/style-refs/` as a style guide), and `scripts/restore_original.py` puts the
exact original photo back everywhere outside the doodle strokes — including all faces.

## Step-by-step

1. **Inspect & diagnose first (do NOT blindly pick a default!):**
   - For a **single photo**: follow the Photo-First Decision Tree in `SKILL.md` (check framing → pose/action → empty space → lighting/mood → props to avoid) to pick **EXACTLY ONE** template and **scene-matched** text & placement.
   - For **multiple photos**: inspect ALL photos first, assign **1 distinct template & distinct text per photo** (no repeats), prioritizing the best full-body/medium upright shot for **`rings`** (and a second suitable shot for **`human_tree`**), then match the rest via the Decision Tree.
2. **Generate ONCE per photo (1 input photo = 1 final output image; never generate 2 variants):**
   Call the image-editing model with:
   - **Image 1:** the user's original photo (the base to edit),
   - **Image 2:** the single matching reference image from `assets/style-refs/` (style reference only),
   - the filled prompt below, customized with the **exact locations** of empty space, subject pose/hands, and props to avoid in THIS photo.
   Save the raw edit into `/tmp/` (never in the final deliverable folder).
3. Restore the original photo everywhere except the doodles:
   ```bash
   python3 <skill>/scripts/restore_original.py PHOTO /tmp/model_edit.png -o OUT.png \
       [--subjects "x0,y0,x1,y1;..."]
   ```
   `restore_original.py` writes **only** `OUT.png` to the target path; `check.jpg` and `mask.png` are saved
   to `/tmp/winter_doodle_debug/` (printed in JSON). Open that `/tmp/...check.jpg` internally to verify,
   and **deliver ONLY `OUT.png`** to the user.
4. Fix-ups if needed:
   - a faint doodle (e.g. pale white stroke on white snow) was missed: `--keep "x0,y0,x1,y1"` over that box,
     or lower `--hi 18 --lo 8`;
   - the model nudged an object/clothing fold and it got kept: `--drop "x0,y0,x1,y1"`;
   - faces are always forced back to the original photo; pass `--allow-face-edits` only when a doodle must
     sit on a face (rare);
   - warnings about weak alignment (`ecc < 0.8`), changed aspect ratio, or `> 35%` kept pixels mean the
     model re-framed or repainted the scene → regenerate once with a stricter prompt, or fall back to
     `scripts/make_doodle.py`.
5. **Shaky hand-drawn lettering & Chinese text:** if the model's letters look too neat/printed, or if
   the text is in Chinese, ask the model for `No text or letters.` and stamp the text onto `OUT.png`
   afterwards using `scripts/make_doodle.py` (which renders every glyph through an elastic hand-tremor
   warp + monoline brush for authentic shaky crayon/fluffy handwriting).

## Prompt template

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

## The 8 fixed templates (pick ONE row — `rings` & `human_tree` preferred!)

| template | reference image | `{DOODLES}` |
|---|---|---|
| `rings` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **signature colourful fluffy rings (match ref_3_rings closely!):** 5–6 confident, smooth, hand-drawn fuzzy wool/crayon orbits in dusty pink, grass green, magenta pink, butter yellow, sky blue and white wrapping cleanly all the way around the subject(s) from chest down to feet — every loop completes smooth rounded U-turns on BOTH the left and right sides (never broken wavy noodles or squiggly lines), with subtle hand-drawn imperfection (slightly varied gentle slant of ~2–6° mostly tilting slightly up-right, tiny natural left/right asymmetry so no two loops look cloned), thin airy semi-transparent furry line with a soft coloured outer glow, crisp 3D wrap occlusion (back arc fades behind the body, front arc sweeps smoothly across the front), plus 3 crisp fluffy white snowflakes with tiny dot accents perched on the loops |
| `human_tree` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **signature "human Christmas tree" (same fuzzy glowing loop texture as ref_3_rings):** 5–6 confident, smooth, hand-drawn fuzzy crayon orbits in grass green, soft pink, butter yellow, sky blue and white wrapping cleanly around the subject(s) from shoulders down to feet — each loop completes smooth rounded U-turns on both left and right sides (never wiggly noodles) with subtle ~2–6° casual tilt and slight left/right asymmetry, overall tapering narrower near the shoulders and wider toward the feet in a playful conical Christmas-tree silhouette, crisp 3D wrap occlusion (back arc hidden behind the body, front arc sweeping smoothly across the front), **one soft glowing pale-yellow hand-drawn fuzzy star floating lightly above the head** as a tree topper, plus 2–3 crisp fluffy white snowflakes and 3–4 tiny soft red/yellow fuzzy dots perched along the loops |
| `mitten` | `assets/style-refs/ref_2_mitten.jpg` | a giant soft cloudy-white fluffy outline of a mitten framing the subject(s) with a blue knitted cuff at the bottom edge, 5–6 soft airbrushed blue polka dots and 4–5 small white fuzzy dots inside the empty space of the mitten (not on the people's clothes), one blue fluffy snowflake, and one sketchy white heart outline in an empty upper corner |
| `notes` | `assets/style-refs/ref_4_notes.jpg` | a loose upward trail of 7–9 small glowing white hand-drawn music notes rising from {HAND/MOUTH} into the empty upper space, plus 3 tiny blue crayon asterisks near the bottom |
| `snowfall` | `assets/style-refs/ref_5_snowfall.jpg` | soft out-of-focus white bokeh snowflakes of varied sizes drifting gently across the frame (keeping the face completely clear), 2–3 pale glowing six-pointed stars in the upper corners, plus one tiny snowflake doodle and a tiny yellow circle next to the title |
| `confetti` | `assets/style-refs/ref_6_confetti.jpg` | 6–8 tiny soft pastel fuzzy dots (pink, green, yellow, blue) lightly scattered in empty areas, 2 small crayon snowflakes (green and blue), and 1 small fuzzy pale-yellow star |
| `poem` | `assets/style-refs/ref_7_poem.jpg` | stacked pink fluffy hand-lettered single words (playful mixed case like `WinTer / SNow / LOVE`) in the open sky surrounded by a few tiny pink asterisks and dots, a delicate wavy white five-line music staff flowing gently away from the subject(s) with one green note and one blue treble clef, and two small blue crayon Christmas trees in the bottom corners |
| `starry` | `assets/style-refs/ref_8_starry.jpg` | 6–8 soft glowing pale-yellow five-pointed stars scattered in the upper empty space, plus delicate thin white pen curls and a few tiny white pin-prick stars near the subject(s) |

## Closed Christmas extras whitelist (ONLY 4 allowed; omit by default!)

Only append **at most 1–2** of these 4 motifs when the user asks for Christmas elements (all drawn in
the exact same naive fluffy-crayon / cotton-marker brush, never glossy or 3D):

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
