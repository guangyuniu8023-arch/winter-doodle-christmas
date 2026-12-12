---
name: winter-doodle-christmas
description: >-
  Add hand-drawn winter / Christmas doodles on top of any photo, in one consistent
  "fluffy crayon + white marker" sticker-app look (毛绒笔/蜡笔/马克笔/粉笔点/柔光):
  frames such as a white house outline or a giant mitten around the people, coloured
  crayon rings wrapped round the subject, music-note trails, bokeh snowfall, glowing stars,
  stacked pink fluffy words, blue crayon handwriting, snowflakes, Christmas trees, gifts,
  candy canes, bells, stockings, snowmen and Santa hats. The photo is kept pixel-exact; all
  doodles are drawn by the bundled Python scripts. An image-generation model is only used,
  optionally, to draw extra line-art motifs that the library does not have (e.g. a reindeer),
  which the script then redraws with the same brush; or, in an optional mode, to paint the doodles
  onto the photo, after which a script restores every non-doodle pixel (and all faces) from the original. Use for requests like 「给照片加圣诞涂鸦」,
  「加和参考图一样的笔触和圣诞小元素」, 「冬日手绘涂鸦」, "add Christmas doodles to my photo".
license: "MIT"
---

# Winter Doodle Christmas

Turns a photo into a hand-doodled winter/Christmas post like the 8 reference images in
[assets/style-refs/](assets/style-refs/). **The photo is never repainted**: every stroke is rendered by
`scripts/make_doodle.py` (numpy + OpenCV + Pillow) and composited on top; at most a gentle colour grade
is applied. That is what keeps faces and details intact and keeps the brush identical across photos.

Requirements: `python3` with `pillow numpy opencv-python-headless scikit-image` (+ optional `onnxruntime`,
see `requirements.txt`).
`<skill>` below means this skill's folder.

## The visual language (what must stay the same on every photo)

| Brush | Look | Used for |
|---|---|---|
| `fluffy` 毛绒笔 | thin core + dense short soft fibres, faint glow | crayon rings, pink words, asterisks |
| `cotton` 棉花笔 | cloudy soft white line, speckled edge, misty glow | mitten outline, white snowflakes, white dots |
| `airbrush` 喷枪 | sprayed fill with soft speckled edge, slightly transparent | blue polka dots, pastel confetti dots, Santa hat |
| `crayon` 蜡笔 | thin grainy wax line with tiny fibres | blue/colour handwriting, trees, snowflakes, Christmas items |
| `marker` 马克笔 | clean opaque white line | house outline, music notes, asterisks |
| `sketch` 草稿线 | thin pen line drawn twice, polygon edges overshoot | stars with a red zig-zag, heart, staff, script notes |
| `chalk` 粉笔点 | broken sparkly dotted line with glow | short titles 初雪 / 送给我身处冬天的朋友 |
| `glow` 柔光 | blurred light shape | yellow stars, pale six-point stars |

Handwriting is **written with the brush**: the font (default `kid` = Coming Soon, a thin childlike print)
is rendered, skeletonised to a single centre line and redrawn with the brush's nib, so letters get the
same fibres/grain as the other doodles. Letter spacing is loosened and the `poem` look uses kid-style
mixed case (`WinTer SNow LOVE`).

**Depth / occlusion:** the `rings` look wraps rings round the body: the far half of each ring is hidden
behind the people and drawn a little fainter, the near half passes in front (like ref 3). The subject
mask comes from the bundled U²-Net-p model (`scripts/segment.py`, onnxruntime or OpenCV DNN, GrabCut
fallback) restricted to your `subjects` boxes, so accurate subject boxes matter. `--mask person.png`
overrides it. Any element can also use `"behind_subject": true`.

Palette: white, sky blue `#5b9be6`, pink `#e8679a`, grass green `#45bf55`, butter yellow `#f3df55`,
red `#e0464f`, pastels for confetti. Doodles are naive and childlike, a little wobbly, never vector-perfect.
Light ink on a light background automatically gets a faint cool shadow so it stays readable.

## Looks (one per reference)

| `look` | Reference | What it draws | Best for |
|---|---|---|---|
| `house` | ref 1 | big white marker house framing the subjects (+chimney smoke, window, door), sketchy stars with red scribble, `*` `x` | 1-3 people/pet standing, full body, space above |
| `mitten` | ref 2 | giant white cotton mitten around the subjects with blue airbrushed knit cuff, blue airbrushed polka dots, blue snowflake, heart with caps text | small/medium subjects in an open scene |
| `rings` | ref 3 | 5-6 irregular colour fluffy rings wrapped round the body (far half hidden behind the people), white cotton snowflakes on the rings, blue crayon text (`&` in white) | one person or a hugging couple, upright, large in frame |
| `notes` | ref 4 | white music-note trail rising from a hand/mouth, one line of chalk text at the bottom, blue asterisks | someone singing, throwing snow, raising a hand |
| `snowfall` | ref 5 | icy-blue grade, bokeh snow, pale glowing six-point stars, short chalk title (初雪), tiny yellow ring | night/flash/dusk shots, close portraits |
| `confetti` | ref 6 | big blue crayon text, pastel fuzzy dots, crayon snowflakes, yellow star | wide calm scenes with one big empty area |
| `poem` | ref 7 | dreamy pastel grade, stacked pink fluffy words, pink asterisks, music staff "WINTER SNOW" with coloured notes, blue crayon Christmas trees | small subjects + big sky/snow |
| `starry` | ref 8 | soft glowing yellow stars in the sky, thin white script text with pen curls over each person | two people standing apart, landscape |

Combine at most two: the first is the **primary** look (it owns the text); a second look only adds its
decoration. Good pairs: `notes,snowfall`, `rings,confetti`, `house,starry`, `mitten,snowfall`, `poem,starry`.

## Workflow

1. **Look at the photo** (open it). Then make a coordinate grid; it also outlines detected faces in green:
   ```bash
   python3 <skill>/scripts/make_doodle.py PHOTO --grid /tmp/grid.jpg
   ```
   Open the grid and read, in normalised 0-1 coordinates `x0,y0,x1,y1`:
   - `subjects`: one box per person/pet, head to feet (include raised arms). **Always provide these**;
     auto-detection only works for frontal faces and misses backs of heads and pets. They also gate the
     subject mask used for ring occlusion, so keep them tight but complete.
   - `hats` (optional): head boxes for Santa hats (only for heads seen from the front or side).
   - `anchor` (optional, `notes`): the point the notes rise from (a raised hand, a mouth).
2. **Pick 1-2 looks** from the table, from what the photo offers: the pose, the subject size, and where the
   empty sky/snow/wall is. Use what the user asks for if they name a reference ("像第三张那样" → `rings`).
3. **Write the handwritten text** yourself, unless the user gave text (then use it verbatim):
   short English, warm and a little playful, 2-8 words per line, matching the scene:
   `Have fun, be silly\n&\nkeep warm`, `WOULD LIKE TO\nSPEND THIS\nWINTER\nWITH YOU`,
   `Winter\nSnow\nLove\nWhite\ndream`, `first snow`, `Merry little\nChristmas`.
   - `poem`: one word per line, 4-6 lines. `starry`: one 3-line block per person, separated by `|`.
   - `mitten`: caps, 3-5 short lines (goes inside the heart). `house`: no text by default.
   - Chinese is supported (auto font 龙藏体) and works best for `notes` / `snowfall` titles.
   - `"text": ""` means no text.
4. **Choose Christmas extras** (`extras`, 1-3 items, optional): `tree gift candy_cane bell stocking
   snowman santa_hat ornament star snowflake`. They are placed in free space, in the look's brush. Items
   that find no free space are skipped (a message is printed); place them by hand as elements instead.
5. **Write a spec and render 2-3 variants:**
   ```json
   {
     "look": ["rings", "confetti"],
     "subjects": [[0.31, 0.47, 0.52, 0.91], [0.46, 0.48, 0.69, 0.91]],
     "text": "Have fun, be silly\n&\nkeep warm",
     "extras": ["gift", "candy_cane"],
     "hats": [],
     "grade": "auto"
   }
   ```
   ```bash
   python3 <skill>/scripts/make_doodle.py PHOTO -o OUT.png --spec spec.json --variants 3
   ```
   Each output `OUT_n.png` comes with `OUT_n.spec.json`: the fully resolved list of elements.
6. **Check every variant visually (mandatory)** and pick the best. Fix problems by editing the
   resolved spec (move an element's `at`/`box`, change `size`, `rot`, `color`, set `"hidden": true`,
   add elements) and re-render it; it renders exactly as written, with no auto layout:
   ```bash
   python3 <skill>/scripts/make_doodle.py PHOTO -o OUT_final.png --spec OUT_2.spec.json
   ```
   Checklist:
   - no doodle covers a face or the eyes/mouth; Santa hats sit on the hair, not over the eyes;
   - frames (house, mitten, rings) visibly *surround* the subjects instead of cutting through heads;
   - rings: the far half disappears behind the body and the near half crosses in front of it;
   - all text is readable and not clipped at the edge; nothing collides with other text;
   - not too crowded: keep the photo the star (roughly 10-25 doodles in total);
   - the brush family stays consistent (don't mix more than 3 brushes besides the frame).
7. **Optional: a motif that is not in the library** (reindeer, sleigh, gingerbread man, a pet's
   silhouette, a landmark ...). Generate it with the image model as white line art on black using the
   prompt in [references/imagegen-lineart.md](references/imagegen-lineart.md), then add an element:
   ```json
   {"type": "image", "src": "/abs/reindeer.png", "box": [0.06, 0.62, 0.3, 0.9],
    "brush": "fluffy", "color": "#ffffff"}
   ```
   The script extracts the lines, thins them to a skeleton and redraws them at the library's stroke width
   with the chosen brush, so it matches the other doodles. **Never** ask the image model to edit or redraw
   the photo itself.
8. **Deliver** the final PNG (full resolution, same size as the input) and mention the looks, the text and
   the extras used. Offer one alternative variant if two were close.

## Optional mode B: the image model paints, the script restores the photo

Only when the user asks for it (or wants doodles that wrap round things the script can't model, such as
a hat following the hair or a scarf round a neck). The image model edits the photo using the matching
reference image(s) as style references; then

```bash
python3 <skill>/scripts/restore_original.py PHOTO MODEL_EDIT.png -o OUT.png --subjects "x0,y0,x1,y1;..."
```

aligns the edit to the original, cancels its colour drift, keeps only the doodle strokes (strong connected
differences, stricter on the people), always restores faces, and writes `OUT.mask.png` +
`OUT.check.jpg` to inspect. Faint white-on-white strokes may be dropped (`--keep` a box to force them),
and anything the model changed *under* a doodle stays changed. Prefer asking the model for no text and
adding text afterwards with mode A on top of `OUT.png`. Prompts per look, fix-up flags and warnings:
[references/ai-paint-mode.md](references/ai-paint-mode.md).

## Spec reference

Full element catalogue and every key: [references/spec-reference.md](references/spec-reference.md).
Style notes per reference image: [references/style-guide.md](references/style-guide.md).
Examples: [examples/](examples/).

CLI shortcuts (override the spec): `--look`, `--subjects "x0,y0,x1,y1;..."`, `--hats`, `--text`,
`--extras gift,bell`, `--grade none|film|soft|dreamy|icy|auto`, `--seed`, `--variants`,
`--mask person.png` (optional white-on-black subject mask for `behind_subject` / ring `wrap`).

Self-test (renders every look on a synthetic photo): `python3 <skill>/scripts/selftest.py`.
