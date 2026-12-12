# winter-doodle-christmas

给任意照片叠加统一笔触的冬日 / 圣诞手绘涂鸦（毛绒笔、蜡笔、白色马克笔、粉笔点、柔光），风格来自
`assets/style-refs/` 里的 8 张参考图。**原照片像素保持不变**，所有涂鸦都由脚本绘制并叠加在上面；
生图模型只在需要库里没有的图案（驯鹿、雪橇……）时，用来画一张白线稿，再由脚本换成同样的笔触。

![preview](assets/preview_all.jpg)

## 快速使用

```bash
pip install -r requirements.txt            # pillow numpy opencv-python-headless scikit-image

# 1) 坐标网格（绿色框 = 检测到的人脸），用来读出人物框
python3 scripts/make_doodle.py photo.jpg --grid grid.jpg

# 2) 一行命令
python3 scripts/make_doodle.py photo.jpg -o out.png --look rings,confetti \
    --subjects "0.31,0.47,0.52,0.91;0.46,0.48,0.69,0.91" \
    --text "Have fun, be silly\n&\nkeep warm" --extras gift,candy_cane --variants 3

# 3) 微调：编辑 out_2.spec.json 里的元素后重新渲染
python3 scripts/make_doodle.py photo.jpg -o final.png --spec out_2.spec.json
```

8 种 look：`house`（小房子框）· `mitten`（毛绒手套框）· `rings`（彩色蜡笔圆环）· `notes`（音符）·
`snowfall`（光斑初雪）· `confetti`（蜡笔字 + 彩点）· `poem`（粉色毛绒字 + 五线谱 + 圣诞树）·
`starry`（柔光星星 + 手写花体）。圣诞小元素：圣诞树、礼物盒、拐杖糖、铃铛、圣诞袜、雪人、圣诞帽
（也可以通过 `--hats` 直接戴在人头上）、彩球、星星、雪花。

详见 [SKILL.md](SKILL.md)、[references/spec-reference.md](references/spec-reference.md)。
自检：`python3 scripts/selftest.py`。

## 文件

- `scripts/make_doodle.py` – CLI、8 种 look 的自动排版、元素渲染、线稿导入
- `scripts/doodlekit.py` – 笔刷、图形库、手写字、调色
- `scripts/selftest.py` – 全部 look 的冒烟测试
- `scripts/face_detection_yunet_2023mar.onnx` – OpenCV YuNet 人脸检测（Apache-2.0）
- `fonts/` – 手写字体（OFL / Apache，见 `fonts/licenses/`）
- `examples/` – 示例 spec 与线稿
- `assets/style-refs/` – 风格参考图（用户提供）

## 可选模式 B：生图模型直接画 + 脚本还原原图

```bash
# 生图模型按 references/ai-paint-mode.md 的提示词编辑照片后：
python3 scripts/restore_original.py photo.jpg model_edit.png -o out.png --subjects "x0,y0,x1,y1"
# out.mask.png = 保留了模型像素的地方；out.check.jpg = 原图 | 模型图 | 结果 | 掩膜
```
对齐 → 去掉模型的整体偏色 → 只保留涂鸦笔画（人物身上阈值更严）→ 人脸一律用原图。

![mode B](assets/preview_ai_mode.jpg)

## 开源许可

- 代码与文档采用 [MIT License](LICENSE)。
- 第三方内置资产保留各自原始许可：
  - `fonts/*`：SIL Open Font License 1.1 / Apache-2.0（见 `fonts/licenses/`）
  - `scripts/face_detection_yunet_2023mar.onnx`：OpenCV Zoo YuNet（MIT / Apache-2.0）
  - `scripts/u2netp.onnx`：U²-Net（Apache-2.0）
  - `assets/style-refs/*`：风格参考样例图，仅供效果参考
