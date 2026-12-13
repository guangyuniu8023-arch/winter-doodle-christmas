# winter-doodle-christmas

给任意照片打造与 `assets/style-refs/` 参考图系列一致的**冬日 / 圣诞手绘涂鸦照片**（毛绒笔、棉花笔、蜡笔、白色马克笔、柔光），采用**纯代码优先的稳态双轨架构（Code-First Hybrid）**，彻底告别生图模型画涂鸦不稳定、拼错字母、毁脸和额度受限问题。

**核心双轨流程（先看图分诊 → 纯代码确定性画涂鸦）**：
1. **轨道 A（适合直涂的生活/街拍/雪景/暖光人像/情侣/宠物/静物照）→ 100% 纯 Python 确定性渲染（0 次生图模型调用！）**：
   - 多图强烈推荐走 `--batch ... --out-dir DIR --no-spec`，按 12 大视觉家族自动分配不撞款，**`human_tree` 与 `rings` 在 `<= 7` 张批次中硬性各最多 1 张**（静物/花束照自动避开绕身款与圣诞帽）；
   - 直接调用 `scripts/make_doodle.py`（内置 8 种真实毛绒/蜡笔/柔光笔刷、`u2netp.onnx` 自动人物抠图实现 3D 前后绕身遮挡、YuNet 人脸避让、10 套中英文手写字体弹性抖动渲染）；
   - **原图与人脸 100% 无损、中英文零错字、0 星光成本、多张图几秒钟一次性全部独立出齐**，且支持改 `/tmp/*.spec.json` 秒级精调单个元素位置。
2. **轨道 B（不适合直涂的照片：证件照 / 大头照 / 过于正式或无冬日氛围照）→ 纯净雪景写真 + 纯代码叠涂鸦**：
   - **Step B1**：生图模型**只负责生成 100% 纯净、无涂鸦无文字的 35mm 冬日雪景胶片写真底图**（保真本人五官 + 参考图同款冬装与留白构图，任务单一、稳定性大涨；多张轨道 B 图支持单次多图调用一次性出齐）；
   - **Step B2**：直接用 `scripts/make_doodle.py` 在纯净写真底图上叠单风格圣诞涂鸦与手写字，确保涂鸦 100% 稳定、绝不毁脸、零错字。
3. **多图逻辑**：保持 **1 张输入图 = 严格 1 张最终成品图（N 张输入 = N 张独立成品）**，支持 A/B 轨道混合批处理，遵循**「效果好优先于凑不重样」**原则，在契合画面的模板中尽量不重样、文案全不重复。

![pure-code-preview](assets/preview_all.jpg)

## 15 种参考图同源模板（每张图只选 1 种，9–15 张多图轻松零重样）

- **全身 / 露腿单人首选**：**`rings` ⭐（轮廓贴合彩色毛绒圆环 3D 绕身）** · **`human_tree` ⭐（轮廓贴合微锥形人形圣诞树 + 头顶柔光黄星）**
- **日常人像 / 萌宠 / 花束 / 静物 / 街拍通用（严格沿用参考图马卡龙柔和色板 + 排版优先设计）**：`heart_badge`（`ref_2` 同款斜置草稿爱心手写徽章 + 蓝雪花喷枪雪点）· `ribbon_bow`（`ref_7` 同款 `*`/`o` 微标排版 + 柔粉白丝带蝴蝶结）· `ornament_drop`（马卡龙手绘垂挂圣诞彩球 + `ref_8` 卷须花体）· `santa_cozy`（柔红蜡笔圣诞帽 + `ref_5` 标题雪花小黄圈微排版）· `garland`（顶部柔光彩灯 + `ref_4` 底部蓝色米字星副标题）· `polaroid_doodle`（手绘白框 + `ref_7` 蓝蜡笔轻盈涂鸦圣诞树 + 胶片印章体）· `candy_frame`（柔色条纹拐杖糖 + 棉花小雪人/礼物盒/圣诞袜 + `ref_3` 三行 `&` 排版）
- **经典氛围 & 开阔雪景**：`snowfall`（柔光光斑初雪）· `starry`（柔光星星 + 细笔花体）· `confetti`（手抖蜡笔短句 + 彩点雪花）· `notes`（上升音符，`--anchor "x,y"`）· `mitten`（棉花笔大手套框）· `poem`（粉色毛绒词串 + 五线谱 + 圣诞树）

> `rings` / `human_tree` 内置基于 `u2netp.onnx` 抠图掩膜的**逐层轮廓贴合算法**，彩环紧贴人物真实身形与腿部曲线（只留 ~14–24% 轻盈余量），不会出现比主体宽出很多的违和大光圈；**画面手写文案默认一律使用简短有氛围感的英文短句**（搭配 8 套风格各异的英文手写体，除非用户明确指定中文文案，否则不主动写中文）；大头照 / 证件照自动走「纯净雪景写真 + 纯代码涂鸦」。

## 脚本使用

```bash
pip install -r requirements.txt  # pillow numpy opencv-python-headless scikit-image

# 1. 多图一键防撞款批处理（强烈推荐！0 撞款、human_tree <= 1、rings <= 1、英文短句自动去重）
python3 scripts/make_doodle.py --batch p1.jpg p2.jpg p3.jpg p4.jpg p5.jpg --out-dir out_dir --no-spec

# 2. 单图精调：先导出 0~1 坐标网格到 /tmp，再渲染指定模板
python3 scripts/make_doodle.py photo.jpg --grid /tmp/wdc_grid.jpg
python3 scripts/make_doodle.py photo.jpg -o out.png --look human_tree \
    --subjects "0.31,0.22,0.68,0.95" \
    --text "Merry\nChristmas" \
    --grade auto \
    --spec-out /tmp/wdc_specs/photo.spec.json

# 3. 如有细微位置需要调整，直接微调 /tmp/wdc_specs/photo.spec.json 后 <1 秒重绘
python3 scripts/make_doodle.py photo.jpg --spec /tmp/wdc_specs/photo.spec.json -o out.png --no-spec
```

详见 [SKILL.md](SKILL.md)、[references/ai-paint-mode.md](references/ai-paint-mode.md)、[references/style-guide.md](references/style-guide.md)、[references/spec-reference.md](references/spec-reference.md)。
自检：`python3 scripts/selftest.py`。

## 文件

- `scripts/make_doodle.py` – 主渲染引擎（15 套统一风格模板、`--batch` 视觉家族防撞款规划器、坐标网格、3D 绕身遮挡、人脸避让、spec 秒级精调）
- `scripts/doodlekit.py` – 本地笔刷引擎（8 种毛绒/棉花/蜡笔/柔光笔触、图形库、弹性手抖单线重画手写字）
- `scripts/segment.py` & `scripts/u2netp.onnx` – 轻量主体抠图（Apache-2.0，支持 `onnxruntime` → `cv2.dnn` → `GrabCut` 自动降级）
- `scripts/face_detection_yunet_2023mar.onnx` – OpenCV YuNet 人脸检测（MIT / Apache-2.0）
- `scripts/restore_original.py` – 备用原图还原脚本（仅在手动使用生图模型叠涂鸦时使用）
- `scripts/selftest.py` – 全套冒烟测试
- `references/ai-paint-mode.md` – 轨道 B 纯净 35mm 雪景氛围写真提示词与 8 套分镜蓝图（及无 Python 备用提示词）
- `references/style-guide.md` – 7 张参考图的胶片摄影质感与涂鸦风格指南
- `fonts/` – 10 套中英文手写字体（OFL / Apache，见 `fonts/licenses/`）
- `assets/style-refs/` – 7 张风格参考图

## 开源许可

- 代码与文档采用 [MIT License](LICENSE)。
- 第三方内置资产保留各自原始许可：
  - `fonts/*`：SIL Open Font License 1.1 / Apache-2.0（见 `fonts/licenses/`）
  - `scripts/face_detection_yunet_2023mar.onnx`：OpenCV Zoo YuNet（MIT / Apache-2.0）
  - `scripts/u2netp.onnx`：U²-Net（Apache-2.0）
  - `assets/style-refs/*`：风格参考样例图，仅供效果参考
