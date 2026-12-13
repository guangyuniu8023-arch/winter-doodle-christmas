# Image-model guide: Track B clean winter photoshoot (+ no-Python fallback)

In a **Python-sandbox Agent environment (default)**, **ALL doodles and handwritten text are rendered
100% deterministically by `scripts/make_doodle.py`** — ZERO image-model calls for Track A, and
image-model calls for **Track B Step B1 ONLY** (generating a clean, doodle-free 35mm winter film
photoshoot base before `scripts/make_doodle.py` adds the doodles).

> Why? Asking an image model to simultaneously preserve a face, invent a snow scene, draw naive
> fluffy-crayon 3D-wrapped doodles, and spell thin handwritten text is fragile and unstable.
> Letting the image model focus **100% on the clean winter photograph** while `make_doodle.py` draws
> the doodles gives rock-solid facial likeness, zero typos, zero stray elements, and instant
> deterministic editing!

---

## Primary Use: Track B — Step B1 Clean 35mm Winter Photoshoot (NO doodles, NO text!)

Use ONLY for **Track B** photos (ID/passport photos, extreme tight headshots / 大头照, formal
office/studio shots, or scenes unsuitable for direct winter doodle overlay).

Pass **Image 1 = user's original photo** (strict face/identity anchor) and **Image 2 = chosen
`assets/style-refs/ref_*.jpg`** (35mm winter film photography tone, lighting, snow atmosphere, and
framing guide ONLY). Save output to `/tmp/wdc_base_<name>.png`, then run `scripts/make_doodle.py`
on `/tmp/wdc_base_<name>.png` to draw the doodles!

### Single Track B photo prompt

```
Create a candid, authentic 35mm winter film travel photograph starring the EXACT person(s) from the
first image.

Identity preservation (CRITICAL):
- Faithfully preserve the exact facial features, face shape, eyes, nose, lips, skin texture, age,
  gender, glasses (if worn), and natural hair color/character of the person(s) in the first image so
  they are unmistakably the same real person — NEVER turn them into a generic airbrushed AI model.
- Gently relax any stiff ID/studio expression into a warm, natural, effortless candid winter smile
  or relaxed joyful expression.

Photographic style & atmosphere (match the second image's photography ONLY):
- Match the candid Japanese/Nordic 35mm winter film aesthetic of the second image: natural overcast
  snow light or retro flash mood, subtle organic 35mm film grain, gently lifted soft shadows, muted
  clean snowy palette, genuine candid lived-in realism (NEVER glossy studio retouching, NEVER HDR,
  NEVER cheesy red-and-green mall Christmas studio props).
- Wardrobe: {WARDROBE}.
- Scene, framing, and pose: {SCENE_BLUEPRINT}.

CRITICAL EXCLUSIONS:
- Copy ONLY the photographic mood, colour grade, winter snow atmosphere, and spatial breathing room
  from the second image — NEVER copy the people from the second image.
- Output a 100% CLEAN, UNEDITED photograph: DO NOT draw ANY hand-drawn doodles, crayon rings, stars,
  snowflakes, hearts, music notes, stickers, borders, frames, or text anywhere on the image.
```

### Multiple Track B photos (`K > 1`) — Single-Call Native Multi-Image Batch Prompt

When a batch contains `K > 1` Track B photos (or when the user asks for `K` winter photoshoot
outputs from 1 ID/headshot photo) and your image tool supports generating `K` independent images in
**ONE single tool call** (`tasks[]` / `prompts[]` / `count=K` / Seedream 组图模式), pack all `K`
clean photoshoot bases into **ONE tool call** (otherwise fire parallel calls):

```
Generate {K} SEPARATE, INDEPENDENT full-frame 35mm candid winter film photographs — one standalone
output image for each assignment below. CRITICAL: Output {K} individual standalone photos (NEVER
merge them into a 2x2 collage, grid, or split-screen).

Shared rules across all {K} outputs:
- Faithfully preserve the EXACT facial identity, features, age, gender, and natural hair of the
  corresponding input person(s), gently relaxing stiff ID/studio expressions into warm candid winter
  smiles (NEVER generic airbrushed AI faces).
- Authentic candid 35mm Japanese/Nordic winter travel film look (subtle film grain, natural overcast
  snow light or retro flash, muted clean snowy palette, NEVER gaudy mall Christmas studio props).
- 100% CLEAN PHOTOGRAPHS ONLY: DO NOT draw ANY doodles, rings, stars, snowflakes, stickers, frames,
  or text anywhere on any output image.

- Output Image 1 (for Track B Input 1): Wardrobe: {WARDROBE_1}. Scene & framing: {SCENE_BLUEPRINT_1}.
- Output Image 2 (for Track B Input 2): Wardrobe: {WARDROBE_2}. Scene & framing: {SCENE_BLUEPRINT_2}.
...
- Output Image {K} (for Track B Input {K}): Wardrobe: {WARDROBE_K}. Scene & framing: {SCENE_BLUEPRINT_K}.
```

---

## Adaptive `{WARDROBE}` & `{SCENE_BLUEPRINT}` Library (matched 1-to-1 with the 8 templates)

### Adaptive `{WARDROBE}` guidance (tailor naturally to Image 1's person)

- **Female / soft style:** cozy cream or oat-white long puffer coat (or shearling winter jacket),
  soft knit beanie with pom-pom or natural windswept hair with a warm plaid wool scarf, knit
  mittens, wool skirt or light winter trousers and snow boots.
- **Male / neutral style:** charcoal or matte-black long down parka (or oatmeal wool coat), knit
  beanie or faux-fur earflap trapper hat (or natural hairstyle with a soft knit scarf), warm dark
  winter trousers and sturdy snow boots.
- **Couple / two people:** complementary cream/oat-white and charcoal/navy winter coats echoing the
  effortless tonal contrast in `assets/style-refs/`, cozy beanies/scarves, winter boots.
- *(Tip: if the person's distinctive hairstyle is key to their likeness, keep it clearly visible —
  hatless with a cozy scarf, or naturally framing the face beneath a loose knit beanie.)*

### Track B Scene Blueprints (`{SCENE_BLUEPRINT}` — clean photo ONLY, engineered for `make_doodle.py`!)

| target `make_doodle.py` look | reference image | `{SCENE_BLUEPRINT}` |
|---|---|---|
| `rings` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **Snowy pine riverbank full-body candid (4:5 or 1:1):** standing naturally upright in powdery snow along a quiet winter river bordered by tall frost-dusted pine and spruce trees; soft overcast winter daylight with gentle faded 35mm film tone; full-body or knees-down portrait centered slightly left-of-center, body naturally angled with a warm candid smile and hands casually in pockets or holding scarf; **generous uncluttered snow and riverbank breathing room on BOTH left and right sides** (and clean open white snow in the lower-right area for handwritten text). |
| `human_tree` ⭐ | `assets/style-refs/ref_3_rings.jpg` | **Snowy evergreen clearing upright full-body (4:5):** standing tall upright in fluffy snow along a peaceful winter evergreen forest path with frosted pine trees softly receding behind (subtle natural Christmas-forest serenity); natural crisp winter film daylight; full-body candid portrait centered cleanly, arms relaxed or playfully slightly out with a joyful smile; **generous clean pale sky / bright snowy headroom above the head (`top 22–28%` of frame open)** and **wide uncluttered breathing room on BOTH left and right sides** from shoulders down to snow boots so `make_doodle.py`'s conical wrap loops and floating star topper sit cleanly. |
| `snowfall` | `assets/style-refs/ref_5_snowfall.jpg` | **Blue-hour first-snow flash candid (4:5 or 1:1):** outdoors on a snowy winter twilight evening shot with nostalgic direct on-camera 35mm film flash; dreamy icy-blue winter twilight grade with light natural falling snow in the air; candid medium or 3/4-body portrait in fluffy winter coat and knit hat/scarf, smiling warmly toward camera or glancing playfully back over the shoulder; open snowy twilight background with clean uncluttered lower-left and upper corners and face clearly lit. |
| `notes` | `assets/style-refs/ref_4_notes.jpg` | **Joyful snow-toss on wide snowy meadow (1:1 or 4:5):** vast open snowy meadow with distant snow-covered mountains and small snow-roofed timber cabins along the far horizon under a soft bright overcast winter sky; full-body candid sitting or standing happily in deep fluffy snow, **raising both hands joyfully and tossing a light spray of powdery snow upward into the wide empty sky**, head tilted up smiling; generous open pale sky directly above the raised hands and clean flat white snow along the bottom edge. |
| `confetti` | `assets/style-refs/ref_6_confetti.jpg` | **Minimalist snowy-field leisure canvas (1:1 or 4:5):** expansive untouched white snowfield with distant snowy mountain peaks and tiny snow-dusted wooden cottages far along the horizon, soft airy pastel 35mm film fade; playful relaxed full-body pose sitting or lying back peacefully in the snow in the **lower third** of the frame, smiling naturally; leaving a **large, serene, completely empty expanse of clean white snow across the center and middle-upper frame**. |
| `mitten` | `assets/style-refs/ref_2_mitten.jpg` | **Wide cozy snow-valley full-body (1:1 or 4:5):** wide tranquil snow-covered valley with soft distant snow-dusted mountains under a pale muted winter sky, soft dreamy faded film tone; small-to-medium full-body candid figure(s) standing playfully in the **lower-center snow** (smiling back at camera, warming hands, or stepping lightly in snow) with **abundant uncluttered white snow and pale sky surrounding them on ALL 4 sides**. |
| `poem` | `assets/style-refs/ref_7_poem.jpg` | **Dreamy high-key pastel winter sky (4:5 or 1:1):** luminous dreamy pastel snowy plain with distant cool blue-tinted mountain ridges sitting low along the middle-lower horizon and a **vast, bright, milky-white uncluttered winter sky filling the upper 55–60% of the frame**; small full-body figure(s) standing peacefully in the lower-center snow; clean minimalist white snow in both bottom corners. |
| `starry` | `assets/style-refs/ref_8_starry.jpg` | **Alpine twilight snowfield horizon (1:1 or 4:5):** expansive alpine snowfield with subtle wooden ranch fences and dramatic snow-dusted mountains under a soft pale-cool winter twilight sky; candid medium-full upright figure standing naturally in the snowy foreground (arms stretched joyfully open to the winter air or gazing calmly with a soft smile), leaving **wide open mountain-and-sky space across the upper 45% of the frame** and clean snow on either side of the body. |

---

## Fallback ONLY (when NO Python sandbox is available at all)

Only if `scripts/make_doodle.py` cannot be executed in the current runtime, fall back to direct
image-model doodle painting (passing `Image 1 = user's photo`, `Image 2 = matching
assets/style-refs/ref_*.jpg`):

```
Edit the first image. Keep the photograph exactly as it is: same framing, same people, same faces,
expressions, clothes, props, colours, lighting and background. Do not redraw, retouch, restyle,
recolour, crop or resize anything.

Only ADD hand-drawn doodles on top, strictly matching the brush texture, weight, and sparse restraint
of the second (reference) image: naive, childlike phone sticker-app doodles with soft fluffy crayon /
marker strokes and generous untouched space (keep 70-85% of the photo completely clean). Copy ONLY
the doodle style from the reference image, never its people, objects, or scenery.

Doodles to add: {DOODLES}.
Handwrite short aesthetic English text "{TEXT}" in {COLOUR} {BRUSH} in the empty {AREA}, matching the
tall, slender, delicate shaky handwritten lettering of the reference image (never rigid printed type;
always default to English text unless the user explicitly specifies Chinese).
Do not cover any face or key prop. STRICTLY FORBIDDEN: cartoon characters, emojis, glossy 3D
stickers, sharp blinding lens-flare starbursts, or any unlisted object.
Keep the exact aspect ratio and framing of the first image.
```

*(If running in a no-Python hosted app with `N > 1` photos, pack all `N` photo edits into 1 native
multi-image batch call; if `scripts/restore_original.py` IS available on a rare AI-painted edit,
restore non-doodle pixels and faces via `python3 <skill>/scripts/restore_original.py BASE EDIT -o OUT.png`.)*
