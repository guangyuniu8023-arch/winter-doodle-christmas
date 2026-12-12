# Spec reference

All coordinates are **normalised** to the photo: `x` and `y` run 0 → 1 from the top-left corner.
All `size` values are fractions of the photo's **short side** (`u = min(W, H)`); for centred shapes `size`
is the radius, so a shape is about `2 × size` across. Colours are hex strings.

## Top-level keys

| key | type | meaning |
|---|---|---|
| `look` | string or `"auto"` | ONE template from 14 unified looks: `rings human_tree santa_cozy ribbon_bow garland polaroid_doodle snow_globe candy_frame snowfall starry confetti notes mitten poem` (prefer `rings` / `human_tree` for solo full-body & legs-visible shots). |
| `subjects` | list of `[x0,y0,x1,y1]` | people / pets, head to feet. Strongly recommended. Default: derived from detected faces. |
| `faces` | list of boxes | override face detection (faces are never covered by auto-placed doodles). |
| `hats` | list of head boxes | optional (omit by default): puts a Santa hat on each head; never combine with `mitten`/`human_tree`. |
| `anchor` | `[x, y]` | where the `notes` trail starts (hand / mouth). |
| `text` | string | handwritten text, `\n` = new line, `""` = none, `|` separates per-person blocks in `starry`. |
| `extras` | list | optional (omit by default): strict whitelist of 4 core Christmas extras (`santa_hat gift candy_cane snowman`) + template basics (`tree star snowflake`). |
| `grade` | string | `auto` (per look) / `none` / `film` / `soft` / `dreamy` / `icy`. |
| `elements` | list | explicit elements (below). With a look they are added on top; their space is reserved first. |
| `seed` | int | layout + jitter seed. |

A resolved spec written by the script (`OUT.spec.json`) has `"look": null`, `applied_looks` and a full
`elements` list; feeding it back renders exactly those elements (no auto layout).

## Common element keys

| key | default | meaning |
|---|---|---|
| `type` | – | see catalogue |
| `at` | – | centre `[x, y]` (centred shapes, text) |
| `box` | – | `[x0,y0,x1,y1]` (house, mitten, image) |
| `size` | – | radius as fraction of short side; for `text` it is the font size |
| `brush` | `fluffy` | `fluffy cotton airbrush crayon marker sketch chalk glow` |
| `color` | `#ffffff` | main colour |
| `accent`, `accent2` | main colour | secondary colours (ribbon, cuff, scarf, ornaments ...) |
| `width` | 1.0 | stroke width multiplier |
| `rot` | 0 | rotation in degrees (clockwise) |
| `flip` | false | mirror horizontally |
| `opacity` | 1.0 | |
| `glow` | false | extra soft glow for `marker` / `sketch` / `crayon` |
| `wobble` | 1.0 | hand-jitter amount |
| `halo` | `"auto"` | faint shadow under light ink on light backgrounds; `false` to disable, `true` to force |
| `behind_subject` | false | hide where the subject mask is white (auto mask, or `--mask`) |
| `hidden` | false | skip without deleting |
| `opts` | {} | shape options (below) |
| `seed` | auto | per-element jitter seed (keeps re-renders stable) |

## Catalogue

Centred shapes (`at` + `size`):

| type | opts | notes |
|---|---|---|
| `star` / `star5` | `points` (5), `inner` (0.44), `filled`, `scribble` (red zig-zag, ref 1) | |
| `star6` | `filled` (true) | pale glowing six-point star (ref 5), use `brush: glow` |
| `sparkle` | – | 4-point twinkle |
| `asterisk` | `arms` (3 → 6 rays, 4 → 8 rays) | |
| `cross`, `dot`, `ring`, `zigzag`, `curl` | – | small marks; `curl` = pen flourish (ref 8) |
| `snowflake` | `branches` (2; 3 = dendritic, ref 2) | |
| `heart`, `balloon` | – | heart = speech frame for caps text (ref 2) |
| `note`, `notes2`, `clef` | – | music notes |
| `tree` | `star`, `ornaments` (true) | accent = top star, accent2 = ornament dots |
| `gift` | – | accent = ribbon |
| `candy_cane` | – | main = cane, accent = stripes |
| `bell` | – | accent = bow |
| `stocking` | – | accent = cuff |
| `snowman` | – | accent = nose, accent2 = scarf |
| `santa_hat` | `filled` | accent = fur band + pom-pom |
| `ornament` | – | accent = cap + zig-zag band |
| `bow` | – | airy hand-drawn ribbon bow with two loops & trailing tails |

Box shapes (`box`):

| type | opts | notes |
|---|---|---|
| `house` | `chimney`, `window`, `door` (all true), `floor` (false: walls run off the bottom) | roof eaves sit at 37 % of the box height |
| `mitten` | `cuff` (true) | thumb on the right (`flip` for left); cuff = bottom 15 %, drawn in `accent` |
| `frame` | – | loose hand-drawn sketchy diary border hugging outer edges |
| `snow_globe` | – | cloudy-white cotton circular dome seamlessly connected to crayon base (`accent`) |

Special elements:

```jsonc
// handwritten text
{"type": "text", "text": "Have fun, be silly\n&\nkeep warm", "at": [0.7, 0.2], "size": 0.05,
 "font": "kid", "brush": "crayon", "color": "#5b9be6",
 "line_colors": ["#5b9be6", "#ffffff", "#5b9be6"], "align": "center", "line_gap": 1.25, "jitter": 1.0,
 "wobble": 1.0, "monoline": true, "tracking": 1.13, "case": "kid"}
// wobble (default 1.0): two-scale elastic hand-tremor warp bending straight strokes like finger handwriting (0 = off)
// monoline (default true): skeletonise the warped glyphs and redraw them with the brush nib (width = "width")
// tracking: letter spacing factor; case "kid": random mixed case like 'WinTer SNow'
// fonts: kid (Coming Soon, default) | kid2 (Annie Use Your Telescope) | school (Schoolbell) | round (Gaegu)
//        indie (Indie Flower) | caps (thin marker caps) | script (La Belle Aurore)
//        cn (Long Cang, auto for Chinese) | cn_round (ZCOOL KuaiLe)

// coloured rings wrapped round a subject (ref 3)
{"type": "rings", "brush": "fluffy", "wrap": true, "back_opacity": 0.7, "subject_box": [0.3, 0.4, 0.7, 0.95],
 "rings": [{"y": 0.55, "cx": 0.5, "rx": 0.22, "ry": 0.02, "a0": 1.0, "sweep": 6.6, "tilt": 0.02,
            "grow": 0.06, "egg": 0.05, "egg_phase": 1.0, "drift": 0.35, "color": "#e77fb0"}]}
// wrap (default true in the look): the far half of each ring is hidden behind the subject mask
// (auto U^2-Net-p segmentation inside the spec's subjects, or --mask) and drawn at back_opacity

// music staff with text and notes (ref 7)
{"type": "staff", "from": [0.55, 0.62], "to": [0.85, 0.5], "bend": 0.12, "spacing": 0.011,
 "brush": "sketch", "color": "#ffffff", "width": 1.6, "text": "WINTER   SNOW", "font": "caps",
 "notes": [{"type": "notes2", "t": 0.3, "color": "#45bf55"}, {"type": "clef", "t": 0.6, "color": "#4a86e0"}]}

// bokeh snowfall (ref 5)
{"type": "bokeh", "count": 120, "size": [0.003, 0.045], "color": "#ffffff", "region": [0, 0, 1, 1],
 "avoid": [[0.4, 0.2, 0.6, 0.45]]}

// imported line art (from the image model or any drawing), redrawn with a library brush
{"type": "image", "src": "/abs/path/reindeer.png", "box": [0.05, 0.6, 0.3, 0.92],
 "brush": "fluffy", "color": "#ffffff", "normalize": true, "stroke": 1.0}
// normalize: skeletonise and redraw at the library stroke width (default true)
```
