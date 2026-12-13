---
name: winter-doodle-christmas
description: >-
  Create rich, restrained hand-drawn winter / Christmas doodle photos in the exact cohesive
  "fluffy crayon + cotton marker + soft glow" sticker-app aesthetic of the reference photos
  (毛绒笔/棉花笔/蜡笔/柔光) using a rock-solid Code-First Hybrid architecture with 14 distinct
  style-locked templates so multi-photo batches (up to 9-14 photos) have genuine rich variety with
  ZERO boring repeats.
  Always inspects and triages EVERY input photo first into two tracks:
  (Track A — 100% Pure Python Deterministic Rendering, ZERO image-model calls) for natural
  lifestyle/travel/street/winter/portrait/pet/object photos, prioritizing silhouette-hugging
  coloured fluffy rings (`rings`) and fitted human Christmas tree (`human_tree`) for full-body or
  legs-visible half-body solo photos, and rotating naturally across 12 other unified templates
  (`santa_cozy`, `garland`, `polaroid_doodle`, `ribbon_bow`, `ornament_drop`, `candy_frame`,
  `snowfall`, `starry`, `confetti`, `notes`, `mitten`, `poem`), each paired with curated English &
  Chinese handwritten fonts (`--font`);
  (Track B — Clean Photoshoot + Pure Python Doodles) for photos unsuitable for direct overlay
  (ID/passport photos, tight headshots/大头照, formal studio/office shots, or scenes that cannot
  naturally carry a winter Christmas vibe): Step B1 uses the image model ONLY to generate a clean,
  doodle-free 35mm snowy film photoshoot preserving the user's exact face/identity, and Step B2
  renders the exact single doodle template & text deterministically with scripts/make_doodle.py.
  Preserves strict 1-to-1 output count (1 photo -> 1 output; N photos -> N independent outputs).
  Use for requests like 「给照片加圣诞涂鸦」, 「加和参考图一样的笔触和圣诞小元素」,
  「冬日手绘涂鸦」, 「证件照/大头照做圣诞涂鸦写真」, "add Christmas doodles to my photo".
license: "MIT"
---

# Winter Doodle Christmas

Turns uploaded photo(s) into cohesive, richly varied hand-doodled winter/Christmas works matching
the exact brush language of [assets/style-refs/](assets/style-refs/) — using **deterministic Python
doodle rendering (`scripts/make_doodle.py`)** across **14 unified templates** so results are 100%
stable, pixel-faithful to original faces, silhouette-fitted (no oversized detached rings), typo-free
in both English and Chinese, and diverse across multi-photo sets.

## Hard rules (read first — never violate)

1. **CODE-FIRST DETERMINISTIC DOODLES (默认纯 Python 渲染涂鸦，告别生图抽卡!):**
   - **Track A (photos suitable for direct overlay):** **DO NOT call any image-generation model!**
     Render 100% deterministically with `python3 <skill>/scripts/make_doodle.py`. Original photos
     and faces stay 100% pixel-exact, English/Chinese lettering has zero typos, `u2netp.onnx`
     automatically segments the subject silhouette for snug 3D body-wrap occlusion, and `N` photos
     render in seconds in one batched command.
   - **Track B (unsuitable photos — ID/passport, extreme headshots, sterile/formal scenes):**
     - **Step B1:** call the image-generation model **ONLY to generate a 100% clean, doodle-free,
       text-free 35mm snowy film photoshoot** preserving the user's real face/identity
       (`/tmp/wdc_base_<name>.png`).
     - **Step B2:** overlay the exact single doodle template & handwritten text onto
       `/tmp/wdc_base_<name>.png` deterministically with `python3 <skill>/scripts/make_doodle.py`!
   - *(Only fall back to image-model doodle painting in [references/ai-paint-mode.md](references/ai-paint-mode.md)
     if the current runtime has NO Python sandbox available at all.)*

2. **STRICT 1-TO-1 OUTPUT COUNT & CLEAN DELIVERABLES (1 张输入图 = 严格 1 张最终成品图):**
   - **1 input photo → deliver EXACTLY 1 final image (`OUT.png`).**
   - **`N` input photos → deliver EXACTLY `N` separate, independent final images (1 per photo).**
   - **NEVER** generate unsolicited extra variants for a single photo unless the user explicitly
     asks (e.g., "用这张图给我出 3 张不同风格").
   - **NEVER** leave debug/intermediate files in the user's output folder — keep ALL grids
     (`/tmp/wdc_grid_*.jpg`), Track B clean bases (`/tmp/wdc_base_*.png`), and specs
     (`--spec-out /tmp/wdc_specs/<name>.spec.json` or `--no-spec`) strictly in `/tmp/` and deliver
     ONLY the final `OUT.png` files!

3. **PHOTO-FIRST TRIAGE & SOLO FULL-BODY / LEGS-VISIBLE PRIORITY (先看图分诊 + 全身/露腿单人照优先彩环 & 人形圣诞树):**
   - Visually inspect EVERY input photo FIRST and diagnose:
     **(1) Suitability (Track A vs. Track B)**,
     **(2) Subject count, bounding box, & framing**,
     **(3) Pose, action/hand anchor, lighting/warmth, props, and empty space**.
   - **Full-body solo / legs-visible half-body solo priority:** Whenever an input photo is a
     **full-body solo portrait** or a **half-body solo portrait where legs are visible** (upright
     stance, thighs/knees or full legs visible), **PRIORITIZE `rings` (彩色毛绒圆环) and
     `human_tree` (人形圣诞树)** first (unless the user explicitly requested another style).
   - **Fitted rings:** `make_doodle.py` measures the segmented silhouette contour at every ring height
     via `u2netp.onnx` so rings hug the real body snugly (~14–24% clearance) instead of floating way
     outside the body.
   - **Never force direct overlay onto unsuitable photos:** ID/passport photos, extreme tight
     headshots (大头照), and formal/incompatible scenes MUST route to **Track B**.

4. **ONE TEMPLATE PER PHOTO, UNIFIED STYLE & ZERO-REPEAT MULTI-PHOTO VARIETY (单图单风格 + 笔触统一 + 多图丰富不重样):**
   - Pick **EXACTLY ONE** of the **14 style-locked templates** below per photo. Leave **70–85% of
     the photo clean** and never cover faces.
   - **Unified visual language ONLY:** all 14 templates share the exact naive phone sticker-app
     brush DNA (`fluffy` 毛绒笔, `cotton` 棉花笔, `crayon` 蜡笔, `sketch` 细笔, `chalk` 粉笔,
     `glow` 柔光). **STRICTLY FORBIDDEN:** `house` (removed), glossy 3D stickers, emojis, cartoon
     characters, or jarring off-style clipart.
   - **Multi-photo batch variety (14 templates = zero repeats even on 9-photo camera rolls!):**
     - Inspect ALL `N` photos first and independently triage each into Track A or Track B.
     - First assign **`rings`** and **`human_tree`** to the strongest eligible full-body /
       legs-visible solo photos (and Track B solo photoshoots).
     - Then assign every remaining photo a **DISTINCT, genuinely fitting template** from the 12
       other templates below (everyday portraits/pets/still-life have 9 rich versatile looks:
       `santa_cozy`, `ribbon_bow`, `ornament_drop`, `garland`, `polaroid_doodle`, `candy_frame`,
       `snowfall`, `starry`, `confetti` — using familiar, cute filled Christmas stickers and varied
       handwriting fonts so you NEVER repeat `confetti` or `snowfall` 3 times in a batch!).
     - Still honor **quality over forced mismatch** (e.g., only use `mitten` / `poem` on wide
       scenic shots and `notes` on raised-hand / snow-toss shots).
     - **Every photo in a batch MUST have distinct, scene-matched handwritten text.**

---

## Step 1: Two-Track Triage Gate (先判断走轨道 A 还是轨道 B)

Check Track B triggers for each photo first (unless the user explicitly says "只在我原图上加涂鸦，不要换背景/衣服"):

### Route to **Track B — Clean Winter Photoshoot (Image Model) + Pure Python Doodles (`make_doodle.py`)** if ANY apply:
- **ID / Passport / Resume / Badge photo (证件照 / 登记照 / 工牌照):** solid white/blue/red/grey
  backdrop, stiff straight-on posture, formal suit/shirt/uniform, flat studio light.
- **Tight headshot / extreme close-up (大头照 / 极紧特写):** face fills most of the frame
  (roughly `> 50%` width or cropped tightly at neck/chin/top of shoulders), leaving no torso or
  breathing room for clean doodles without crowding the face.
- **Formal or atmosphere-incompatible scene (过于正式或无法自然融入圣诞冬日氛围):** sterile
  office/meeting room/cubicle, hospital/exam hall, harsh fluorescent clutter, or stark summer/beach/
  swimwear where snow doodles would look like cheap pasted stickers.

### Route to **Track A — 100% Pure Python Deterministic Doodles (`make_doodle.py`, ZERO image-model calls)** otherwise:
- Natural lifestyle/travel/street/outdoor/snow shots, cozy warm cafés/home interiors, night/flash
  portraits, bouquets/still life/bikes/coffee, couples/friends, pets, or portraits with natural mood
  and breathing space.

---

## Step 2: Template Selection Decision Tree (14 Unified Templates)

### For **Track A** photos

1. **User named a specific style or reference** → use that exact template.
2. **FULL-BODY SOLO or LEGS-VISIBLE HALF-BODY SOLO** *(upright solo subject with visible torso +
   thighs/knees/legs visible)*
   → **HIGHEST PRIORITY: pick `rings` or `human_tree`!**
   - Generous empty space above the head (`y0 >= 0.16`) for a glowing star topper & festive
     Christmas-tree silhouette → **`human_tree`**.
   - Tighter headroom (`y0 < 0.16`) OR classic effortless winter street-photo vibe → **`rings`**.
3. **Actively raising a hand, throwing snow, singing, or gesturing upward into open sky**
   → **`notes`** (pass `--anchor "x,y"` at the exact raised hand/mouth!).
4. **Upright full-body / legs-visible couple, hugging pair, or sitting pet**
   - **`rings`** / **`human_tree`** (for pets, pass `"faces": [[fx0,fy0,fx1,fy1]]` in spec so rings
     start below the pet's chin!), OR **`santa_cozy`** (fluffy Santa hat on head) /
     **`ornament_drop`** (cute hanging Christmas baubles above!).
5. **Subject small/medium in a wide open scene (snowfield, mountains, park, huge sky)**
   - Huge pale/bright empty sky directly above small subject(s) → **`poem`**.
   - Cozy person/couple in wide open snow/field with generous room on all 4 sides → **`mitten`**.
   - Two people standing apart in wide scenery, or open horizon/twilight sky above → **`starry`**.
   - Lying down, sitting wide, or calm snow/ground with one big empty area → **`confetti`**.
6. **Everyday portraits, indoor/night flash shots, cafés, bouquets, bikes, pets, urban OOTD**
   *(FORBIDDEN: `mitten`, `poem`, `human_tree` on tight upper-body portraits; pick DISTINCT unused
   templates across a batch!)*:
   - Sweet/romantic portrait, bouquet, feminine OOTD → **`ribbon_bow`** (airy red & white hand-drawn
     ribbon bows + sketchy hearts + sparkles).
   - Playful portrait or cute sitting pet with clean headroom → **`santa_cozy`** (fluffy red-and-white
     crayon/cotton Santa hat + bouncy `school`/`cn_round` text) OR **`ornament_drop`** (hand-colored
     hanging red/gold/green Christmas baubles + flowing `script`/`cn_round` text).
   - Dark / flash / night / concert / warm indoor bokeh mood → **`snowfall`** (use `--grade none` on
     warm indoor/flash skin, `--grade icy` on snowy night scenes) OR **`starry`** (glowing yellow
     stars + thin white script in the darkest clean corner).
   - Still life (bouquets, coffee, bike, desk), travel/street diary shot → **`polaroid_doodle`**
     (hand-drawn white diary border + corner crayon Christmas tree) OR **`garland`** (draped top
     fairy-light string with glowing pastel bulbs & stars).
   - Festive holiday-card vibe with 2 clean opposite corners → **`candy_frame`** (plump filled
     striped candy cane + plump filled snowman/gift box/stocking + playful `coming`/`cn_round`
     alternating red/green text).
   - Minimalist bright sky / clean wall / architectural background → **`confetti`** (slender shaky
     crayon phrase + pastel dots + dual-colour crayon snowflakes).

### For **Track B** photos (Clean 35mm Snowy Photoshoot + Pure Python Doodles)

- **Single Track B solo photo:** prioritize **`rings`** or **`human_tree`**.
- **Multiple Track B photos (or user asks for a set from 1 photo):** rotate cleanly across **`rings`**,
  **`human_tree`**, **`snowfall`**, **`santa_cozy`**, **`ornament_drop`**, **`notes`**, **`garland`**,
  **`ribbon_bow`**, **`polaroid_doodle`**, **`candy_frame`**, **`confetti`**, **`starry`**,
  **`mitten`**, **`poem`**.

---

## The 14 style-locked templates (pick ONE per photo)

| `look` | Category | What `make_doodle.py` draws (same unified brush DNA!) |
|---|---|---|
| `rings` ⭐ | Full-body / solo priority | 5–6 silhouette-fitted fuzzy glowing colourful crayon loops wrapping 3D around the body via `u2netp.onnx` (snug ~14–24% clearance), 3 crisp fluffy white snowflakes, `kid` (`AnnieUseYourTelescope`) blue crayon phrase (`&` in white) |
| `human_tree` ⭐ | Full-body / solo priority | Same silhouette-fitted glowing wrap loops tapering gently from shoulders to legs in a sculpted Christmas-tree cone (3D body occlusion), **1 glowing pale-yellow star above the head**, 3 crisp white snowflakes, 4 tiny festive dots, tall editorial `tall` (`SueEllenFrancisco`) phrase |
| `santa_cozy` | Portrait / pet | Fluffy filled red-and-white crayon/cotton Santa hat tilted on the head, 3 crisp fluffy white snowflakes, 5 tiny pastel dots, bouncy red/white `school` (`Schoolbell`) or cute `cn_round` (`ZCOOLKuaiLe`) phrase |
| `ribbon_bow` | Bouquet / sweet portrait | 2 airy hand-drawn pastel-red & cream-white fluffy ribbon bows in clean margins (strictly off clothes), 2 sketchy white hearts, 4 golden 4-point sparkles, 3 pastel dots, soft Korean-diary `round` (`Gaegu`) or `cn_round` phrase |
| `ornament_drop` | Portrait / festive / indoor | 3 plump filled hand-colored Christmas baubles (berry-red, warm gold, pine-green with gold caps & white cotton zigzags) hanging from the top edge on sketchy white strings (face-safe), 2 snowflakes, golden sparkles, romantic `script` (`LaBelleAurore`) or `cn_round` text |
| `garland` | Indoor / object / street | Draped sketchy white string curving across the top empty margin with 7 glowing pastel light bulbs & tiny stars, 2 crisp white snowflakes, 4 golden sparkles, casual warm `indie` (`IndieFlower`) or `cn_round` phrase |
| `polaroid_doodle` | Still life / diary / portrait | Loose hand-drawn fluffy-white diary frame hugging outer edges (85% center untouched), 2 corner glowing yellow stars, 1 plump filled pine-green crayon Christmas tree sticker in the emptiest lower corner, 3 sparkles, editorial `caps` (`WaitingfortheSunrise`) or `cn_round` caption |
| `candy_frame` | Festive Christmas stickers | Balanced diagonal filled Christmas stickers: plump cotton-and-red striped candy cane + plump filled snowman / red-and-gold gift box / Christmas stocking in opposite clean corners, 2 crayon snowflakes, 4 pastel dots, playful red/green `coming` (`ComingSoon`) or `cn_round` text |
| `snowfall` | Night / flash / warm indoor | Varied-size soft out-of-focus bokeh snow orbs & fine dust (wide face-avoidance margin), 2–3 soft matte glowing 6-point stars, 1 short chalk title (`first snow` / `初雪`) + tiny snowflake & yellow ring |
| `starry` | Dark / moody / wide | Soft glowing pale-yellow 5-point stars in upper space, delicate thin white script with pen curls & tiny stars placed in the cleanest open space (or per person via `\|`) |
| `confetti` | Clean wall / bright sky | 1 short slender blue crayon phrase in open space, soft pastel airbrush dots, 2 crayon snowflakes (strictly off clothes), 1 small pale-yellow star |
| `notes` | Raised hand / snow-toss | Loose upward trail of glowing white music notes rising from `--anchor "x,y"` (raised hand/mouth), 1 bottom line of chalk text + 3 blue asterisks |
| `mitten` | Wide snowfield | Giant cloudy-white cotton mitten framing subject(s) + blue knit cuff, airbrushed blue & white dots (off clothes), 1 blue dendritic snowflake, 1 white sketchy heart with caps text |
| `poem` | Huge bright sky | Stacked pink fluffy mixed-case words (`WinTer / SNow / LOVE`) + tiny pink asterisks/dots, wavy white 5-line music staff with coloured notes, 2 small blue crayon Christmas trees in bottom corners |

---

## Execution Workflow (Code-First Hybrid)

### Phase 0: Inspect & Plan ALL Input Photos First

1. Visually inspect ALL `N` uploaded photos and lock a **zero-repeat batch plan**:
   - `(a) Track`: **Track A** (Pure Python, 0 image-model calls) or **Track B** (Clean Photoshoot +
     Pure Python) + concise reason;
   - `(b) Chosen 1 template` from the 14 templates (full-body/legs-visible solo → `rings` &
     `human_tree` first; remaining photos → distinct, genuinely fitting templates with zero repeats
     up to 14 photos!);
   - `(c) Scene-matched short handwritten text` (distinct per photo; native English & Chinese);
   - `(d) Colour grade`: `--grade auto` for outdoor snow scenes; `--grade none` (or `soft`) for warm
     indoor / flash portraits so skin & lighting stay natural.

---

### Phase 1: Track B Step B1 ONLY (skip completely if all photos are Track A!)

Only for photos triaged to **Track B**:
1. Generate the **100% clean, doodle-free, text-free 35mm snowy film photoshoot base** using the
   **Track B — Step B1 Clean Photoshoot Prompt** + matching **Scene Blueprint** in
   [references/ai-paint-mode.md](references/ai-paint-mode.md).
   - Pass **Image 1 = user's original photo** (strict face/identity anchor) and **Image 2 = matching
     `assets/style-refs/ref_*.jpg`** (35mm winter film tone, wardrobe vibe, and framing ONLY — **NO
     doodles, NO text!**).
   - If there are multiple Track B photos, pack them into **1 single native multi-image tool call**
     (if supported) or parallel calls. Save bases strictly inside `/tmp/wdc_base_<name>.png`.
2. Inspect `/tmp/wdc_base_<name>.png` internally: confirm strong resemblance to the user, natural
   35mm film texture, zero premature doodles/text, and generous breathing room (regenerate once if
   needed).

---

### Phase 2: Deterministic Pure-Python Doodle Rendering (ALL `N` photos — Track A + Track B Step B2!)

1. **Get exact subject boxes (`--subjects`) & optional hand anchor (`--anchor`) in ONE batched command:**
   ```bash
   python3 <skill>/scripts/make_doodle.py BASE_IMAGE --grid /tmp/wdc_grid_<name>.jpg
   ```
   Open all `/tmp/wdc_grid_*.jpg` in parallel and read the normalised `[x0,y0,x1,y1]` box of each
   person/pet/object (head top to feet/bottom of frame), plus `--anchor "x,y"` for `notes`.
   *(Tip for pets using `rings` / `human_tree` / `santa_cozy` / `snow_globe`: pass `"faces": [[fx0,fy0,fx1,fy1]]`
   in a tiny input spec JSON so YuNet's human-only face detector still knows the pet's face box!)*
2. **Render ALL `N` final `OUT.png` files in ONE batched shell command (seconds total!):**
   ```bash
   python3 <skill>/scripts/make_doodle.py BASE_IMAGE -o OUT.png \
       --look <TEMPLATE> \
       --subjects "x0,y0,x1,y1" \
       --text "Have fun, be silly\n&\nkeep warm" \
       --grade <auto|none|soft|film|dreamy|icy> \
       --seed <DISTINCT_INT> \
       --spec-out /tmp/wdc_specs/<name>.spec.json
   ```
   - Optional flags (ONLY when explicitly requested): `--font <kid|tall|coming|school|round|indie|caps|script|cn|cn_round>` to customize typography; `--anchor "x,y"` for `notes`; `--extras` (max
     1–2 from `gift,candy_cane,snowman`); `--hats` (never with `mitten`, `human_tree`, `santa_cozy`).
   - Always route `--spec-out` into `/tmp/wdc_specs/` (or pass `--no-spec`) so ONLY `OUT.png` is
     written to the deliverable folder!

---

### Phase 3: Mandatory Visual QA, Instant Surgical Polish & Final Delivery

1. **Open ALL `N` rendered `OUT.png` files in parallel** and verify:
   - Faces & key props are 100% clear and unobstructed;
   - For `rings` / `human_tree`: loops hug the body silhouette snugly with crisp 3D occlusion (never
     giant detached hoops);
   - Text is clearly readable against its background, well-placed in empty space, and typo-free;
   - Sparse 70–85% clean-photo restraint and unified brush aesthetic across the whole batch.
2. **Instant deterministic surgical fix (if any element needs a tiny nudge — < 1 second!):**
   Edit `/tmp/wdc_specs/<name>.spec.json` directly (move `"at"`, tweak `"color"` / `"size"`, or
   toggle `"halo": true`) and re-render:
   ```bash
   python3 <skill>/scripts/make_doodle.py BASE_IMAGE --spec /tmp/wdc_specs/<name>.spec.json \
       -o OUT.png --no-spec
   ```
3. **Deliver ONLY the `N` final `OUT.png` files** (never attach grids, specs, or raw Track B base
   photos). Briefly list each photo's track and chosen template.

---

## References & Self-test

- Track B clean-photoshoot prompts & no-Python fallback: [references/ai-paint-mode.md](references/ai-paint-mode.md)
- Spec JSON schema (for surgical element edits): [references/spec-reference.md](references/spec-reference.md)
- Reference aesthetic guide: [references/style-guide.md](references/style-guide.md)
- Custom line-art import: [references/imagegen-lineart.md](references/imagegen-lineart.md)
- Self-test (all 14 templates + restore): `python3 <skill>/scripts/selftest.py`
