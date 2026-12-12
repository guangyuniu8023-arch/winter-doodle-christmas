# Image-model painting + original-photo restoration (default workflow)

The image model paints **one** restrained look onto the user's photo (using the matching reference from
`assets/style-refs/` as a style guide), and `scripts/restore_original.py` puts the exact original photo
back everywhere outside the doodle strokes — including all faces.

## Step-by-step

1. Inspect the photo and choose **ONE single look** matching its framing (see `SKILL.md` restraint rules:
   close-up/half-body portraits → `snowfall`, `confetti`, or `starry`; never `mitten`, `house`, or `poem`).
2. Call the image-editing model with:
   - **Image 1:** the user's original photo (the base to edit),
   - **Image 2:** the single matching reference image from `assets/style-refs/` (style reference only),
   - the filled prompt below.
3. Restore the original photo everywhere except the doodles:
   ```bash
   python3 <skill>/scripts/restore_original.py PHOTO MODEL_EDIT.png -o OUT.png \
       [--subjects "x0,y0,x1,y1;..."]
   ```
   Read the JSON summary and **open `OUT.check.jpg`** (`original | aligned model edit | result | kept model pixels`).
4. Fix-ups if needed:
   - a faint doodle (e.g. pale white stroke on white snow) was missed: `--keep "x0,y0,x1,y1"` over that box,
     or lower `--hi 18 --lo 8`;
   - the model nudged an object/clothing fold and it got kept: `--drop "x0,y0,x1,y1"`;
   - faces are always forced back to the original photo; pass `--allow-face-edits` only when a doodle must
     sit on a face (rare);
   - warnings about weak alignment (`ecc < 0.8`), changed aspect ratio, or `> 35%` kept pixels mean the
     model re-framed or repainted the scene → regenerate once with a stricter prompt, or fall back to
     `scripts/make_doodle.py`.
5. For **Chinese text** (or if the model misspelled English text): ask the model for `No text or letters.`
   and stamp the text onto `OUT.png` afterwards with `scripts/make_doodle.py` (`elements: [{"type": "text", ...}]`).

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
Do not cover any face or key prop. {TEXT_RULE} Do not add any extra Christmas items not listed above.
Keep the exact aspect ratio and framing of the first image.
```

`{TEXT_RULE}`:
- English phrase: `Handwrite "{TEXT}" in {COLOUR} {BRUSH} in the empty {AREA}.`
- No text (for `house`, or when adding Chinese text afterwards by script): `No text or letters.`

## `{DOODLES}` per look (pick ONE row)

| look | reference image | `{DOODLES}` |
|---|---|---|
| `house` | `assets/style-refs/ref_1_house.jpg` | a big clean white marker outline of a simple little house drawn around the subject(s), roof comfortably above their heads, walls running down to the bottom edge, a small chimney with a tiny smoke loop, a tiny window and door; 2–3 sketchy white star outlines with a small red zig-zag inside in the empty corners, plus 3–4 tiny white asterisks and crosses |
| `mitten` | `assets/style-refs/ref_2_mitten.jpg` | a giant soft cloudy-white fluffy outline of a mitten framing the subject(s) with a blue knitted cuff at the bottom edge, 5–6 soft airbrushed blue polka dots and 4–5 small white fuzzy dots inside the empty space of the mitten (not on the people's clothes), one blue fluffy snowflake, and one sketchy white heart outline in an empty upper corner |
| `rings` | `assets/style-refs/ref_3_rings.jpg` | 5–6 thin irregular fluffy crayon rings in pink, green, pink, yellow, blue and white loosely spiralling around the subject(s) from chest to feet (the back half of each ring goes naturally behind their bodies, the front half passes in front), plus 3 soft fluffy white snowflakes sitting on the rings |
| `notes` | `assets/style-refs/ref_4_notes.jpg` | a loose upward trail of 7–9 small glowing white hand-drawn music notes rising from {HAND/MOUTH} into the empty upper space, plus 3 tiny blue crayon asterisks near the bottom |
| `snowfall` | `assets/style-refs/ref_5_snowfall.jpg` | soft out-of-focus white bokeh snowflakes of varied sizes drifting gently across the frame (keeping the face completely clear), 2–3 pale glowing six-pointed stars in the upper corners, plus one tiny snowflake doodle and a tiny yellow circle next to the title |
| `confetti` | `assets/style-refs/ref_6_confetti.jpg` | 6–8 tiny soft pastel fuzzy dots (pink, green, yellow, blue) lightly scattered in empty areas, 2 small crayon snowflakes (green and blue), and 1 small fuzzy pale-yellow star |
| `poem` | `assets/style-refs/ref_7_poem.jpg` | stacked pink fluffy hand-lettered words in the open sky surrounded by a few tiny pink asterisks and dots, a delicate wavy white five-line music staff flowing gently away from the subject(s) with one green note and one blue treble clef, and two small blue crayon Christmas trees in the bottom corners |
| `starry` | `assets/style-refs/ref_8_starry.jpg` | 6–8 soft glowing pale-yellow five-pointed stars scattered in the upper empty space, plus delicate thin white pen curls and a few tiny white pin-prick stars near the subject(s) |

Only append an extra Christmas motif when it fits the photo or the user requests a Christmas vibe —
and keep the total composition just as sparse as the 8 references (**1 hero idea + at most 1–2 small
accents, never piling multiple motifs together**).

## Extended Christmas element library (strictly same doodle brush!)

Every Christmas motif below MUST be drawn in the **exact same naive, slightly wobbly fluffy-crayon /
cotton-marker / soft-glow aesthetic** as `assets/style-refs/` — **never** glossy 3D, photorealistic
props, polished vector clip art, or harsh neon colours. Keep colours slightly soft/chalky (strawberry
red, grass/pine green, butter yellow, sky blue, warm cream-white, soft pink).

### A. Christmas hero ideas (can replace the main motif of a look for a stronger Christmas feel)

| motif | best for | style-locked prompt phrase |
|---|---|---|
| **Christmas fairy lights** (彩灯串) | close-up portraits, warm indoor/night shots, or wrapping around upright subjects | `a delicate hand-drawn crayon string of Christmas fairy lights draped gently across the top edge (or loosely spiralling around the subject like the rings), with small soft-glowing warm yellow, red, green, and pink fuzzy light bulbs` |
| **Hand-drawn wreath frame** (手绘圣诞花环框) | full-body or medium shots with margin (Christmas cousin of `mitten`/`house`) | `a naive, slightly wobbly pine-green crayon wreath outline framing the subject(s), dotted with a few tiny red fluffy berries and a simple red crayon bow at the top` |
| **Hanging baubles** (顶部垂挂彩球) | close-up portraits with empty space at the top | `2–3 simple hand-drawn crayon Christmas baubles hanging from thin uneven white marker strings along the top edge (strawberry red, sky blue, butter yellow with simple zig-zag stripes), leaving the face completely clear` |
| **Reindeer antlers / Santa hat** (手绘鹿角 / 圣诞帽) | front/side portraits (never combined with `house`/`mitten`/`wreath`) | `a naive fluffy red-and-white crayon Santa hat sitting lightly on the person's head (not covering the eyes)` OR `a pair of playful brown crayon reindeer antlers doodled lightly above the person's head with two tiny glowing stars` |
| **Cozy doodle scarf** (手绘围巾) | half-body portraits | `a loose, playful red-and-green crayon striped scarf doodled softly around the neck with fluffy fibrous edges` |

### B. Small Christmas accents (pick at most 1–2 in empty corners/ground, same brush as the chosen look)

- **Christmas tree (`tree`)**: `a naive zig-zag blue or pine-green crayon Christmas tree with tiny white dots and a small glowing yellow star on top`
- **Candy cane (`candy_cane`)**: `one small hand-drawn white-and-red striped fluffy crayon candy cane`
- **Gift box (`gift`)**: `one small wobbly crayon gift box with a loose yellow ribbon bow`
- **Christmas stocking (`stocking`)**: `one small hand-drawn red crayon stocking with a fluffy cotton-white cuff`
- **Bell (`bell`)**: `one small butter-yellow crayon Christmas bell with a tiny red bow`
- **Snowman (`snowman`)**: `one tiny naive white marker/cotton snowman with an orange carrot nose and tiny red crayon scarf`
- **Reindeer (`reindeer`)**: `one simple childlike white or brown crayon outline doodle of a little reindeer standing in the corner`
- **Gingerbread man (`gingerbread`)**: `one tiny warm-brown crayon gingerbread man outline with little white cotton dots`
- **Hot cocoa mug (`cocoa`)**: `one tiny hand-drawn crayon mug with 2–3 wispy white marker steam curls`
- **Holly / mistletoe (`holly`)**: `a tiny pair of green crayon holly leaves with 3 red fuzzy berry dots next to the handwritten text`

### Restraint reminder for Christmas requests

- **Good (restraint = reference quality):** `snowfall` bokeh + 1 fluffy Santa hat + short `"Merry Christmas"` · OR · top hanging crayon baubles + 4–5 tiny pastel dots + `"stay cozy"` · OR · `rings` replaced by glowing Christmas fairy lights + 2 white snowflakes.
- **Bad (never do this):** Santa hat + mitten frame + snowfall + candy cane + gift box + bells all on one photo.

