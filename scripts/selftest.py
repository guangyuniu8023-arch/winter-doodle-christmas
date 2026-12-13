#!/usr/bin/env python3
"""Self-test: render every look (plus extras, hats, staff, bokeh and line-art import) on a synthetic
winter photo and check the outputs. Run:  python3 scripts/selftest.py [--keep OUTDIR]"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)


def synthetic(path):
    W, H = 1200, 1000
    y = np.linspace(0, 1, H)[:, None, None]
    sky = np.array([225, 228, 235]) * (1 - y) + np.array([245, 246, 250]) * y
    img = np.repeat(sky, W, axis=1).astype(np.uint8)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    d.polygon([(0, 520), (250, 380), (480, 500), (760, 360), (1200, 520), (1200, 560), (0, 560)], fill=(120, 130, 150))
    d.rectangle([0, 540, W, H], fill=(246, 247, 250))
    for x0, col in ((440, (30, 40, 60)), (600, (225, 215, 200))):
        d.ellipse([x0 + 40, 520, x0 + 110, 590], fill=(90, 70, 60))
        d.rectangle([x0 + 20, 590, x0 + 130, 760], fill=col)
        d.rectangle([x0 + 30, 760, x0 + 120, 900], fill=(20, 20, 30))
        d.line([(x0 + 25, 600), (x0 - 20, 470)], fill=col, width=22)
        d.line([(x0 + 125, 600), (x0 + 170, 470)], fill=col, width=22)
    im.save(path)
    return [[0.36, 0.46, 0.5, 0.91], [0.49, 0.46, 0.65, 0.91]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", help="write outputs here instead of a temp dir")
    a = ap.parse_args()
    out = a.keep or tempfile.mkdtemp(prefix="wdc_")
    os.makedirs(out, exist_ok=True)
    photo = os.path.join(out, "synthetic.jpg")
    subs = synthetic(photo)
    sb = ";".join(",".join(f"{v:.3f}" for v in b) for b in subs)
    reindeer = os.path.join(SKILL, "examples", "lineart_reindeer.jpg")
    jobs = {
        "rings": ["--look", "rings", "--extras", "gift"],
        "human_tree": ["--look", "human_tree"],
        "santa_cozy": ["--look", "santa_cozy"],
        "garland": ["--look", "garland"],
        "polaroid": ["--look", "polaroid_doodle"],
        "ribbon_bow": ["--look", "ribbon_bow"],
        "ornament": ["--look", "ornament_drop"],
        "candy_frame": ["--look", "candy_frame"],
        "heart_badge": ["--look", "heart_badge"],
        "mitten": ["--look", "mitten"],
        "notes": ["--look", "notes", "--text", "送给我身处冬天的朋友"],
        "snowfall": ["--look", "snowfall", "--text", "初雪"],
        "confetti": ["--look", "confetti", "--extras", "tree,candy_cane,snowman"],
        "poem": ["--look", "poem"],
        "starry": ["--look", "starry", "--text", "Winter\njust is\nromantic|Winter\nis for\nfriends"],
        "hats": ["--look", "confetti", "--hats", "0.39,0.5,0.47,0.6;0.53,0.5,0.61,0.6", "--text", ""],
    }
    if os.path.exists(reindeer):
        spec = os.path.join(out, "img_spec.json")
        with open(spec, "w") as f:
            json.dump({"look": "confetti", "subjects": subs, "text": "Merry\nChristmas",
                       "elements": [{"type": "image", "src": reindeer, "box": [0.04, 0.55, 0.3, 0.95],
                                     "brush": "fluffy", "color": "#ffffff"}]}, f)
        jobs["lineart"] = ["--spec", spec]
    ok = True
    for name, args in jobs.items():
        o = os.path.join(out, f"{name}.png")
        cmd = [sys.executable, os.path.join(HERE, "make_doodle.py"), photo, "-o", o, "--subjects", sb] + args
        r = subprocess.run(cmd, capture_output=True, text=True)
        good = r.returncode == 0 and os.path.exists(o)
        if good:
            src = np.asarray(Image.open(photo).convert("RGB"), np.float32)
            res = np.asarray(Image.open(o).convert("RGB"), np.float32)
            changed = (np.abs(res - src).max(2) > 12).mean()
            good = res.shape == src.shape and changed > 0.002
            note = f"{changed * 100:.1f}% pixels changed"
        else:
            note = r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "no output"
        ok &= good
        print(f"[{'ok' if good else 'FAIL'}] {name:9s} {note}")
        # re-render from the resolved spec must work too
        if good:
            r2 = subprocess.run([sys.executable, os.path.join(HERE, "make_doodle.py"), photo, "-o",
                                 os.path.join(out, f"{name}_rerender.png"), "--spec",
                                 os.path.splitext(o)[0] + ".spec.json"], capture_output=True, text=True)
            if r2.returncode:
                ok = False
                print(f"[FAIL] {name} re-render: {r2.stderr.strip().splitlines()[-1]}")
    # test 5-photo --batch diversity (0 repeats, human_tree <= 1, rings <= 1, 5 distinct families)
    batch_photos = []
    for idx in range(5):
        bp = os.path.join(out, f"batch_src_{idx}.jpg")
        synthetic(bp)
        batch_photos.append(bp)
    batch_dir = os.path.join(out, "batch_out")
    rb = subprocess.run([sys.executable, os.path.join(HERE, "make_doodle.py"),
                         "--batch", *batch_photos, "--out-dir", batch_dir, "--no-spec"],
                        capture_output=True, text=True)
    batch_looks = []
    batch_fams = []
    for line in rb.stdout.splitlines():
        if "(looks: " in line:
            lk = line.split("(looks: ")[1].split(";")[0].strip()
            batch_looks.append(lk)
        if "family: " in line:
            fm = line.split("family: ")[1].split(";")[0].strip()
            batch_fams.append(fm)
    good_b = (rb.returncode == 0 and len(batch_looks) == 5 and len(set(batch_looks)) == 5
              and len(set(batch_fams)) == 5 and batch_looks.count("human_tree") <= 1
              and batch_looks.count("rings") <= 1)
    ok &= good_b
    print(f"[{'ok' if good_b else 'FAIL'}] batch(5)  looks={batch_looks} fams={batch_fams}")

    # mode B: simulate an image-model edit (doodles + small shift + colour drift + rescale + jpeg)
    rings = os.path.join(out, "rings.png")
    if os.path.exists(rings):
        import cv2
        a_ = np.asarray(Image.open(rings).convert("RGB")).astype(np.float32)
        H, W = a_.shape[:2]
        M = np.float32([[1.012, 0.002, -7], [-0.002, 1.01, -5]])
        b_ = cv2.warpAffine(a_, M, (W, H), borderMode=cv2.BORDER_REFLECT) * [1.04, 0.98, 0.94] + [5, 2, -3]
        b_ = cv2.resize(np.clip(b_, 0, 255).astype(np.uint8), (int(W * 0.8), int(H * 0.8)))
        fake = os.path.join(out, "fake_model_edit.jpg")
        Image.fromarray(b_).save(fake, quality=85)
        res = os.path.join(out, "restored.png")
        r = subprocess.run([sys.executable, os.path.join(HERE, "restore_original.py"), photo, fake, "-o", res,
                            "--subjects", sb], capture_output=True, text=True)
        good = r.returncode == 0 and os.path.exists(res)
        if good:
            info = json.loads(r.stdout)
            o_ = np.asarray(Image.open(photo).convert("RGB")).astype(np.float32)
            rr = np.asarray(Image.open(res).convert("RGB")).astype(np.float32)
            m_ = np.asarray(Image.open(info["mask"])).astype(np.float32) / 255
            outside = float(np.abs(rr - o_)[m_ < 0.01].mean())
            good = outside < 0.5 and 0.005 < info["kept_model_pixels"] < 0.3
            note = f"kept {info['kept_model_pixels'] * 100:.1f}% model pixels, outside-mask error {outside:.2f}"
        else:
            note = r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "no output"
        ok &= good
        print(f"[{'ok' if good else 'FAIL'}] restore   {note}")
    print("outputs in", out)
    print("ALL OK" if ok else "SOME TESTS FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
