# winter-doodle-christmas

给任意照片加上和 `assets/style-refs/` 里 8 张参考图同样笔触（毛绒笔、棉花笔、蜡笔、白色马克笔、柔光）和克制构图的冬日 / 圣诞手绘涂鸦。

**核心流程（生图模型画涂鸦 + 脚本保原图）**：
1. 每次只根据画面构图，从 8 种参考图风格里**挑 1 种**（严禁堆砌多种风格或乱加未要求的圣诞元素）。
2. 把**原图 + 对应参考图**交给生图模型直接在照片上画涂鸦（笔触、手写字、前后遮挡与画面贴合度最自然）。
3. 运行 `scripts/restore_original.py` **脚本保原图**：对齐、去偏色、只提取涂鸦笔画区域，其余非涂鸦像素及**所有人脸**全部还原回原图。

![preview](assets/preview_ai_mode.jpg)

## 8 种固定模板（每张图只选 1 种，严禁白名单外自由发挥）

- **`rings` ⭐（彩色毛绒圆环绕身）** · **`human_tree` ⭐（人形圣诞树：上窄下宽毛绒彩线绕身 + 头顶柔光黄星 + 雪花彩点）**
- `mitten`（棉花笔大手套框）· `notes`（上升音符）· `snowfall`（柔光光斑初雪）· `confetti`（抖动蜡笔短句 + 少量彩点）· `poem`（粉色毛绒词串 + 五线谱 + 圣诞树）· `starry`（柔光星星 + 细笔花体）

> 小房子模板已移除；直立人像/情侣/宠物优先推荐 `rings` 或 `human_tree`；近景半身人像不套 `mitten` / `poem`。核心可选圣诞点缀仅限 4 个（`santa_hat`、`gift`、`candy_cane`、`snowman`）。

## 脚本使用

```bash
pip install -r requirements.txt  # pillow numpy opencv-python-headless scikit-image

# 主流程后处理：模型编辑完照片后，把涂鸦以外的像素和人脸还原回原图
# 输出目录只写最终的 out.png；调试用的 mask.png 和 check.jpg 默认放进系统临时目录 /tmp/winter_doodle_debug/
python3 scripts/restore_original.py photo.jpg /tmp/model_edit.png -o out.png \
    --subjects "0.31,0.47,0.52,0.91;0.46,0.48,0.69,0.91"

# 备用纯脚本模式（无生图模型，或需要给成品补精确中文/英文手写字时）
python3 scripts/make_doodle.py photo.jpg -o out.png --look rings \
    --subjects "0.31,0.47,0.52,0.91;0.46,0.48,0.69,0.91" \
    --text "Have fun, be silly\n&\nkeep warm"
```

详见 [SKILL.md](SKILL.md)、[references/ai-paint-mode.md](references/ai-paint-mode.md)、[references/spec-reference.md](references/spec-reference.md)。
自检：`python3 scripts/selftest.py`。

## 文件

- `scripts/restore_original.py` – 主流程后处理：对齐、去偏色、提取涂鸦掩膜（含浅底白笔检测）、还原原图与人脸
- `scripts/make_doodle.py` – 纯脚本渲染 / 补字备用工具
- `scripts/doodlekit.py` – 本地笔刷引擎（8 种笔触、图形库、单线重画手写字）
- `scripts/segment.py` & `scripts/u2netp.onnx` – 轻量主体抠图（Apache-2.0）
- `scripts/face_detection_yunet_2023mar.onnx` – OpenCV YuNet 人脸检测（MIT / Apache-2.0）
- `scripts/selftest.py` – 全套冒烟测试（含原图还原验证）
- `references/ai-paint-mode.md` – 8 种风格对应的生图编辑提示词模板
- `fonts/` – 手写字体（OFL / Apache，见 `fonts/licenses/`）
- `assets/style-refs/` – 8 张风格参考图

## 开源许可

- 代码与文档采用 [MIT License](LICENSE)。
- 第三方内置资产保留各自原始许可：
  - `fonts/*`：SIL Open Font License 1.1 / Apache-2.0（见 `fonts/licenses/`）
  - `scripts/face_detection_yunet_2023mar.onnx`：OpenCV Zoo YuNet（MIT / Apache-2.0）
  - `scripts/u2netp.onnx`：U²-Net（Apache-2.0）
  - `assets/style-refs/*`：风格参考样例图，仅供效果参考
