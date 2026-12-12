# Image model: extra line-art motifs

Use the image model **only** to draw a single extra motif the shape library does not have
(reindeer, sleigh, gingerbread man, mittens pair, a cat or dog silhouette, a landmark, a cup of cocoa ...).
The model never sees or edits the user's photo. The script then turns the drawing into the same brush.

## Prompt template

```
A single simple hand-drawn doodle of {MOTIF}. Continuous white monoline outline only, uniform line
thickness, on a pure flat black background. Childlike naive line drawing, no fill, no shading,
no color, no text, no border, centered with generous margin. Square 1:1.
```

Examples for `{MOTIF}`: `a cute reindeer, standing, side view` · `a cute little sleigh carrying a gift box`
· `a gingerbread man waving` · `a steaming mug of hot cocoa` · `a sitting cat seen from behind`.

Tips:
- Ask for **one** motif per image; keep it simple (the brush adds fibres, fine detail turns to fuzz).
- If the model returns black lines on white, or a transparent PNG, that's fine too: the importer detects it.
- If the outline is broken or has filled areas, regenerate once; filled blobs become skeleton scribbles.

## Using it

```json
{"type": "image", "src": "/abs/path/reindeer.png", "box": [0.04, 0.6, 0.3, 0.94],
 "brush": "fluffy", "color": "#ffffff"}
```

- `box` is the area the drawing is fitted into (aspect kept). Put it in free space, next to the subjects,
  never over a face.
- Brush/colour should follow the look: white `fluffy` for mitten/rings looks, white `marker` for the house
  look, `crayon` in blue/red/green for confetti/poem looks.
- `"flip": true` mirrors it (e.g. make the reindeer face the people).

`examples/lineart_reindeer.jpg` is a ready-made sample to try the importer.
