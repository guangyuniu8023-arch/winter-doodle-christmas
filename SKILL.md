---
name: winter-doodle-christmas
description: >-
  Create rich, restrained hand-drawn winter / Christmas doodle photos in the exact cohesive
  "fluffy crayon + cotton marker + soft glow" sticker-app aesthetic of the reference photos
  (毛绒笔/棉花笔/蜡笔/柔光) using a rock-solid Code-First Hybrid architecture with 15 distinct
  reference-aligned templates (sharing the exact soft macaron palette, typography-first layout, and
  hand-drawn micro-clusters of assets/style-refs/) so multi-photo batches (up to 9-15 photos) have
  genuine rich variety with ZERO boring repeats.
  Always inspects and triages EVERY input photo first into two tracks:
  (Track A — 100% Pure Python Deterministic Rendering, ZERO image-model calls) for natural
  lifestyle/travel/street/winter/portrait/pet/object photos, using built-in `--batch` visual-family
  planning so multi-photo batches ALWAYS have genuine rich variety with HARD anti-repeat caps
  (`human_tree` AT MOST 1 per batch <= 7 photos, `rings` AT MOST 1 per batch <= 7 photos, zero
  repeated looks or families across 15 unified templates: `human_tree`, `rings`, `heart_badge`,
  `ribbon_bow`, `ornament_drop`, `santa_cozy`, `garland`, `polaroid_doodle`, `candy_frame`,
  `snowfall`, `starry`, `confetti`, `notes`, `mitten`, `poem`), each paired with distinct English
  handwritten phrases & curated fonts (`--font`);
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
doodle rendering (`scripts/make_doodle.py`)** across **15 unified templates** so results are 100%
stable, pixel-faithful to original faces, silhouette-fitted (no oversized detached rings), typo-free
in both English and Chinese, and guaranteed diverse across multi-photo sets via `--batch`.

## Hard rules (read first — never violate)

0. **ZERO CONFIRMATION GATES — SILENT PLANNING & DIRECT END-TO-END DELIVERY (零确认门，严禁停下来向用户确认!):**
   - **NEVER** pause to ask the user for confirmation before rendering or generating: do NOT post a look-allocation table asking "可以吗 / 是否开始", do NOT ask "是否继续" between photos in a batch, and do NOT send intermediate Track B base photos for user approval.
   - Inspect all uploaded photos → silently decide tracks, looks, and English phrases internally → run end-to-end → deliver all final `OUT.png` images in one shot (only ask if the user provided no photo or explicitly asked for a plan first).

1. **CODE-FIRST DETERMINISTIC DOODLES (默认纯 Python 渲染涂鸦，告别生图抽卡!):**
   - **Track A (photos suitable for direct overlay):** **DO NOT call any image-generation model!**
     Render 100% deterministically with `python3 <skill>/scripts/make_doodle.py`. Original photos
     and faces stay 100% pixel-exact, English/Chinese lettering has zero typos, `u2netp.onnx`
     automatically segments the subject silhouette for snug 3D body-wrap occlusion, and `N` photos
     render in seconds in one batched command.
   - **Track B (unsuitable photos — ID/passport, extreme headshots, sterile/formal scenes):**
     - **Step B1:** call the image-generation model **ONLY to generate a 100% clean, doodle-free,
       text-free 35mm snowy film photoshoot** strictly locking **100% exact subject features & IP
       identity** (human facial structure/eyewear/hair, pet breed/markings/eyes, IP character/plush/
       anime/figurine exact design & colors, brand logos & object details — zero beautifying,
       redesign, or IP drift!) (`/tmp/wdc_base_<name>.png`). If subject features or IP drift at all
       on internal inspection, retry once with tighter locks; if still drifted, fall back to Track A
       pixel-exact overlay so subject & IP are NEVER altered.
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

3. **PHOTO-FIRST TRIAGE & HARD BATCH DIVERSITY CAPS (先看图分诊 + 硬性多图多样性上限，严禁人形圣诞树扎堆!):**
   - Visually inspect EVERY input photo FIRST and diagnose:
     **(1) Suitability (Track A vs. Track B)**,
     **(2) Subject count, bounding box, & framing**,
     **(3) Pose, action/hand anchor, lighting/warmth, props, and empty space**.
   - **HARD ANTI-MONOTONY CAP (绝对禁止 5 张图出 2~3 张人形圣诞树!):**
     - In ANY multi-photo batch of `<= 7` photos, **`human_tree` may appear AT MOST ONCE (`<= 1`)**
       and **`rings` may appear AT MOST ONCE (`<= 1`)** — EVEN IF all 5 photos are full-body solo
       standing shots! Pick only the single best-framed full-body photo for `human_tree`, at most 1
       other for `rings`, and spread ALL remaining photos across distinct visual families
       (`santa_cozy`, `garland`, `ornament_drop`, `candy_frame`, `polaroid_doodle`, `ribbon_bow`,
       `heart_badge`, `snowfall`, `confetti`, `starry`, `notes`, `mitten`, `poem`).
     - For **2+ Track A photos**, **ALWAYS prefer `python3 <skill>/scripts/make_doodle.py --batch p1 p2 ... --out-dir OUT_DIR --no-spec`**
       (or pass strictly unique `--look` values obeying the `human_tree <= 1` and `rings <= 1` cap).
       `--batch` enforces `human_tree <= 1`, `rings <= 1`, zero repeated looks, distinct visual
       families, and unique English captions mathematically in code!
   - **Fitted rings:** `make_doodle.py` measures the segmented silhouette contour at every ring height
     via `u2netp.onnx` so rings hug the real body snugly (~14–24% clearance) instead of floating way
     outside the body.
   - **Never force direct overlay onto unsuitable photos:** ID/passport photos, extreme tight
     headshots (大头照), and formal/incompatible scenes MUST route to **Track B**.

4. **ONE TEMPLATE PER PHOTO, UNIFIED REFERENCE DNA & ZERO-REPEAT MULTI-PHOTO VARIETY (单图单风格 + 参考图同源排版 + 多图不重样):**
   - Pick **EXACTLY ONE** of the **15 reference-aligned templates** below per photo. Leave **70–85%
     of the photo clean** and never cover faces.
   - **Unified visual & layout DNA ONLY:** all 15 templates follow the exact design rules of
     [assets/style-refs/](assets/style-refs/): soft winter macaron palette (dusty pink, sky blue,
     soft leaf green, pale butter yellow, soft coral-berry, misty white), airy fluffy/crayon/cotton
     texture (never opaque glossy clipart), and **typography-first open-space composition** (heart
     badge from `ref_2`, 3-line `&` stack from `ref_3`/`ref_6`, asterisk-bookended subtitle from
     `ref_4`, title+snowflake+yellow-ring micro-cluster from `ref_5`, pink `*`/`o`/`.` accents from
     `ref_7`, pen-curl script from `ref_8`).
   - **Multi-photo batch variety (15 templates across 12 distinct visual families = zero repeats!):**
     - Inspect ALL `N` photos first and independently triage each into Track A or Track B.
     - Assign **`human_tree` to AT MOST 1** photo and **`rings` to AT MOST 1** photo in any batch of
       `<= 7` photos (never assign 2+ human trees!).
     - Spread EVERY remaining photo across **DISTINCT visual families** from the other 13 templates
       (`santa_cozy`, `garland`, `ornament_drop`, `candy_frame`, `polaroid_doodle`, `ribbon_bow`,
       `heart_badge`, `snowfall`, `starry`, `confetti`, `notes`, `mitten`, `poem`) — even a 5-photo
       batch of 5 full-body solo shots gets 5 dramatically different looks (e.g., `human_tree`,
       `rings`, `garland`, `candy_frame`, `santa_cozy` or `polaroid_doodle`).
     - Still honor **quality over forced mismatch** (e.g., only use `mitten` / `poem` on wide
       scenic shots and `notes` on raised-hand / snow-toss shots).
     - **Every photo in a batch MUST have distinct, scene-matched short ENGLISH handwritten text.**
       - **ENGLISH BY DEFAULT (默认一律用英文短句，禁止主动写中文!):** Even when the user chats in
         Chinese, ALWAYS render short, aesthetic **English** handwritten phrases on the photos
         (English handwriting looks far cleaner and more cohesive with the sticker-app brushes).
         ONLY render Chinese characters if the user explicitly supplies or specifically demands a
         Chinese phrase (e.g., "在图上写「圣诞快乐」").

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

## Step 2: Template Selection Decision Tree (15 Reference-Aligned Templates)

### For **Track A** photos

1. **User named a specific style or reference** → use that exact template.
2. **FULL-BODY SOLO or LEGS-VISIBLE HALF-BODY SOLO** *(upright solo subject with visible torso +
   thighs/knees/legs visible)*
   → Eligible for **`human_tree`** (AT MOST 1 per batch `<= 7`!) and **`rings`** (AT MOST 1 per
   batch `<= 7`!). Once `human_tree` (1) and `rings` (1) are already used in a batch, rotate
   additional full-body photos cleanly across **`garland`**, **`santa_cozy`**, **`polaroid_doodle`**,
   **`candy_frame`**, **`ornament_drop`**, **`ribbon_bow`**, **`confetti`**, **`snowfall`**, **`notes`**
   — NEVER output 2+ `human_tree` images in a 5-photo set!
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
   - Sweet/romantic portrait, bouquet, feminine OOTD → **`heart_badge`** (`ref_2`-style tilted
     sketchy white heart with stacked text + dendritic blue snowflake + airbrushed snow puffs) OR
     **`ribbon_bow`** (airy dusty-pink & white ribbon bows + `round` typography cluster with `*`/`o`
     accents).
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

## The 15 reference-aligned templates (pick ONE per photo)

| `look` | Category | What `make_doodle.py` draws (same unified brush & layout DNA!) |
|---|---|---|
| `rings` ⭐ | Full-body / solo priority | 5–6 silhouette-fitted fuzzy glowing colourful crayon loops wrapping 3D around the body via `u2netp.onnx` (snug ~14–24% clearance), 3 crisp fluffy white snowflakes, `kid` (`AnnieUseYourTelescope`) blue crayon phrase (`&` in white) |
| `human_tree` ⭐ | Full-body / solo priority | Same silhouette-fitted glowing wrap loops tapering gently from shoulders to legs in a sculpted Christmas-tree cone (3D body occlusion), **1 glowing pale-yellow star above the head**, 3 crisp white snowflakes, 4 tiny festive dots, tall editorial `tall` (`SueEllenFrancisco`) phrase |
| `heart_badge` | Portrait / bouquet / pet | Directly inspired by `ref_2`: tilted sketchy white heart in the cleanest corner framing stacked `caps`/`cn_round` lines, 1 dendritic sky-blue snowflake, soft airbrushed blue & white snow puffs |
| `ribbon_bow` | Bouquet / sweet portrait | Typography-first `round` (`Gaegu`) / `cn_round` cluster framed by `ref_7`-style pink `*`/`o`/`.` micro-marks, 2 airy dusty-pink & misty-white fluffy ribbon bows in clean margins, 2 sketchy white hearts, golden sparkles |
| `ornament_drop` | Portrait / festive / indoor | 3 soft pastel macaron baubles (coral-berry, butter-gold, sky-blue with gold caps & white cotton zigzags) hanging from the top edge on thin white strings, romantic `script` (`LaBelleAurore`) / `cn_round` text with `ref_8`-style pen curls, 2 snowflakes |
| `santa_cozy` | Portrait / pet | Soft hand-colored coral-red crayon Santa hat tilted on the head, `ref_5`-style micro-title cluster (`school`/`cn_round` text + adjacent snowflake + tiny yellow ring `。`), 2 snowflakes, pastel airbrush dots |
| `garland` | Indoor / object / street | Draped sketchy white fairy-light string across the top margin with 7 pastel glowing bulbs & stars, balanced by a `ref_4`-style bottom white chalk subtitle (`indie`/`cn_round`) bookended by sky-blue asterisks |
| `polaroid_doodle` | Still life / diary / portrait | Loose hand-drawn fluffy-white diary frame hugging outer edges (85% center clean), 2 corner glowing yellow stars, 1 iconic `ref_7`-style airy blue scribble-crayon Christmas tree in the emptiest lower corner, editorial `caps`/`cn_round` caption |
| `candy_frame` | Festive Christmas stickers | Soft macaron filled Christmas stickers in opposite clean corners (striped candy cane + cotton snowman / coral-gold gift box / stocking), `ref_3`-style 3-line balanced `coming`/`cn_round` lettering (`&` in white), 2 crayon snowflakes, pastel dots |
| `snowfall` | Night / flash / warm indoor | Varied-size soft out-of-focus bokeh snow orbs & fine dust (wide face-avoidance margin), 2–3 soft matte glowing 6-point stars, 1 short chalk English title (`first snow` / `snow day`) + tiny snowflake & yellow ring |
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
   - `(b) Chosen 1 template` from the 15 templates (**HARD CAP: `human_tree <= 1` and `rings <= 1`
     per batch of `<= 7` photos**; remaining photos → distinct visual families with zero repeats up
     to 15 photos! For 2+ Track A photos, simply run `--batch` so code guarantees this automatically);
   - `(c) Scene-matched short ENGLISH handwritten text` (distinct per photo — ALWAYS default to short
     aesthetic English phrases like `Have fun, be silly\n&\nkeep warm`, `Merry\nChristmas`,
     `first snow`, `sweet\ndecember`, `warm winter nights`, `WINTER DIARY`, `stay cozy`,
     `Merry\n&\nBright`, `Ho Ho Ho`, `WOULD LIKE TO\nSPEND THIS\nWINTER\nWITH YOU`; NEVER invent
     Chinese text unless the user explicitly asks for Chinese!);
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

1. **Multi-photo Track A fast path (RECOMMENDED for 2+ Track A photos — 100% code-enforced zero-repeat diversity!):**
   ```bash
   python3 <skill>/scripts/make_doodle.py --batch PHOTO1 PHOTO2 PHOTO3 PHOTO4 PHOTO5 \
       --out-dir OUT_DIR --no-spec
   ```
   - Automatically detects faces/subjects, runs `u2netp.onnx` only where needed, enforces **zero repeated looks**, **zero repeated visual families**, **`human_tree <= 1`**, **`rings <= 1`**, and **unique English handwritten phrases** across the entire batch in one command!
   - *(Optional: pass `--exclude look1,look2` if some templates were already used on Track B photos in the same batch.)*
2. **Single-photo or custom-box precision path** (when you need custom `--subjects` for pets/objects or `--anchor` for `notes`):
   - Optionally inspect `/tmp/wdc_grid_<name>.jpg` via `--grid` to read exact normalized `[x0,y0,x1,y1]` boxes (for pets, pass `"faces": [[fx0,fy0,fx1,fy1]]` in a spec JSON so YuNet's human-only detector still knows the pet's face box).
   - Render in one command:
     ```bash
     python3 <skill>/scripts/make_doodle.py BASE_IMAGE -o OUT.png \
         --look <TEMPLATE> \
         --subjects "x0,y0,x1,y1" \
         --text "Have fun, be silly\n&\nkeep warm" \
         --grade <auto|none|soft|film|dreamy|icy> \
         --seed <DISTINCT_INT> \
         --spec-out /tmp/wdc_specs/<name>.spec.json
     ```
   - Optional flags (ONLY when explicitly requested): `--font <kid|tall|coming|school|round|indie|caps|script|cn|cn_round>` to customize typography; `--anchor "x,y"` for `notes`; `--extras` (max 1–2 from `gift,candy_cane,snowman`); `--hats` (never with `mitten`, `human_tree`, `santa_cozy`).
   - Always route `--spec-out` into `/tmp/wdc_specs/` (or pass `--no-spec`) so ONLY `OUT.png` is written to the deliverable folder!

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
