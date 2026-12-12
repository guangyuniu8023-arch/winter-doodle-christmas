---
name: winter-doodle-christmas
description: >-
  Create restrained, hand-drawn winter / Christmas doodle photos in the exact cohesive
  "fluffy crayon + soft marker" aesthetic of the reference photos (毛绒笔/棉花笔/蜡笔/柔光) using a
  rock-solid Code-First Hybrid architecture in Python-sandbox Agent environments.
  Always inspects and triages EVERY input photo first into two tracks:
  (Track A — 100% Pure Python Deterministic Rendering, ZERO image-model calls) for natural
  lifestyle/travel/street/winter/portrait photos, prioritizing coloured fluffy rings (`rings`) and
  human Christmas tree (`human_tree`) for full-body or legs-visible half-body solo photos, rendered
  pixel-faithfully via scripts/make_doodle.py (bundled brushes, U^2-Net-p 3D wrap occlusion, YuNet
  face avoidance, and 10 handwriting fonts — zero face drift, zero typos, instant multi-photo batch);
  (Track B — Clean Photoshoot + Pure Python Doodles) for photos unsuitable for direct overlay
  (ID/passport photos, tight headshots/大头照, formal studio/office shots, or scenes that cannot
  naturally carry a winter Christmas vibe): Step B1 uses the image model ONLY to generate a clean,
  doodle-free 35mm snowy film photoshoot preserving the user's exact face/identity, and Step B2
  renders the exact single doodle template & text deterministically with scripts/make_doodle.py.
  Preserves strict 1-to-1 output count (1 photo -> 1 output; N photos -> N independent outputs) with
  quality-first variety. Use for requests like 「给照片加圣诞涂鸦」, 「加和参考图一样的笔触和圣诞小元素」,
  「冬日手绘涂鸦」, 「证件照/大头照做圣诞涂鸦写真」, "add Christmas doodles to my photo".
license: "MIT"
---

# Winter Doodle Christmas

Turns uploaded photo(s) into cohesive, restrained hand-doodled winter/Christmas works matching the
exact visual language of [assets/style-refs/](assets/style-refs/) — using **deterministic Python
doodle rendering (`scripts/make_doodle.py`)** as the primary engine so results are 100% stable,
pixel-faithful to original faces, typo-free in both English and Chinese, and instant across
multi-photo batches.

## Hard rules (read first — never violate)

1. **CODE-FIRST DETERMINISTIC DOODLES (默认纯 Python 渲染涂鸦，彻底告别生图抽卡!):**
   - **Track A (photos suitable for direct overlay):** **DO NOT call any image-generation model!**
     Render 100% deterministically with `python3 <skill>/scripts/make_doodle.py`. Original photos
     and faces stay 100% pixel-exact, English/Chinese lettering has zero typos, `u2netp.onnx`
     handles 3D body-wrap occlusion automatically, and `N` photos render in seconds in one command.
   - **Track B (unsuitable photos — ID/passport, extreme headshots, sterile/formal scenes):**
     - **Step B1:** call the image-generation model **ONLY to generate a 100% clean, doodle-free,
       text-free 35mm snowy film photoshoot** preserving the user's real face/identity
       (`/tmp/wdc_base_<name>.png`). Because the model doesn't have to draw doodles or spell text,
       likeness and film realism stay rock-solid.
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
     stance, thighs/knees or full legs visible, basic side breathing room), **PRIORITIZE `rings`
     (彩色毛绒圆环) and `human_tree` (人形圣诞树)** first (unless the user explicitly requested
     another style).
   - **Never force direct overlay onto unsuitable photos:** ID/passport photos, extreme tight
     headshots (大头照), and formal/incompatible scenes MUST route to **Track B**.

4. **ONE TEMPLATE PER PHOTO, CLOSED WHITELIST & QUALITY-FIRST DIVERSITY (单图单风格 + 克制留白 + 效果优先的多样性):**
   - Pick **EXACTLY ONE** of the 8 templates per photo. Leave **70–85% of the photo clean**.
   - **Allowed elements ONLY:** the 10 template-native elements + at most 1–2 of the 4 optional core
     Christmas extras (`--extras` / `--hats`: `santa_hat`, `gift`, `candy_cane`, `snowman`, OFF by
     default; never combine `santa_hat` with `mitten` or `human_tree`).
   - **STRICTLY FORBIDDEN:** `house` (removed), reindeer, antlers, gingerbread men, cocoa mugs,
     bells, stockings, wreaths, fairy lights, hanging baubles, scarves, holly, cartoon characters,
     emojis, or any object outside the whitelist.
   - **Quality-first diversity across multi-photo batches:**
     - Inspect ALL `N` photos first and independently triage each into Track A or Track B.
     - First assign **`rings`** and **`human_tree`** to the strongest eligible full-body /
       legs-visible solo photos (and Track B solo photoshoots).
     - For remaining Track A photos, pick the best **unused** template ONLY from templates that
       **genuinely fit** the photo's framing/pose/scene. **NEVER force a mismatched template just to
       avoid repeating** — if all genuinely fitting templates are already used, reuse the best fit
       with fresh handwritten text and a different `--seed`.
     - For multiple Track B photos, design genuinely distinct snow scenes & templates across the set
       and generate all Track B Step B1 clean bases together (using 1 native multi-image tool call
       if supported, otherwise parallel calls).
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
   → **`notes`** (pass `--anchor "x,y"` at the exact raised hand/mouth!).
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
   - Warm indoor / dim / night / flash / dark or busy background → **`snowfall`** *(use `--grade none`
     or `--grade soft` on warm indoor/portrait lighting so faces stay warm; use `--grade auto`/`icy`
     on snowy outdoor/flash night scenes)*.
   - Upright upper-body with visible torso and clean space on BOTH left & right sides → **`rings`**.
   - Clean empty wall / window / corner on one side → **`confetti`**.
   - Clean open or dark upper space above the person → **`starry`**.

### For **Track B** photos (Clean 35mm Snowy Photoshoot + Pure Python Doodles)

- **Single Track B solo photo:** prioritize **`rings`** (snowy pine riverbank full-body candid) or
  **`human_tree`** (snowy evergreen clearing upright full-body with generous headroom for the yellow
  star topper).
- **Single Track B couple photo:** prioritize **`rings`** or **`mitten`** / **`snowfall`**.
- **Multiple Track B photos (or user requests a multi-photo set from 1 photo):** rotate naturally
  across complementary scenes starting with **`rings`** and **`human_tree`**, then **`snowfall`**,
  **`notes`**, **`confetti`**, **`starry`**, **`mitten`**, **`poem`**.

---

## The 8 fixed templates (pick ONE per photo)

| `look` | Reference file | What `make_doodle.py` draws (nothing more!) |
|---|---|---|
| `rings` ⭐ | `assets/style-refs/ref_3_rings.jpg` | 5–6 fuzzy-bristled glowing colourful crayon loops wrapping 3D around the body via `u2netp.onnx` (back arc behind body, front arc in front), 3 white fluffy snowflakes on loops, 1 slender blue crayon phrase (`&` in white) |
| `human_tree` ⭐ | `assets/style-refs/ref_3_rings.jpg` | Same fuzzy-bristled glowing wrap loops tapering narrower at shoulders → wider at feet in a Christmas-tree cone (3D body occlusion), **1 glowing pale-yellow star floating above the head**, 3 white snowflakes & 4 tiny soft festive dots on loops, 1 slender crayon phrase |
| `mitten` | `assets/style-refs/ref_2_mitten.jpg` | Giant cloudy-white cotton mitten framing the subject(s) + blue knit cuff at bottom, airbrushed blue polka dots & white cotton dots (off clothes), 1 blue dendritic snowflake, 1 white sketchy heart with caps text |
| `notes` | `assets/style-refs/ref_4_notes.jpg` | Loose upward trail of glowing white music notes rising from `--anchor "x,y"` (raised hand/mouth), 1 bottom line of chalk text + 3 blue asterisks |
| `snowfall` | `assets/style-refs/ref_5_snowfall.jpg` | Varied-size soft out-of-focus bokeh snow orbs & fine dust (faces auto-avoided), 2–3 soft glowing 6-point stars, 1 short chalk title (`first snow` / `初雪`) + tiny snowflake & yellow ring |
| `confetti` | `assets/style-refs/ref_6_confetti.jpg` | 1 short slender blue crayon phrase in open space, soft pastel airbrush dots, 2 crayon snowflakes, 1 small pale-yellow star |
| `poem` | `assets/style-refs/ref_7_poem.jpg` | Stacked pink fluffy mixed-case words (`WinTer / SNow / LOVE`) + tiny pink asterisks/dots, wavy white 5-line music staff with coloured notes, 2 small blue crayon Christmas trees in bottom corners |
| `starry` | `assets/style-refs/ref_8_starry.jpg` | Soft glowing pale-yellow 5-point stars in upper space, delicate thin white script words with pen curls & tiny stars near each person (use `\|` to separate 2 people's texts) |

---

## Execution Workflow (Code-First Hybrid)

### Phase 0: Inspect & Plan ALL Input Photos First

1. Visually inspect ALL `N` uploaded photos and lock the batch plan:
   - `(a) Track`: **Track A** (Pure Python, 0 image-model calls) or **Track B** (Clean Photoshoot +
     Pure Python) + concise reason;
   - `(b) Chosen 1 template` (following Decision Tree + quality-first diversity);
   - `(c) Scene-matched short handwritten text` (distinct per photo; works natively in BOTH English
     and Chinese — no workaround needed! Use `\n` for line breaks, `|` for 2-person `starry`);
   - `(d) Colour grade`: `--grade auto` for outdoor winter scenes; `--grade none` (or `soft`) for
     warm indoor / cozy portraits so warm skin & lighting stay natural.

---

### Phase 1: Track B Step B1 ONLY (skip completely if all photos are Track A!)

Only for photos triaged to **Track B**:
1. Generate the **100% clean, doodle-free, text-free 35mm snowy film photoshoot base** using the
   **Track B — Step B1 Clean Photoshoot Prompt** + matching **Scene Blueprint** in
   [references/ai-paint-mode.md](references/ai-paint-mode.md).
   - Pass **Image 1 = user's original photo** (strict face/identity anchor) and **Image 2 = matching
     `assets/style-refs/ref_*.jpg`** (35mm winter film tone, wardrobe vibe, and framing ONLY — **NO
     doodles, NO text!**).
   - If there are multiple Track B photos, prefer **1 single native multi-image tool call** (if
     supported by the tool) or parallel calls so all bases finish in one wave.
   - Save bases strictly inside `/tmp/wdc_base_<name>.png` (NEVER in the user's output folder).
2. Inspect `/tmp/wdc_base_<name>.png` internally: confirm strong resemblance to the user, natural
   35mm film texture (not plastic CGI), zero premature doodles/text, and generous breathing room for
   the planned template (regenerate once if identity drifted badly).

---

### Phase 2: Deterministic Pure-Python Doodle Rendering (ALL `N` photos — Track A + Track B Step B2!)

1. **Get exact subject boxes (`--subjects`) & optional hand anchor (`--anchor`) in ONE batched command:**
   - Generate coordinate grids in `/tmp/wdc_grid_<name>.jpg` for photos that need precise subject
     framing (`rings`, `human_tree`, `mitten`, `poem`, `notes`, `starry`):
     ```bash
     python3 <skill>/scripts/make_doodle.py BASE_IMAGE --grid /tmp/wdc_grid_<name>.jpg
     ```
     *(Where `BASE_IMAGE` is the user's original `PHOTO` for Track A, or `/tmp/wdc_base_<name>.png`
     for Track B!)*
   - Open all `/tmp/wdc_grid_*.jpg` in parallel and read the normalised `[x0,y0,x1,y1]` box of each
     person/pet (head top to feet/bottom of frame), plus `--anchor "x,y"` for `notes`.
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
   - Optional flags (ONLY when appropriate):
     - `--anchor "x,y"` for `notes` (exact hand/mouth origin);
     - `--extras "gift,snowman"` (ONLY when user asks for extra Christmas items; max 1–2 from
       `gift,candy_cane,snowman`);
     - `--hats "hx0,hy0,hx1,hy1"` (ONLY when user asks for a Santa hat; NEVER on `mitten` or
       `human_tree`).
   - Always route `--spec-out` into `/tmp/wdc_specs/` (or pass `--no-spec`) so ONLY `OUT.png` is
     written to the deliverable path!

---

### Phase 3: Mandatory Visual QA, Instant Surgical Polish & Final Delivery

1. **Open ALL `N` rendered `OUT.png` files in parallel** and check:
   - Face & key props (bouquet, coffee cup, eyes) are 100% clear and unobstructed;
   - For `rings` / `human_tree`: loops wrap cleanly around torso-to-legs with smooth 3D occlusion,
     good left/right breathing room, and (for `human_tree`) the yellow star floats cleanly above the
     head without touching the face or clipping the top edge;
   - Text is clearly readable, well-placed in empty space, and completely typo-free;
   - Sparse 70–85% clean-photo restraint matches `assets/style-refs/`.
2. **Instant deterministic fix (if any element sits awkwardly — takes < 1 second!):**
   - Edit `/tmp/wdc_specs/<name>.spec.json` directly (e.g., move a text `"at"`, adjust `"size"`,
     nudge a snowflake, or delete a stray dot — see [references/spec-reference.md](references/spec-reference.md))
     and re-render cleanly:
     ```bash
     python3 <skill>/scripts/make_doodle.py BASE_IMAGE --spec /tmp/wdc_specs/<name>.spec.json \
         -o OUT.png --no-spec
     ```
   - Or try a fresh `--seed` if you want a slightly different layout.
3. **Deliver ONLY the `N` final `OUT.png` files** (never attach grids, specs, or raw Track B base
   photos). Briefly tell the user for each photo which track (**原图纯代码直出** vs. **氛围写真重绘 + 代码涂鸦**)
   and which single template were matched and why.

---

## References & Self-test

- Track B clean-photoshoot prompts & no-Python AI fallback: [references/ai-paint-mode.md](references/ai-paint-mode.md)
- Spec JSON schema (for surgical element edits): [references/spec-reference.md](references/spec-reference.md)
- Reference aesthetic guide: [references/style-guide.md](references/style-guide.md)
- Custom line-art import: [references/imagegen-lineart.md](references/imagegen-lineart.md)
- Self-test: `python3 <skill>/scripts/selftest.py`
