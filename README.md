# winter-doodle-christmas

给任意照片打造与 `assets/style-refs/` 参考图系列一致的**冬日 / 圣诞手绘涂鸦照片**（毛绒笔、棉花笔、蜡笔、白色马克笔、柔光），并具备**智能看图分诊双轨流程**，适配全身照、日常照、大头照、证件照及多图混合批次。

**核心双轨与环境自适应流程（先看图分诊 → 分轨执行 → 自动适配平台能力）**：
1. **先做图像适配度与构图判断**：
   - **轨道 A（原图直涂）**：适合自然生活照、旅拍、街拍、雪景、暖光室内/咖啡馆、情侣、宠物等照片。其中**全身单人照、能看到腿的半身单人照优先使用 `rings`（彩色毛绒圆环）和 `human_tree`（人形圣诞树）**。本地 Python 环境会运行 `scripts/restore_original.py` 将非涂鸦像素及**所有人脸**像素级还原回原图。
   - **轨道 B（参考图氛围写真重绘 + 圣诞涂鸦，自动适配一步 / 两步）**：针对不适合直接叠涂鸦的照片（如**证件照、大头照、过于正式的商务/办公照或完全无法营造圣诞冬日氛围的照片**）：
     - **移动端 / 按次确认扣费 / 无本地 Python 平台（如 Seedream 等 AI 创作 App）**：自动采用**一步直出**（1 次调用直接生成保留本人真实五官的 35mm 雪景胶片写真 + 单风格涂鸦），省一半星光且不漏中间底图；
     - **本地 Shell + Python 环境**：自动采用**两步法**（Step B1 生成纯净无涂鸦写真底图 → Step B2 叠涂鸦并用 `scripts/restore_original.py` 锁死写真底图与人脸）。
2. **多图一次生成逻辑**：保持 **1 张输入图 = 严格 1 张最终成品图（N 张输入 = N 张独立成品，绝不拼成网格图）**，支持 A/B 轨道混合批次。当生图工具支持**原生单次多图 / 组图批量调用**时，**优先将全部 `N` 张任务打包进 1 次工具调用一次出全图**（避免按次确认平台拦截第 2～N 张）；不支持单次多图参数时再降级为并行多调用。遵循**「效果好优先于凑不重样」**原则，在真正契合画面的风格中尽量不重样、文案全不重复。

![preview](assets/preview_ai_mode.jpg)

## 8 种固定模板（每张图只选 1 种，严禁白名单外自由发挥）

- **`rings` ⭐（彩色毛绒圆环绕身）** · **`human_tree` ⭐（人形圣诞树：上窄下宽毛绒彩线绕身 + 头顶柔光黄星 + 雪花彩点）**
- `mitten`（棉花笔大手套框）· `notes`（上升音符）· `snowfall`（柔光光斑初雪）· `confetti`（抖动蜡笔短句 + 少量彩点）· `poem`（粉色毛绒词串 + 五线谱 + 圣诞树）· `starry`（柔光星星 + 细笔花体）

> 小房子模板已移除；**全身单人照 / 能看到腿的半身单人照优先 `rings` 或 `human_tree`**；大头照 / 证件照等不适合直涂的照片自动走两步法氛围写真重绘；核心可选圣诞点缀仅限 4 个（`santa_hat`、`gift`、`candy_cane`、`snowman`）。

## 脚本使用

```bash
pip install -r requirements.txt  # pillow numpy opencv-python-headless scikit-image

# 轨道 A 后处理：把涂鸦以外的像素和人脸还原回用户原图
# （轨道 B Step B2 同样运行此脚本，但第 1 个参数传 Step B1 生成的纯净写真底图 /tmp/wdc_base.png）
# 输出目录只写最终的 out.png；调试用的 mask.png 和 check.jpg 默认放进系统临时目录 /tmp/winter_doodle_debug/
python3 scripts/restore_original.py photo.jpg /tmp/wdc_edit.png -o out.png \
    --subjects "0.31,0.47,0.52,0.91;0.46,0.48,0.69,0.91"

# 备用纯脚本模式（无生图模型，或需要给成品补精确中文/英文手写字时）
python3 scripts/make_doodle.py photo.jpg -o out.png --look rings \
    --subjects "0.31,0.47,0.52,0.91;0.46,0.48,0.69,0.91" \
    --text "Have fun, be silly\n&\nkeep warm"
```

详见 [SKILL.md](SKILL.md)、[references/ai-paint-mode.md](references/ai-paint-mode.md)、[references/style-guide.md](references/style-guide.md)、[references/spec-reference.md](references/spec-reference.md)。
自检：`python3 scripts/selftest.py`。

## 文件

- `scripts/restore_original.py` – 后处理：对齐、去偏色、提取涂鸦掩膜（含浅底白笔检测）、还原原图/写真底图与人脸
- `scripts/make_doodle.py` – 纯脚本渲染 / 补字备用工具
- `scripts/doodlekit.py` – 本地笔刷引擎（8 种笔触、图形库、单线重画手写字）
- `scripts/segment.py` & `scripts/u2netp.onnx` – 轻量主体抠图（Apache-2.0）
- `scripts/face_detection_yunet_2023mar.onnx` – OpenCV YuNet 人脸检测（MIT / Apache-2.0）
- `scripts/selftest.py` – 全套冒烟测试（含原图还原验证）
- `references/ai-paint-mode.md` – 轨道 A（原图直涂）与轨道 B（两步法雪景胶片氛围写真 + 涂鸦）完整提示词与 8 套分镜蓝图
- `references/style-guide.md` – 7 张参考图的胶片摄影质感与涂鸦风格指南
- `fonts/` – 手写字体（OFL / Apache，见 `fonts/licenses/`）
- `assets/style-refs/` – 7 张风格参考图

## 开源许可

- 代码与文档采用 [MIT License](LICENSE)。
- 第三方内置资产保留各自原始许可：
  - `fonts/*`：SIL Open Font License 1.1 / Apache-2.0（见 `fonts/licenses/`）
  - `scripts/face_detection_yunet_2023mar.onnx`：OpenCV Zoo YuNet（MIT / Apache-2.0）
  - `scripts/u2netp.onnx`：U²-Net（Apache-2.0）
  - `assets/style-refs/*`：风格参考样例图，仅供效果参考
