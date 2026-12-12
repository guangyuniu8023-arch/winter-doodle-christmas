---
name: winter-doodle-christmas
description: >-
  Create restrained, hand-drawn winter / Christmas doodle photos in the exact cohesive
  "fluffy crayon + soft marker" sticker-app aesthetic of the reference photos (毛绒笔/棉花笔/蜡笔/
  柔光). Always inspects and triages EVERY input photo first into two tracks:
  (Track A — Direct Doodle Overlay) for natural lifestyle/travel/winter/portrait photos, prioritizing
  coloured fluffy rings (`rings`) and human Christmas tree (`human_tree`) for full-body or
  legs-visible half-body solo photos;
  (Track B — Reference-Matched Atmospheric Photoshoot + Doodle) for photos unsuitable for direct
  overlay (ID/passport photos, tight headshots/大头照, formal studio/office shots, or scenes that
  cannot naturally carry a winter Christmas vibe), generating a 35mm snowy film photoshoot preserving
  the user's exact face/identity with matching doodle brushstrokes.
  Auto-adapts to the runtime environment: in hosted/interactive-confirmation or no-Python apps
  (e.g., Seedream multi-image tools), uses ONE native multi-image/batch tool call for N inputs and
  one-step Track B generation; in local Python/shell environments, runs Track B in two steps and
  applies scripts/restore_original.py to lock faces and non-doodle pixels. Preserves strict 1-to-1
  output count (1 photo -> 1 output; N photos -> N independent outputs) with quality-first variety.
  Use for requests like 「给照片加圣诞涂鸦」, 「加和参考图一样的笔触和圣诞小元素」,
  「冬日手绘涂鸦」, 「证件照/大头照做圣诞涂鸦写真」, "add Christmas doodles to my photo".
license: "MIT"
---

# Winter Doodle Christmas

Turns uploaded photo(s) into cohesive, restrained hand-doodled winter/Christmas works matching the
exact visual language of [assets/style-refs/](assets/style-refs/) — both the **35mm snowy film
atmosphere** and the **naive fluffy-crayon / cotton-marker / soft-glow doodles**.

## Hard rules (read first — never violate)

1. **STRICT 1-TO-1 OUTPUT COUNT (1 张输入图 = 严格 1 张最终成品图；N 张输入图 = 严格 N 张独立成品图):**
   - **1 input photo → deliver EXACTLY 1 final image.**
   - **`N` input photos → deliver EXACTLY `N` separate, independent final images (1 per photo).**
   - **NEVER** generate unsolicited extra variants for a single photo unless the user explicitly
     asks (e.g., "用这张图给我出 3 张不同风格").
   - **NEVER** stitch multiple photos into a 2×2 collage / grid image — every output must be a
     standalone full-frame photo.
   - **NEVER** deliver intermediate/debug files (`wdc_base_*.png`, `wdc_edit_*.png`, `check.jpg`,
     `mask.png`) to the user — deliver ONLY the final images.

2. **SINGLE-CALL NATIVE MULTI-IMAGE FIRST (多图输入优先用生图工具原生「单次多图/组图」能力一次出全图!):**
   - When the user uploads `N > 1` photos (or requests `N > 1` outputs):
     1. **FIRST PRIORITY — Native Single-Call Multi-Image / Batch Generation:** Inspect the
        available image-generation tool schema. If the tool supports generating **multiple
        independent images in ONE single tool call** (e.g., `tasks[]` / `prompts[]` batch array,
        `num_images` / `count` / `n`, or Seedream group/multi-image mode where 1 confirmation card
        outputs `N` separate standalone images), **ALWAYS pack ALL `N` photo assignments into ONE
        single native multi-image tool call!** Do **NOT** split into `N` separate tool calls on
        platforms that pop up a per-call confirmation card or cap image-gen calls per turn.
     2. **SECOND PRIORITY — Parallel Calls (only if the tool strictly outputs 1 image per call):**
        Fire all `N` independent calls in parallel in the same turn if the runtime permits.
     3. **LAST RESORT (only if the platform hard-blocks >1 image-gen call per turn AND lacks a
        multi-image parameter):** Show the complete `N`-photo triage & template plan upfront, run
        image 1, and clearly prompt the user to continue for the remaining slots without re-planning.

3. **RUNTIME ENVIRONMENT AUTO-ADAPTATION (自动适配本地脚本环境 vs. 移动端/按次确认生图平台):**
   - Detect your execution environment BEFORE generating:
     - **Hosted / Interactive-Confirmation / No-Python Environment** *(e.g. mobile/web AI creation
       apps with per-call credit confirmation like Seedream Flash, or environments without local
       shell/Python access)*:
       - **Multi-photo batches:** ALWAYS prefer **ONE single native multi-image tool call** covering
         all `N` photos (Track A + Track B mixed batches included!) so the user confirms ONCE and
         receives all `N` standalone outputs together.
       - **Track B runs in ONE STEP (一步直出):** generate the reference-matched 35mm snowy film
         photoshoot + single doodle template in 1 pass (avoids double credit cost, double
         confirmation clicks, and leaking intermediate base photos into chat).
       - **Post-processing:** skip `scripts/restore_original.py` when no local Python/shell is
         available (rely on strict photo-preservation instructions in the Track A prompt).
     - **Local Shell + Python Environment** *(no per-call user confirmation card; local filesystem &
       `scripts/restore_original.py` available)*:
       - **Track B runs in TWO STEPS (两步法 + 脚本锁底图):** Step B1 generates a clean doodle-free
         photoshoot base in `/tmp/wdc_base_<name>.png`, then Step B2 paints the doodles onto
         `wdc_base` and runs `scripts/restore_original.py` against `wdc_base` to lock the photoshoot
         face & film texture pixel-exact.
       - **Track A** runs `scripts/restore_original.py` against the original `PHOTO` to lock faces
         and all non-doodle pixels pixel-exact.

4. **PHOTO-FIRST TRIAGE & SOLO FULL-BODY / LEGS-VISIBLE PRIORITY (先看图分诊 + 全身/露腿单人照优先彩环 & 人形圣诞树):**
   - Visually inspect EVERY input photo FIRST and diagnose:
     **(1) Suitability (Track A vs. Track B)**,
     **(2) Subject count & framing**,
     **(3) Pose, action, lighting, props, and empty breathing space**.
   - **Full-body solo / legs-visible half-body solo priority:** Whenever an input photo is a
     **full-body solo portrait** or a **half-body solo portrait where legs are visible** (upright
     stance, thighs/knees or full legs visible, basic side breathing room), **PRIORITIZE `rings`
     (彩色毛绒圆环) and `human_tree` (人形圣诞树)** first (unless the user explicitly requested
     another style).
   - **Never force direct overlay onto unsuitable photos:** ID/passport photos, extreme tight
     headshots (大头照), and formal/incompatible scenes MUST route to **Track B**.

5. **ONE TEMPLATE PER PHOTO, CLOSED WHITELIST & QUALITY-FIRST DIVERSITY (单图单风格 + 严禁白名单外元素 + 效果优先的多样性):**
   - Pick **EXACTLY ONE** of the 8 templates per photo. Leave **70–85% of the photo clean**.
   - **Allowed elements ONLY:** the 10 template-native elements + at most 1–2 of the 4 optional core
     Christmas extras (`santa_hat`, `gift`, `candy_cane`, `snowman`, OFF by default; never put
     `santa_hat` on `mitten` or `human_tree`).
   - **STRICTLY FORBIDDEN:** `house` (removed), reindeer, antlers, gingerbread men, cocoa mugs,
     bells, stockings, wreaths, fairy lights, hanging baubles, scarves, holly, cartoon characters,
     emojis, glossy 3D stickers, sharp lens-flare starbursts, or any object outside the whitelist.
   - **Quality-first diversity across multi-photo batches:**
     - Inspect ALL `N` photos first and independently triage each into Track A or Track B.
     - First assign **`rings`** and **`human_tree`** to the strongest eligible full-body /
       legs-visible solo photos (and Track B solo photoshoots).
     - For remaining Track A photos, pick the best **unused** template ONLY from templates that
       **genuinely fit** the photo's framing/pose/scene. **NEVER force a mismatched template just to
       avoid repeating** — if all genuinely fitting templates are already used, reuse the best fit
       with fresh handwritten text and subtle placement variation.
     - For multiple Track B photos, design genuinely distinct snow scenes & templates across the set.
     - **Every photo in a batch MUST have distinct, scene-matched handwritten text.**

---

## Step 1: Two-Track Triage Gate (先判断走轨道 A 还是轨道 B)

Check Track B triggers for each photo first (unless the user explicitly says "只在我原图上加涂鸦，不要换背景/衣服"):

### Route to **Track B — Reference-Matched Winter Photoshoot + Doodles (氛围写真重绘)** if ANY apply:
- **ID / Passport / Resume / Badge photo (证件照 / 登记照 / 工牌照):** solid white/blue/red/grey
  backdrop, stiff straight-on posture, formal suit/shirt/uniform, flat studio light.
- **Tight headshot / extreme close-up (大头照 / 极紧特写):** face fills most of the frame
  (roughly `> 50%` width or cropped tightly at neck/chin/top of shoulders), leaving no torso or
  breathing room for clean doodles without crowding the face.
- **Formal or atmosphere-incompatible scene (过于正式或无法自然融入圣诞冬日氛围):** sterile
  office/meeting room/cubicle, hospital/exam hall, harsh fluorescent clutter, or stark summer/beach/
  swimwear where snow doodles would look like cheap pasted stickers.

### Route to **Track A — Direct Doodle Overlay (原图直涂)** otherwise:
- Natural lifestyle/travel/street/outdoor/snow shots, cozy warm cafés/home interiors, night/flash
  portraits, holding flowers/coffee, couples/friends, pets, or portraits with natural mood and
  breathing space.

---

## Step 2: Template Selection Decision Tree

### For **Track A** photos (follow strictly in order!)

1. **User named a specific style or reference** → use that exact template (if physically compatible).
2. **FULL-BODY SOLO or LEGS-VISIBLE HALF-BODY SOLO** *(upright solo subject with visible torso +
   thighs/knees/legs visible, and basic space on left & right sides)*
   → **HIGHEST PRIORITY: pick `rings` or `human_tree`!**
   - Generous empty space above the head (`y0 >= 0.16`) for a glowing star topper & festive
     Christmas-tree silhouette → **`human_tree`**.
   - Tighter headroom (`y0 < 0.16`) OR classic effortless winter portrait vibe → **`rings`**.
   *(Override only if the person is unmistakably throwing snow / singing into a huge open sky where
   `notes` is dramatically stronger, or in a multi-photo batch where both `rings` and `human_tree`
   are already assigned and another template genuinely shines here.)*
3. **Actively raising a hand, throwing snow, singing, or gesturing upward into open sky**
   → **`notes`** (loose glowing white music notes rising from that exact hand/mouth + 1 bottom line
   of chalk text).
4. **Upright full-body / legs-visible couple, hugging pair, or sitting pet with side breathing room**
   - Festive silhouette + clean space above heads → **`human_tree`**.
   - Classic winter portrait / hugging couple / tighter headroom → **`rings`**.
5. **Subject small/medium in a wide open scene (snowfield, mountains, park, huge sky)**
   - Huge pale/bright empty sky directly above small subject(s) → **`poem`**.
   - Cozy person/couple in wide open snow/field with generous room on all 4 sides → **`mitten`**.
   - Two people standing apart in wide scenery, or open horizon/twilight sky above → **`starry`**.
   - Lying down, sitting wide, or minimalist calm snow/ground with one big empty area → **`confetti`**.
6. **Atmospheric close-up / upper-body lifestyle portrait** *(NOT an ID photo or extreme headshot —
   e.g., café, holding flowers, winter street upper-body)*
   - **FORBIDDEN:** `mitten`, `poem`, `human_tree`.
   - Warm indoor / dim / night / flash / dark or busy background → **`snowfall`** (varied-size soft
     out-of-focus bokeh snow circles + 2–3 soft matte pale 6-point stars + short title in clearest
     corner, face 100% clear).
   - Upright upper-body with visible torso and clean space on BOTH left & right sides → **`rings`**.
   - Clean empty wall / window / corner on one side → **`confetti`**.
   - Clean open or dark upper space above the person → **`starry`**.

### For **Track B** photos (Atmospheric Photoshoot + Doodles)

- **Single Track B solo photo:** prioritize **`rings`** (snowy pine riverbank full-body candid) or
  **`human_tree`** (snowy evergreen clearing upright full-body with generous headroom for the yellow
  star topper).
- **Single Track B couple photo:** prioritize **`rings`** or **`mitten`** / **`snowfall`**.
- **Multiple Track B photos (or user requests a multi-photo set from 1 photo):** rotate naturally
  across complementary scenes starting with **`rings`** and **`human_tree`**, then **`snowfall`**,
  **`notes`**, **`confetti`**, **`starry`**, **`mitten`**, **`poem`**.

---

## The 8 fixed templates (pick ONE per photo)

| `look` | Reference file | What it draws (nothing more!) |
|---|---|---|
| `rings` ⭐ | `assets/style-refs/ref_3_rings.jpg` | 5–6 smooth, confident, fuzzy-bristled colourful crayon loops wrapping round the body (both left & right U-turns intact, subtle 2–6° slant, back arc hidden behind body, front arc in front), 3 white fluffy snowflakes on loops, 1 slender blue crayon phrase (`&` in white) |
| `human_tree` ⭐ | `assets/style-refs/ref_3_rings.jpg` | Same smooth fuzzy-bristled wrap loops tapering narrower at shoulders → wider at feet in a Christmas-tree cone (3D body occlusion), **1 glowing pale-yellow fuzzy star floating above the head**, 2–3 white snowflakes & 3–4 tiny soft dots on loops, 1 slender crayon phrase |
| `mitten` | `assets/style-refs/ref_2_mitten.jpg` | Giant cloudy-white cotton mitten framing the subject(s) + blue knit cuff at bottom, 5–6 soft airbrushed blue polka dots & white dots (never on clothes), 1 blue snowflake, 1 white sketchy heart with caps text |
| `notes` | `assets/style-refs/ref_4_notes.jpg` | Loose trail of 7–9 glowing white music notes rising from the raised hand/mouth, 1 bottom line of chalk text + 3 blue asterisks |
| `snowfall` | `assets/style-refs/ref_5_snowfall.jpg` | Varied-size soft out-of-focus translucent white circular bokeh snow discs (mix of large dreamy orbs, medium blurred circles, fine snow dust; face 100% clear), 2–3 soft matte hazy pale 6-point stars (NEVER sharp blinding lens-flare sparkles), 1 short chalk title (`first snow` / `初雪`) + tiny snowflake & yellow ring |
| `confetti` | `assets/style-refs/ref_6_confetti.jpg` | 1 short slender blue crayon phrase in open space, 6–8 tiny pastel fuzzy dots, 2 small crayon snowflakes, 1 small yellow star |
| `poem` | `assets/style-refs/ref_7_poem.jpg` | Stacked pink fluffy single words (mixed case like `WinTer / SNow / LOVE`) + tiny pink asterisks/dots, wavy white 5-line music staff with coloured notes, 2 small blue crayon Christmas trees in bottom corners |
| `starry` | `assets/style-refs/ref_8_starry.jpg` | 6–8 soft glowing pale-yellow 5-point stars in upper space, delicate thin white script words with pen curls near each person |

---

## Execution Workflow (auto-adapts to your runtime!)

### Phase 0: Inspect & Plan ALL Input Photos First (before any image-model call)

For every input photo, write down an internal plan:
- `(a) Track`: **Track A** or **Track B** + reason;
- `(b) Subject & framing`: solo/couple/pet, full-body / legs-visible half-body / upper-body / tight
  headshot / ID photo, exact empty space & key props to protect;
- `(c) Chosen 1 template`: following the Decision Tree + quality-first batch plan;
- `(d) Scene-matched short handwritten text`:
  - Use user-supplied text verbatim if given; otherwise write a fresh, warm, scene-matched phrase
    (2–7 words, distinct per photo).
  - For **Chinese text** in a local Python environment, ask for `No text or letters.` and stamp
    Chinese text via `scripts/make_doodle.py`; in a hosted/no-Python environment, let the image
    model handwrite the short Chinese text cleanly in soft chalk/crayon strokes.

---

### Execution Mode 1: Hosted / Interactive-Confirmation / No-Python Agent (e.g., Seedream / AI 创作 App)

Use this mode whenever the runtime has **per-call confirmation cards**, **credit-per-call billing**,
or **no local Python/shell execution**:

1. **Multi-photo input (`N > 1`) — ONE Single Native Multi-Image Call:**
   - Check the image tool's parameters (`tasks[]` / `prompts[]` / `num_images` / `count` / group
     generation).
   - **Pack ALL `N` photo assignments (Track A and Track B together!) into ONE single tool call**
     using the **Native Single-Call Multi-Image Batch Prompt** in
     [references/ai-paint-mode.md](references/ai-paint-mode.md).
   - Explicitly map **Output 1 ↔ User Photo 1**, **Output 2 ↔ User Photo 2**, ..., **Output N ↔
     User Photo N** as **`N` separate standalone full-frame images** (NEVER a stitched collage).
   - Pass the user's input photos + the relevant `assets/style-refs/ref_*.jpg` style references (if
     the tool accepts multiple reference images).
2. **Track B photos run in ONE STEP (一步直出):**
   - Use the **Track B — One-Step Atmospheric Photoshoot + Doodle Prompt** in
     [references/ai-paint-mode.md](references/ai-paint-mode.md) so each Track B photo produces the
     reference-matched 35mm snowy film photoshoot + exact single doodle template in 1 pass.
3. **Deliver all `N` final images together** with a brief 1-line summary per photo explaining the
   chosen track (`原图直涂` / `氛围写真重绘`) and single template.

---

### Execution Mode 2: Local Shell + Python Agent (with `scripts/restore_original.py`)

Use this mode when local Python/shell is available and there are no per-call user confirmation cards:

1. **Track B Step B1 (clean photoshoot base — run in parallel for all Track B photos, or in 1 native
   batch call):**
   - Use the **Track B — Step B1 Clean Photoshoot Prompt** in
     [references/ai-paint-mode.md](references/ai-paint-mode.md) (Image 1 = user's photo, Image 2 =
     matching `assets/style-refs/ref_*.jpg`, NO doodles/text yet).
   - Save to `/tmp/wdc_base_<name>.png` (NEVER deliver to user) and visually verify face likeness,
     authentic 35mm film look, zero stray doodles, and ideal breathing space (regenerate once if
     needed).
2. **Doodle Painting (ALL `N` photos — Track A on `PHOTO`, Track B Step B2 on `/tmp/wdc_base_<name>.png`):**
   - Use the **Track A / Step B2 Doodle-Painting Prompt** in
     [references/ai-paint-mode.md](references/ai-paint-mode.md).
   - Submit all `N` photos together via **1 native batch call** (if supported) or **parallel calls
     in one turn**. Save raw edits to `/tmp/wdc_edit_<name>.png`.
3. **Batch Pixel-Exact Base & Face Restoration:**
   ```bash
   # Track A: restore against original PHOTO
   python3 <skill>/scripts/restore_original.py PHOTO /tmp/wdc_edit_<name>.png -o OUT.png \
       [--subjects "x0,y0,x1,y1;..."]

   # Track B: restore against Step B1 clean base /tmp/wdc_base_<name>.png (NEVER the raw ID photo!)
   python3 <skill>/scripts/restore_original.py /tmp/wdc_base_<name>.png /tmp/wdc_edit_<name>.png -o OUT.png \
       [--subjects "x0,y0,x1,y1;..."]
   ```
   - `restore_original.py` writes **ONLY** `OUT.png` to `-o`; `check.jpg` and `mask.png` go to
     `/tmp/winter_doodle_debug/`.
4. **Parallel Visual QA (internal only) & Final Delivery:**
   - Open all `/tmp/winter_doodle_debug/...check.jpg` files in parallel: verify intact faces/props,
     70–85% clean photo density, crisp English spelling, smooth wrapped fuzzy loops for
     `rings`/`human_tree`, soft matte bokeh/stars for `snowfall`, and zero forbidden elements.
   - Regenerate any broken slot once (overwriting `OUT.png`), optionally stamp Chinese text with
     `scripts/make_doodle.py`, then deliver **ONLY the `N` final `OUT.png` files**.

---

## Pure-script fallback mode (`scripts/make_doodle.py`)

Use ONLY when no image-editing model is available, the user explicitly asks for pure code rendering,
or you need to stamp Chinese text onto `OUT.png`:

```bash
python3 <skill>/scripts/make_doodle.py PHOTO --grid /tmp/grid.jpg
python3 <skill>/scripts/make_doodle.py PHOTO -o OUT.png --look rings \
    --subjects "0.31,0.47,0.52,0.91;0.46,0.48,0.69,0.91" --text "Have fun, be silly\n&\nkeep warm"
```

References: [references/ai-paint-mode.md](references/ai-paint-mode.md) ·
[references/spec-reference.md](references/spec-reference.md) ·
[references/style-guide.md](references/style-guide.md) ·
[references/imagegen-lineart.md](references/imagegen-lineart.md).
Self-test: `python3 <skill>/scripts/selftest.py`.
