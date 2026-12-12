# Optional mode B: the image model paints, the script restores the photo

Default is **mode A** (`make_doodle.py`): every doodle is drawn by code and the photo is untouched.
Use mode B only when the user asks for it, or wants doodles that interact with the scene in ways the
script can't do (a hat that follows the hair, a scarf wrapped round a neck, doodles tucked behind
objects other than the people). Mode B costs one image-model call per attempt and is less predictable.

## Workflow

1. Read the photo and pick the look(s) exactly as in mode A (subjects, text, extras).
2. Call the image model in **edit mode** with:
   - image 1: the user's photo (the base to edit),
   - image 2 (and optionally 3): the matching reference(s) from `assets/style-refs/` as *style* references,
   - the prompt below, filled in.
3. Save the model output, then restore the original photo everywhere except the doodles:
   ```bash
   python3 <skill>/scripts/restore_original.py PHOTO MODEL_EDIT.png -o OUT.png \
       --subjects "x0,y0,x1,y1;..."
   ```
   Read the printed JSON and **open `OUT.check.jpg`** (original | aligned model edit | result | red = kept
   model pixels).
4. Fix-ups:
   - a doodle is missing (typically white strokes on a white background): `--keep "x0,y0,x1,y1"` over it,
     or lower `--lo` / `--hi` (e.g. `--hi 18 --lo 8`);
   - the model altered something that is now kept (a changed sleeve, a moved leg): `--drop "x0,y0,x1,y1"`;
   - faces are always restored from the original; use `--allow-face-edits` only for doodles that must
     touch a face (rare: e.g. painted cheeks the user asked for);
   - warnings about weak alignment, a changed aspect ratio, or more than 35 % kept pixels mean the model
     re-framed or repainted the photo: regenerate (stricter prompt) or fall back to mode A.
5. Optional finishing pass with mode A on top of the restored image: text, extra snowflakes, a reindeer
   line-art, etc. (`make_doodle.py OUT.png -o FINAL.png --spec extra.json` with only `elements`).
   This is the recommended way to get **text**: ask the model for no text and let the script write it
   (models misspell, especially Chinese).

## Prompt template

```
Edit the first image. Keep the photograph exactly as it is: same framing, same people, same faces,
expressions, clothes, colours, lighting and background. Do not redraw, retouch, restyle, recolour,
crop or resize anything. Only ADD hand-drawn doodles on top, in the doodle style of the reference
image(s): naive, childlike phone sticker-app doodles drawn with a fluffy crayon / soft marker brush,
slightly wobbly lines with soft fibrous edges.
Doodles to add: {DOODLES}.
Do not cover any face. {TEXT_RULE} Same aspect ratio and resolution as the input.
```

`{TEXT_RULE}`: `No text or letters.` (recommended, add text with the script), or
`Handwrite the words "{TEXT}" in {COLOUR} crayon in the empty {AREA}.`

`{DOODLES}` per look (adapt counts/positions to the photo; name where things go):

| look | reference | {DOODLES} |
|---|---|---|
| house | ref_1_house | a big white marker outline of a little house drawn around the people, roof above their heads, walls running off the bottom edge, a chimney with a small smoke loop, a small window and door; 2-3 sketchy white star outlines with a little red zig-zag inside, a few tiny white asterisks and crosses in the sky |
| mitten | ref_2_mitten | a giant soft white fluffy outline of a mitten around the people with a blue knitted cuff at the bottom, 6-7 airbrushed blue polka dots and small white fuzzy dots inside it, one blue fluffy snowflake |
| rings | ref_3_rings | 5-6 thin fluffy crayon rings in pink, green, pink, yellow, blue and white wrapped around the people from chest to feet (the far half of each ring goes behind their bodies, the near half passes in front), three fluffy white snowflakes on the rings, a few pastel fuzzy dots |
| notes | ref_4_notes | a trail of 8-10 small white music notes rising from {HAND/MOUTH} into the sky, three small blue crayon asterisks near the bottom |
| snowfall | ref_5_snowfall | soft bokeh snowflakes of many sizes falling over the whole picture, two or three pale-blue soft six-pointed stars, a small snowflake doodle and a tiny yellow ring |
| confetti | ref_6_confetti | scattered pastel fuzzy dots (pink, green, yellow, blue), two crayon snowflakes (green and blue), a small yellow fuzzy star |
| poem | ref_7_poem | pink fluffy asterisks and small dots in the sky, a white wavy five-line music staff flowing out from the people with a green note, a blue treble clef and a yellow note on it, two blue crayon Christmas trees in the bottom corners |
| starry | ref_8_starry | 8-10 soft glowing pale-yellow stars over the sky and mountains, thin white pen curls and tiny white stars around each person |

Christmas extras can be appended in the same words: `a fluffy red Santa hat sitting on {PERSON}'s head
(not covering the eyes)`, `a small red-and-white candy cane`, `a little gift box with a yellow ribbon`,
`a small snowman`, `a golden bell with a red bow`, `a red stocking`.
