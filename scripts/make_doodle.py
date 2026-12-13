#!/usr/bin/env python3
"""make_doodle.py - add hand-drawn winter / Christmas doodles on top of a photo.

The photo itself is never redrawn: every doodle is rendered by doodlekit.py and
composited on top (an optional colour grade is the only global change).

Usage
-----
  # 1. coordinate grid to read subject boxes from (look at it, then write the spec)
  python3 make_doodle.py photo.jpg --grid grid.jpg

  # 2. render from a spec (see SKILL.md / examples/)
  python3 make_doodle.py photo.jpg -o out.png --spec spec.json [--variants 3]

  # quick one-liner (prefer ONE single look, matching one reference image)
  python3 make_doodle.py photo.jpg -o out.png --look rings --subjects "0.3,0.25,0.7,0.98" \
      --text "Have fun, be silly\n&\nkeep warm"

Every run also writes OUT.spec.json: the fully resolved element list.  Edit any
element there (move "at", change "size", delete it ...) and re-render with
--spec OUT.spec.json to fine-tune without re-running the auto layout.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import doodlekit as dk  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

WHITE, PINK, BLUE, GREEN, YELLOW, RED = "#ffffff", "#e8679a", "#5b9be6", "#45bf55", "#f3df55", "#e0464f"
PASTELS = ["#f59ab5", "#5ccf6a", "#f6e36b", "#7fb6f0"]
RING_COLORS = ["#e77fb0", "#3fb84a", "#e0609e", "#f2df4b", "#5b9fe8", "#ffffff"]

LOOK_GRADE = {"mitten": "soft", "rings": "none", "human_tree": "none", "notes": "soft", "snowfall": "icy",
              "confetti": "none", "poem": "dreamy", "starry": "soft",
              "santa_cozy": "none", "garland": "none", "polaroid_doodle": "soft", "ribbon_bow": "none",
              "ornament_drop": "none", "candy_frame": "none", "heart_badge": "soft"}
# brush + colour mode used for Christmas extras inside each look
LOOK_XMAS = {"mitten": ("fluffy", False), "rings": ("crayon", False), "human_tree": ("crayon", False),
             "notes": ("marker", True), "snowfall": ("fluffy", False), "confetti": ("crayon", False),
             "poem": ("crayon", False), "starry": ("marker", True),
             "santa_cozy": ("fluffy", False), "garland": ("fluffy", False),
             "polaroid_doodle": ("crayon", False), "ribbon_bow": ("crayon", False),
             "ornament_drop": ("fluffy", False), "candy_frame": ("crayon", False),
             "heart_badge": ("fluffy", False)}
DEFAULT_TEXT = {
    "mitten": "WOULD LIKE TO\nSPEND THIS\nWINTER\nWITH YOU",
    "rings": "Have fun, be silly\n&\nkeep warm",
    "human_tree": "Merry\nChristmas",
    "notes": "Merry Christmas, my friend",
    "snowfall": "first snow",
    "confetti": "Have fun, be silly\n&\nkeep warm",
    "poem": "Winter\nSnow\nLove\nWhite\ndream",
    "starry": "Winter\njust is\nromantic",
    "santa_cozy": "Ho Ho Ho",
    "garland": "warm winter nights",
    "polaroid_doodle": "WINTER DIARY",
    "ribbon_bow": "sweet\ndecember",
    "ornament_drop": "Merry\nChristmas",
    "candy_frame": "Merry\n&\nSweet",
    "heart_badge": "WOULD LIKE TO\nSPEND THIS\nWINTER\nWITH YOU",
}
XMAS_COLORS = {
    "gift": ("#e8545e", "#f6d55c", None), "candy_cane": ("#ffffff", "#e8424f", None),
    "snowman": ("#ffffff", "#f08a24", "#e8424f"), "santa_hat": ("#e8424f", "#ffffff", None),
    "tree": ("#5b8fd9", "#f6d55c", "#ffffff"), "star": ("#f7e27a", None, None),
    "snowflake": ("#ffffff", None, None),
}
XMAS_ALIASES = {"礼物": "gift", "礼物盒": "gift", "拐杖糖": "candy_cane", "雪人": "snowman",
                "圣诞帽": "santa_hat", "圣诞树": "tree", "树": "tree", "星星": "star", "雪花": "snowflake"}


# ============================================================================
# analysis / layout context
# ============================================================================

def detect_faces(rgb: np.ndarray):
    H, W = rgb.shape[:2]
    model = os.path.join(HERE, "face_detection_yunet_2023mar.onnx")
    s = min(1.0, 1024.0 / max(H, W))
    small = cv2.resize(rgb, (int(W * s), int(H * s))) if s < 1 else rgb
    bgr = cv2.cvtColor(small, cv2.COLOR_RGB2BGR)
    out = []
    try:
        det = cv2.FaceDetectorYN.create(model, "", (bgr.shape[1], bgr.shape[0]), 0.72, 0.3, 50)
        _, faces = det.detect(bgr)
        if faces is not None:
            for f in faces:
                x, y, w, h = f[:4] / s
                if w * h > 0.00025 * W * H:
                    out.append([x / W, y / H, (x + w) / W, (y + h) / H])
    except Exception as e:  # pragma: no cover
        print("face detection unavailable:", e, file=sys.stderr)
    if out:  # drop tiny background faces
        big = max((b[2] - b[0]) * (b[3] - b[1]) for b in out)
        out = [b for b in out if (b[2] - b[0]) * (b[3] - b[1]) >= 0.12 * big]
    return out


def faces_to_subjects(faces):
    subs = []
    for x0, y0, x1, y1 in faces:
        fw, fh = x1 - x0, y1 - y0
        cx = (x0 + x1) / 2
        subs.append([max(0, cx - 1.7 * fw), max(0, y0 - 0.35 * fh), min(1, cx + 1.7 * fw), min(1, y0 + 7.5 * fh)])
    return subs


class Ctx:
    def __init__(self, rgb, subjects, faces, rng, text=None, mask=None, font_override=None):
        self.H, self.W = rgb.shape[:2]
        self.u = min(self.H, self.W)
        self.rng = rng
        self.faces = faces or []
        self.subjects = subjects or []
        self.text = text
        self.mask = mask
        self.font_override = font_override
        if self.subjects:
            S = np.array(self.subjects)
            self.S = [S[:, 0].min(), S[:, 1].min(), S[:, 2].max(), S[:, 3].max()]
        else:
            self.S = [0.32, 0.3, 0.68, 0.96]
        # low-res maps
        s = 160.0 / max(self.H, self.W)
        self.lw, self.lh = max(8, int(self.W * s)), max(8, int(self.H * s))
        g = cv2.cvtColor(cv2.resize(rgb, (self.lw, self.lh), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
        g = g.astype(np.float32) / 255.0
        mag = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3))
        mag = cv2.GaussianBlur(mag, (0, 0), 2.0)
        self.busy = np.clip(mag / (np.percentile(mag, 92) + 1e-6), 0, 1.5) / 1.5
        self.subj = np.zeros_like(self.busy)
        for b in self.subjects:
            self._paint(self.subj, b, 1.0, grow=0.01)
        self.face = np.zeros_like(self.busy)
        for b in self.faces:
            self._paint(self.face, b, 1.0, grow=0.02)
        self.occ = np.zeros_like(self.busy)

    # helpers -------------------------------------------------------------
    def nx(self, s):
        return s * self.u / self.W

    def ny(self, s):
        return s * self.u / self.H

    def _paint(self, arr, b, v, grow=0.0):
        x0 = int(max(0, (b[0] - grow) * self.lw)); x1 = int(min(self.lw, math.ceil((b[2] + grow) * self.lw)))
        y0 = int(max(0, (b[1] - grow) * self.lh)); y1 = int(min(self.lh, math.ceil((b[3] + grow) * self.lh)))
        arr[y0:y1, x0:x1] = np.maximum(arr[y0:y1, x0:x1], v)

    def occupy(self, b, grow=0.01):
        self._paint(self.occ, b, 1.0, grow)

    def hits_face(self, b, grow=0.0):
        for f in self.faces:
            if b[0] - grow < f[2] and b[2] + grow > f[0] and b[1] - grow < f[3] and b[3] + grow > f[1]:
                return True
        return False

    def find_spot(self, wn, hn, region=(0, 0, 1, 1), w_subj=4.0, w_busy=1.0, bias=None, mark=True,
                  margin=0.015, spread=1.0, return_cost=False):
        """Best centre for a wn x hn (normalised) box. bias(cx, cy) -> extra cost.
        spread > 1 reserves a larger area around the result so scattered items don't clump."""
        def integ(a):
            return cv2.integral(a.astype(np.float64))
        I = {k: integ(v) for k, v in (("b", self.busy), ("s", self.subj), ("f", self.face), ("o", self.occ))}
        bw, bh = max(1, int(round(wn * self.lw))), max(1, int(round(hn * self.lh)))
        best, bestc = None, 1e9
        step = max(1, self.lw // 60)
        for y in range(0, self.lh - bh + 1, step):
            for x in range(0, self.lw - bw + 1, step):
                cx, cy = (x + bw / 2) / self.lw, (y + bh / 2) / self.lh
                if not (region[0] <= cx <= region[2] and region[1] <= cy <= region[3]):
                    continue
                if x / self.lw < margin or y / self.lh < margin or (x + bw) / self.lw > 1 - margin \
                        or (y + bh) / self.lh > 1 - margin:
                    continue
                area = bw * bh

                def m(k):
                    a = I[k]
                    return (a[y + bh, x + bw] - a[y, x + bw] - a[y + bh, x] + a[y, x]) / area
                c = w_busy * m("b") + w_subj * m("s") + 30 * m("f") + 12 * m("o")
                if bias:
                    c += bias(cx, cy)
                c += self.rng.uniform(0, 0.02)
                if c < bestc:
                    best, bestc = (cx, cy), c
        if best is None:
            return (None, 1e9) if return_cost else None
        if mark:
            sw_, sh_ = wn * spread / 2, hn * spread / 2
            self.occupy([best[0] - sw_, best[1] - sh_, best[0] + sw_, best[1] + sh_])
        return (best, bestc) if return_cost else best

    def text_block(self, text, font_key, px_u, max_w_n):
        """size (u fraction) that fits text into max width, and its normalised w/h."""
        px = px_u * self.u
        w, h = dk.text_size(text, font_key, px)
        if w > max_w_n * self.W:
            px *= max_w_n * self.W / w
            w, h = dk.text_size(text, font_key, px)
        return px / self.u, w / self.W, h / self.H


def pick_font(text, default, cn_style="cn", override=None):
    if text and dk.has_cjk(text):
        if override and override.startswith("cn"):
            return override
        return cn_style
    return override or default


# ============================================================================
# looks  (each mirrors one reference image; returns explicit element dicts)
# ============================================================================

def look_house(c: Ctx, primary=True):
    S, rng = c.S, c.rng
    sw, sh = S[2] - S[0], S[3] - S[1]
    if sw > 0.65 or S[1] < 0.22:
        print("warning: subject is very large/close-up for 'house'; consider 'snowfall', 'confetti', or 'rings'",
              file=sys.stderr)
    els = []
    x0 = max(0.02, S[0] - 0.12 * sw - 0.04)
    x1 = min(0.98, S[2] + 0.12 * sw + 0.04)
    ye = (S[1] - 0.01) if c.faces else (S[1] + 0.08 * sh)
    ye = min(max(ye, 0.2), 0.75)
    y1 = min(1.0, S[3] + 0.06 * sh)
    floor = y1 < 0.97
    y0 = max(0.02, (ye - 0.37 * y1) / 0.63)
    flip = bool(c.busy[: c.lh // 2, : c.lw // 2].mean() > c.busy[: c.lh // 2, c.lw // 2:].mean())
    els.append({"type": "house", "box": [x0, y0, x1, y1], "brush": "marker", "color": WHITE, "width": 1.3,
                "wobble": 0.35, "flip": flip, "opts": {"floor": floor}})
    c.occupy([x0, y0, x1, y0 + 0.4 * (y1 - y0)], grow=0.0)
    if not primary:
        return els
    for i in range(int(rng.integers(2, 4))):
        s = rng.uniform(0.075, 0.105)
        p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), w_subj=6, spread=2)
        if p:
            els.append({"type": "star", "at": list(p), "size": s, "brush": "sketch", "color": WHITE,
                        "accent": "#d9534f", "rot": rng.uniform(-15, 15), "width": 1.4, "opts": {"scribble": True}})
    for typ, n, s in (("asterisk", 3, 0.02), ("cross", 2, 0.016)):
        for _ in range(n):
            p = c.find_spot(2 * c.nx(s) + 0.02, 2 * c.ny(s) + 0.02, w_subj=3, spread=3)
            if p:
                els.append({"type": typ, "at": list(p), "size": s, "brush": "marker", "color": WHITE, "width": 1.1})
    if c.text:
        els += text_free(c, c.text, "caps", "marker", WHITE, 0.045, 0.34)
    return els


def text_free(c, text, font_key, brush, color, px_u, max_w, region=(0, 0, 1, 1), bias=None, line_colors=None,
              rot=None, extra=None, cn_style="cn", w_subj=16.0, w_busy=1.3):
    font_key = pick_font(text, font_key, cn_style=cn_style, override=getattr(c, "font_override", None))
    size, wn, hn = c.text_block(text, font_key, px_u, max_w)
    p = c.find_spot(wn * 1.10, hn * 1.10, region=region, w_subj=w_subj, w_busy=w_busy, bias=bias)
    if not p:
        return []
    el = {"type": "text", "text": text, "at": list(p), "size": size, "font": font_key, "brush": brush,
          "color": color, "rot": float(c.rng.uniform(-4, 4) if rot is None else rot)}
    if line_colors:
        el["line_colors"] = line_colors
    if extra:
        el.update(extra)
    return [el]


def look_mitten(c: Ctx, primary=True):
    S, rng = c.S, c.rng
    sw, sh = S[2] - S[0], S[3] - S[1]
    if sw > 0.55 or S[1] < 0.22:
        print("warning: subject is too large/close-up for 'mitten'; consider 'snowfall', 'confetti', or 'rings'",
              file=sys.stderr)
    cx = (S[0] + S[2]) / 2
    body = max(sw * 1.35, c.nx(0.42))
    Wb = min(0.94, body / 0.75)
    room_r, room_l = 1 - (cx + body / 2), cx - body / 2
    flip = room_l > room_r + 0.05
    x0 = min(max(0.03, cx - (0.6 if flip else 0.4) * Wb), 0.97 - Wb)
    y0 = max(0.03, S[1] - 0.45 * sh)
    Hb = (S[3] + 0.015 - y0) / 0.85
    Hb = min(Hb, 1.12 - y0)
    els = [{"type": "mitten", "box": [x0, y0, x0 + Wb, y0 + Hb], "brush": "cotton", "color": WHITE,
            "accent": BLUE, "width": 1.5, "wobble": 0.4, "flip": flip}]
    if not primary:
        return els
    mb = [x0, y0, x0 + Wb, y0 + Hb]
    # blue airbrushed polka dots + white fuzzy dots inside the mitten body (off the people)
    pts = []
    for want, col, sz in ((6, BLUE, (0.032, 0.044)), (5, WHITE, (0.011, 0.016))):
        tries = 0
        k = 0
        while k < want and tries < 400:
            tries += 1
            u_, v_ = rng.uniform(0.1, 0.68), rng.uniform(0.08, 0.8)
            if flip:
                u_ = 1 - u_
            x, y = mb[0] + u_ * Wb, mb[1] + v_ * Hb
            s = rng.uniform(*sz)
            b = [x - c.nx(s), y - c.ny(s), x + c.nx(s), y + c.ny(s)]
            if not (0.01 < x < 0.99 and 0.01 < y < 0.99) or c.hits_face(b, 0.02):
                continue
            inside_subj = any(q[0] < x < q[2] and q[1] < y < q[3] for q in c.subjects)
            if inside_subj:
                continue
            if any(math.hypot((x - a) * c.W, (y - b_) * c.H) < (s + 0.05) * c.u for a, b_ in pts):
                continue
            pts.append((x, y))
            els.append({"type": "dot", "at": [x, y], "size": s, "brush": "airbrush" if col == BLUE else "cotton",
                        "color": col})
            k += 1
    p = c.find_spot(2 * c.nx(0.085), 2 * c.ny(0.085), region=(mb[0], mb[1], mb[2], mb[3]), w_subj=1.5, w_busy=0.3)
    if p:
        els.append({"type": "snowflake", "at": list(p), "size": 0.085, "brush": "cotton", "color": BLUE,
                    "opts": {"branches": 3}, "width": 1.0})
    # heart with caps text outside the mitten
    c.occupy(mb, grow=0.0)
    r = 0.14
    p = c.find_spot(2 * c.nx(r), 2 * c.ny(r) * 1.1, w_subj=10, bias=lambda x, y: 0.3 * y)
    if p:
        els.append({"type": "heart", "at": list(p), "size": r, "brush": "sketch", "color": WHITE, "width": 1.8,
                    "rot": -10})
        txt = c.text if c.text is not None else DEFAULT_TEXT["mitten"]
        if txt:
            fk = pick_font(txt, "caps")
            px = dk.fit_px(txt, fk, 1.2 * r * c.u, 1.05 * r * c.u, hi=0.1 * c.u)
            els.append({"type": "text", "text": txt, "at": [p[0] + c.nx(0.01), p[1] - c.ny(0.0)],
                        "size": px / c.u, "font": fk, "brush": "marker", "color": WHITE, "rot": -12,
                        "line_gap": 1.12, "width": 1.3})
    return els


def _mask_band(c: Ctx, y_norm: float):
    """Return (cx_norm, hw_norm) of the segmented subject silhouette around y_norm, or None."""
    if c.mask is None:
        return None
    H, W = c.mask.shape[:2]
    y0 = max(0, int((y_norm - 0.032) * H))
    y1 = min(H, max(y0 + 1, int((y_norm + 0.032) * H)))
    cols = np.where(c.mask[y0:y1, :].max(axis=0) > 0.35)[0]
    if len(cols) < max(6, int(0.03 * W)):
        return None
    # trim extreme 2% stray pixels so loose hair/fingers don't blow up ring width
    xl = float(np.percentile(cols, 2)) / W
    xr = float(np.percentile(cols, 98)) / W
    hw = (xr - xl) / 2.0
    if hw < 0.025:
        return None
    return (xl + xr) / 2.0, hw


def look_rings(c: Ctx, primary=True):
    S, rng = c.S, c.rng
    sw, sh = S[2] - S[0], S[3] - S[1]
    ya = (max(f[3] for f in c.faces) + 0.03) if c.faces else (S[1] + 0.28 * sh)
    yb = S[3] - 0.03
    if yb - ya < 0.12:
        ya, yb = S[1] + 0.3 * sh, S[3]
    n = 6 if (yb - ya) > 0.3 else 5
    ys = np.linspace(ya, yb, n)
    slices = [_mask_band(c, float(y)) for y in ys]
    valid_hws = [sl[1] for sl in slices if sl is not None]
    torso_hw = float(np.percentile(valid_hws, 72)) if valid_hws else (sw / 2.0 * 0.85)
    rings = []
    cx = (S[0] + S[2]) / 2
    for i, (y, sl) in enumerate(zip(ys, slices)):
        if sl is not None:
            m_cx, m_hw = sl
            rcx = float(0.75 * m_cx + 0.25 * cx + rng.normal(0, 0.012) * sw)
            # hug real body silhouette snugly: only ~14-24% clearance past each edge (never giant hula hoops!)
            raw_rx = m_hw * rng.uniform(1.14, 1.25) + 0.014
            rx = max(m_hw + 0.016, min(raw_rx, m_hw + 0.056))
            rx = max(rx, torso_hw * 0.72)  # keep ankle rings gracefully proportioned
        else:
            rcx = float(cx + rng.normal(0, 0.022) * sw)
            rx = sw / 2 * rng.uniform(1.06, 1.18)
        rx = min(rx, rcx - 0.03, 0.97 - rcx)
        # confident smooth hand-drawn orbit: both left & right U-turns intact, gap hidden behind body,
        # gentle slight tilt and subtle asymmetry (like ref 3 — never wiggly spaghetti or CAD circles)
        rings.append({"y": float(y + rng.normal(0, 0.008)), "cx": rcx,
                      "rx": float(rx), "ry": float(rx * c.W / c.H * rng.uniform(0.095, 0.13)),
                      "a0": float(-math.pi / 2 + rng.uniform(-0.45, 0.45)),
                      "sweep": float(rng.uniform(1.88, 2.08) * math.pi),
                      "tilt": float(rng.uniform(-0.075, 0.025)),
                      "grow": float(rng.uniform(-0.04, 0.06)),
                      "egg": float(rng.uniform(0.03, 0.08)), "egg_phase": float(rng.uniform(0, 6.28)),
                      "drift": float(rng.uniform(-0.18, 0.22)), "color": RING_COLORS[i % len(RING_COLORS)]})
    els = [{"type": "rings", "rings": rings, "brush": "fluffy", "width": 0.95, "opacity": 0.92,
            "wobble": 0.45, "wrap": True, "subject_box": S}]
    for r in rings:
        c.occupy([r["cx"] - r["rx"], r["y"] - r["ry"], r["cx"] + r["rx"], r["y"] + r["ry"]], grow=0)
    for k, i in enumerate(sorted(rng.choice(n, size=min(3, n), replace=False))):
        r = rings[i]
        side = -1 if k % 2 == 0 else 1
        els.append({"type": "snowflake", "at": [r["cx"] + side * r["rx"] * rng.uniform(0.65, 0.92),
                                                r["y"] - r["ry"] * 0.3],
                    "size": rng.uniform(0.036, 0.046), "brush": "fluffy", "color": WHITE, "width": 0.72})
    if primary:
        txt = c.text if c.text is not None else DEFAULT_TEXT["rings"]
        if txt:
            lc = [WHITE if ln.strip() in ("&", "+", "and") else BLUE for ln in txt.split("\n")]
            els += text_free(c, txt, "kid", "crayon", BLUE, 0.072, 0.42, line_colors=lc,
                             bias=lambda x, y: 0.4 * abs(y - 0.72), extra={"width": 0.85})
    return els


def look_notes(c: Ctx, primary=True):
    S, rng = c.S, c.rng
    ax, ay = c.anchor if getattr(c, "anchor", None) else ((S[0] + S[2]) / 2, S[1])
    left = c.busy[:, : int(ax * c.lw)].mean() + c.subj[:, : int(ax * c.lw)].mean() if ax > 0.05 else 9
    right = c.busy[:, int(ax * c.lw):].mean() + c.subj[:, int(ax * c.lw):].mean() if ax < 0.95 else 9
    d = 1 if right <= left else -1
    els = []
    kinds = ["note", "notes2", "note", "note", "notes2", "note", "clef", "note", "notes2"]
    for i in range(9):
        s = i / 8
        x = ax + d * (0.03 + 0.2 * s) + 0.05 * math.sin(s * 2 * math.pi * 1.2 + 0.5)
        y = ay - 0.04 - 0.5 * s * (ay - 0.05) / max(ay, 0.3) * 1.6
        y = max(0.06, y)
        sz = rng.uniform(0.022, 0.032)
        b = [x - c.nx(sz), y - c.ny(sz), x + c.nx(sz), y + c.ny(sz)]
        if c.hits_face(b, 0.01) or not (0.02 < x < 0.98):
            continue
        els.append({"type": kinds[i], "at": [x, y], "size": sz, "brush": "marker", "color": WHITE,
                    "rot": rng.uniform(-18, 18), "glow": True, "width": 1.15})
        c.occupy(b)
    if primary:
        txt = c.text if c.text is not None else DEFAULT_TEXT["notes"]
        if txt:
            t_els = text_free(c, txt, "kid", "chalk", WHITE, 0.055, 0.62, region=(0, 0.72, 1, 1),
                              bias=lambda x, y: 0.5 * abs(x - 0.45), rot=-2)
            els += t_els
            if t_els:
                t = t_els[0]
                fk = t["font"]
                tw, th = dk.text_size(t["text"], fk, t["size"] * c.u)
                tx, ty = t["at"]
                for dx, dy in ((-0.5, 0.15), (0.5, -0.45), (0.38, 0.65)):
                    els.append({"type": "asterisk", "at": [tx + dx * tw / c.W + c.nx(0.02) * np.sign(dx),
                                                           ty + dy * th / c.H],
                                "size": 0.016, "brush": "crayon", "color": BLUE, "opts": {"arms": 4}})
    return els


def look_snowfall(c: Ctx, primary=True):
    rng = c.rng
    els = [{"type": "bokeh", "count": int(110 * (c.W * c.H) / (c.u * c.u)), "color": WHITE,
            "size": [0.003, 0.045], "avoid": c.faces}]
    if not primary:
        return els
    for _ in range(int(rng.integers(2, 4))):
        s = rng.uniform(0.045, 0.075)
        p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), w_subj=6, spread=2.5)
        if p:
            els.append({"type": "star6", "at": list(p), "size": s, "brush": "glow", "color": "#c8dcff",
                        "opacity": 0.8, "rot": rng.uniform(0, 30)})
    txt = c.text if c.text is not None else DEFAULT_TEXT["snowfall"]
    if txt:
        t = text_free(c, txt, "kid", "chalk", WHITE, 0.1 if dk.has_cjk(txt) and len(txt) <= 6 else 0.075, 0.4,
                      bias=lambda x, y: 0.3 * abs(y - 0.65))
        els += t
        if t:
            tw, th = dk.text_size(t[0]["text"], t[0]["font"], t[0]["size"] * c.u)
            tx, ty = t[0]["at"]
            els.append({"type": "snowflake", "at": [tx + tw / 2 / c.W + c.nx(0.04), ty - th * 0.2 / c.H],
                        "size": 0.035, "brush": "marker", "color": "#9fc2ff", "width": 0.9})
            els.append({"type": "ring", "at": [tx + tw / 2 / c.W + c.nx(0.085), ty + th * 0.3 / c.H],
                        "size": 0.008, "brush": "marker", "color": "#f3d34a"})
    return els


def look_confetti(c: Ctx, primary=True):
    rng = c.rng
    els = []
    if primary:
        txt = c.text if c.text is not None else DEFAULT_TEXT["confetti"]
        if txt:
            lc = [WHITE if ln.strip() in ("&", "+", "and") else "#73aeea" for ln in txt.split("\n")]
            els += text_free(c, txt, "kid", "crayon", "#73aeea", 0.08, 0.5, line_colors=lc,
                             bias=lambda x, y: 0.3 * abs(x - 0.5), extra={"width": 0.85})
    for i in range(10):
        s = rng.uniform(0.011, 0.017)
        p = c.find_spot(2 * c.nx(s) + 0.03, 2 * c.ny(s) + 0.03, w_subj=6.5, w_busy=0.4, spread=4)
        if p:
            els.append({"type": "dot", "at": list(p), "size": s, "brush": "airbrush", "color": PASTELS[i % 4]})
    for col in (GREEN, "#6aa8ee"):
        s = rng.uniform(0.035, 0.045)
        p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), w_subj=9.5, w_busy=0.5, spread=2.5)
        if p:
            els.append({"type": "snowflake", "at": list(p), "size": s, "brush": "crayon", "color": col})
    s = 0.026
    p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), w_subj=8.0, w_busy=0.5, bias=lambda x, y: 0.5 * y)
    if p:
        els.append({"type": "star", "at": list(p), "size": s, "brush": "airbrush", "color": "#f7ea7a",
                    "opts": {"filled": True}, "rot": rng.uniform(-20, 20)})
    return els


def look_poem(c: Ctx, primary=True):
    S, rng = c.S, c.rng
    sw, sh = S[2] - S[0], S[3] - S[1]
    els = []
    if primary:
        txt = c.text if c.text is not None else DEFAULT_TEXT["poem"]
        if txt:
            cxs = (S[0] + S[2]) / 2
            t = text_free(c, txt, "coming", "fluffy", PINK, 0.06, 0.4, region=(0, 0, 1, 0.75),
                          bias=lambda x, y: 0.6 * abs(x - cxs) + 0.2 * y, rot=0,
                          extra={"case": "kid", "width": 0.8})
            els += t
            if t:
                tw, th = dk.text_size(t[0]["text"], t[0]["font"], t[0]["size"] * c.u)
                tx, ty = t[0]["at"]
                hw, hh = tw / 2 / c.W, th / 2 / c.H
                spots = [(-1.25, -0.6, "asterisk"), (1.2, -0.85, "asterisk"), (-1.3, 0.1, "asterisk"),
                         (1.25, 0.05, "asterisk"), (-1.2, -0.95, "ring"), (-0.9, -0.25, "dot"),
                         (1.35, -0.45, "dot"), (0.0, 1.12, "ring"), (0.05, 1.3, "asterisk")]
                for dx, dy, typ in spots:
                    x, y = tx + dx * hw, ty + dy * hh
                    s = {"asterisk": 0.022, "ring": 0.007, "dot": 0.005}[typ]
                    if 0.02 < x < 0.98 and 0.02 < y < 0.98 and not c.hits_face(
                            [x - c.nx(s), y - c.ny(s), x + c.nx(s), y + c.ny(s)]):
                        els.append({"type": typ, "at": [x, y], "size": s, "brush": "fluffy", "color": PINK,
                                    "width": 0.9})
    # music staff singing out of the subject: try both sides of the head, keep the emptier one
    head = c.faces[0] if c.faces else [S[0] + 0.3 * sw, S[1], S[2] - 0.3 * sw, S[1] + 0.2 * sh]
    best = None
    for d in (1, -1):
        A = [head[2] + 0.01 if d > 0 else head[0] - 0.01, (head[1] + head[3]) / 2]
        B = [A[0] + d * 0.33, A[1] - 0.13]
        if not (0.03 < B[0] < 0.97 and 0.03 < B[1] < 0.97):
            B = [min(0.96, max(0.04, B[0])), max(0.05, B[1])]
        if abs(B[0] - A[0]) < 0.18:
            continue
        bx = [min(A[0], B[0]), min(A[1], B[1]) - 0.04, max(A[0], B[0]), max(A[1], B[1]) + 0.04]
        x0, x1 = int(bx[0] * c.lw), max(int(bx[0] * c.lw) + 1, int(bx[2] * c.lw))
        y0, y1 = int(max(0, bx[1]) * c.lh), max(int(max(0, bx[1]) * c.lh) + 1, int(bx[3] * c.lh))
        cost = (6 * c.occ[y0:y1, x0:x1].mean() + 30 * c.face[y0:y1, x0:x1].mean()
                + 0.5 * c.busy[y0:y1, x0:x1].mean())
        if best is None or cost < best[0]:
            best = (cost, A, B, d, bx)
    if best and best[0] < 1.5:
        _, A, B, d, bx = best
        els.append({"type": "staff", "from": A, "to": B, "bend": 0.12 * d, "spacing": 0.011, "color": WHITE,
                    "brush": "sketch", "width": 1.6, "text": "WINTER   SNOW", "font": "caps",
                    "notes": [{"type": "notes2", "t": 0.32, "color": GREEN},
                              {"type": "clef", "t": 0.58, "color": "#4a86e0"},
                              {"type": "note", "t": 0.86, "color": YELLOW, "lift": 2.6},
                              {"type": "asterisk", "t": 0.96, "color": PINK, "lift": 2.0}]})
        c.occupy(bx)
    for region in ((0, 0.62, 0.42, 1), (0.58, 0.62, 1, 1)):
        s = rng.uniform(0.1, 0.125)
        p = c.find_spot(2 * c.nx(s) * 0.9, 2 * c.ny(s), region=region, w_subj=8, margin=0.0,
                        bias=lambda x, y: 1.2 * (1 - y))
        if p:
            els.append({"type": "tree", "at": [p[0], p[1] + c.ny(s) * 0.15], "size": s, "brush": "crayon",
                        "color": "#4f86d8", "accent2": WHITE, "accent": YELLOW})
    return els


def look_starry(c: Ctx, primary=True):
    rng = c.rng
    els = []
    for _ in range(9):
        s = rng.uniform(0.018, 0.045)
        p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), region=(0, 0, 1, 0.75), w_subj=5, w_busy=0.3,
                        bias=lambda x, y: 0.4 * y, spread=3.5)
        if p:
            els.append({"type": "star", "at": list(p), "size": s, "brush": "glow", "color": "#fff0a0",
                        "opts": {"filled": True, "inner": 0.48}, "opacity": 0.9, "rot": rng.uniform(-25, 25)})
    if primary:
        txt = c.text if c.text is not None else DEFAULT_TEXT["starry"]
        parts = txt.split("|") if txt else []
        subs = c.subjects[:2] if c.subjects else [c.S]
        blocks = []
        if len(parts) == 1 and len(subs) == 1:
            # single subject: place delicate white script in the cleanest open space (never over bouquet/face)
            t = parts[0].strip("\n")
            fk = pick_font(t, "script")
            size, wn, hn = c.text_block(t, fk, 0.046, 0.36)
            p = c.find_spot(wn * 1.15, hn * 1.15, w_subj=8.0, w_busy=0.6, bias=lambda x, y: 0.25 * y)
            if p:
                tw, th = wn * c.W, hn * c.H
                blocks.append([t, fk, size * c.u, p[0], p[1], tw, th])
        if not blocks:
            for i, b in enumerate(subs):
                if not parts:
                    break
                t = parts[i % len(parts)].strip("\n")
                fk = pick_font(t, "script")
                bw = (b[2] - b[0])
                px = dk.fit_px(t, fk, max(bw * 0.95, c.nx(0.15)) * c.W, 0.3 * c.H, hi=0.045 * c.u)
                cx = (b[0] + b[2]) / 2
                top = max([f[3] for f in c.faces if b[0] < (f[0] + f[2]) / 2 < b[2]] + [b[1] + 0.25 * (b[3] - b[1])])
                tw, th = dk.text_size(t, fk, px)
                cy = min(0.95 - th / 2 / c.H, top + 0.04 + th / 2 / c.H)
                blocks.append([t, fk, px, cx, cy, tw, th])
        if len(blocks) == 2:  # keep two blocks from colliding
            blocks.sort(key=lambda q: q[3])
            L, R = blocks
            gap = (R[3] - R[5] / 2 / c.W) - (L[3] + L[5] / 2 / c.W) - 0.05
            if gap < 0:
                L[3] += gap / 2
                R[3] -= gap / 2
                R[4] += 0.06  # stagger vertically like the reference
        for t, fk, px, cx, cy, tw, th in blocks:
            els.append({"type": "text", "text": t, "at": [cx, cy], "size": px / c.u, "font": fk,
                        "brush": "sketch", "color": WHITE, "rot": rng.uniform(-4, 4), "width": 1.5,
                        "opacity": 0.92})
            hw, hh = tw / 2 / c.W, th / 2 / c.H
            for dx, dy in ((-1.05, -0.4), (-0.9, 0.55), (0.9, 0.8)):
                els.append({"type": "curl", "at": [cx + dx * hw, cy + dy * hh], "size": 0.035, "brush": "sketch",
                            "color": WHITE, "rot": rng.uniform(-30, 30), "width": 1.4, "opacity": 0.9})
            for _ in range(4):
                x, y = cx + rng.uniform(-1.3, 1.3) * hw, cy + rng.uniform(-1.1, 1.2) * hh
                els.append({"type": "star", "at": [x, y], "size": 0.007, "brush": "marker", "color": WHITE,
                            "opts": {"filled": True}})
    return els


def look_human_tree(c: Ctx, primary=True):
    """Human Christmas tree: fitted conical fluffy crayon rings wrapped snugly around the body
    silhouette (with 3D occlusion), a glowing yellow topper star above the head, and tiny ornaments."""
    S, rng = c.S, c.rng
    sw, sh = S[2] - S[0], S[3] - S[1]
    ya = (max(f[3] for f in c.faces) + 0.025) if c.faces else (S[1] + 0.22 * sh)
    yb = S[3] - 0.025
    if yb - ya < 0.14:
        ya, yb = S[1] + 0.25 * sh, S[3]
    n = 6 if (yb - ya) > 0.28 else 5
    tree_cols = ["#45bf55", "#e8679a", "#f3df55", "#45bf55", "#5b9be6", "#ffffff"]
    ys = np.linspace(ya, yb, n)
    slices = [_mask_band(c, float(y)) for y in ys]
    valid_hws = [sl[1] for sl in slices if sl is not None]
    torso_hw = float(np.percentile(valid_hws, 72)) if valid_hws else (sw / 2.0 * 0.85)
    rings = []
    cx = (S[0] + S[2]) / 2
    for i, (y, sl) in enumerate(zip(ys, slices)):
        t_pos = i / max(1, n - 1)
        # subtle sculpted cone: snug at shoulders, gracefully wider at feet without oversized detached hoops
        cone_mult = 0.90 + 0.38 * t_pos
        if sl is not None:
            m_cx, m_hw = sl
            rcx = float(0.70 * m_cx + 0.30 * cx + rng.normal(0, 0.012) * sw)
            target_rx = max(m_hw * (1.10 + 0.10 * t_pos) + 0.012, torso_hw * cone_mult * rng.uniform(0.95, 1.05))
            # never stick out too far past the actual silhouette at this height
            rx = min(target_rx, m_hw + 0.055 + 0.032 * t_pos)
        else:
            rcx = float(cx + rng.normal(0, 0.02) * sw)
            rx = sw / 2 * (0.86 + 0.36 * t_pos) * rng.uniform(0.95, 1.05)
        rx = min(rx, rcx - 0.03, 0.97 - rcx)
        rings.append({"y": float(y + rng.normal(0, 0.007)), "cx": rcx,
                      "rx": float(rx), "ry": float(rx * c.W / c.H * rng.uniform(0.095, 0.13)),
                      "a0": float(-math.pi / 2 + rng.uniform(-0.45, 0.45)),
                      "sweep": float(rng.uniform(1.88, 2.08) * math.pi),
                      "tilt": float(rng.uniform(-0.07, 0.02)),
                      "grow": float(rng.uniform(-0.03, 0.06)),
                      "egg": float(rng.uniform(0.03, 0.08)), "egg_phase": float(rng.uniform(0, 6.28)),
                      "drift": float(rng.uniform(-0.15, 0.2)), "color": tree_cols[i % len(tree_cols)]})
    els = [{"type": "rings", "rings": rings, "brush": "fluffy", "width": 0.95, "opacity": 0.92,
            "wobble": 0.45, "wrap": True, "subject_box": S}]
    for r in rings:
        c.occupy([r["cx"] - r["rx"], r["y"] - r["ry"], r["cx"] + r["rx"], r["y"] + r["ry"]], grow=0)
    # glowing yellow topper star floating right above the subject's head
    head_cx = ((c.faces[0][0] + c.faces[0][2]) / 2) if c.faces else cx
    top_y = max(0.055, S[1] - c.ny(0.052))
    star_s = rng.uniform(0.04, 0.05)
    els.append({"type": "star", "at": [head_cx, top_y], "size": star_s, "brush": "glow", "color": "#fff08a",
                "opts": {"filled": True, "inner": 0.45}, "rot": float(rng.uniform(-12, 12))})
    c.occupy([head_cx - c.nx(star_s), top_y - c.ny(star_s), head_cx + c.nx(star_s), top_y + c.ny(star_s)], grow=0.01)
    # 3 crisp white snowflakes + 4 tiny festive dots perched along the spiral rings
    for k, i in enumerate(sorted(rng.choice(n, size=min(3, n), replace=False))):
        r = rings[i]
        side = -1 if k % 2 == 0 else 1
        els.append({"type": "snowflake", "at": [r["cx"] + side * r["rx"] * rng.uniform(0.62, 0.90),
                                                r["y"] - r["ry"] * 0.2],
                    "size": rng.uniform(0.034, 0.044), "brush": "fluffy", "color": WHITE, "width": 0.72})
    dot_cols = [RED, YELLOW, PINK, BLUE]
    for k in range(min(4, n)):
        r = rings[(k + 1) % n]
        side = 1 if k % 2 == 0 else -1
        els.append({"type": "dot", "at": [r["cx"] + side * r["rx"] * rng.uniform(0.32, 0.80),
                                          r["y"] + r["ry"] * 0.35],
                    "size": rng.uniform(0.010, 0.014), "brush": "airbrush", "color": dot_cols[k % 4]})
    if primary:
        txt = c.text if c.text is not None else DEFAULT_TEXT["human_tree"]
        if txt:
            els += text_free(c, txt, "tall", "crayon", BLUE, 0.080, 0.42,
                             bias=lambda x, y: 0.35 * abs(y - 0.25), extra={"width": 0.85})
    return els


def look_santa_cozy(c: Ctx, primary=True):
    """Cozy reference-style portrait look: soft hand-colored coral-red crayon Santa hat tilted on
    the head, ref_5-style micro-title cluster (text + adjacent snowflake + tiny yellow ring), and
    airy pastel airbrush snow dots."""
    S, rng = c.S, c.rng
    els = []
    heads = list(c.faces) if c.faces else [[S[0] + 0.22 * (S[2] - S[0]), S[1] + 0.02 * (S[3] - S[1]),
                                            S[2] - 0.22 * (S[2] - S[0]), S[1] + 0.35 * (S[3] - S[1])]]
    for x0, y0, x1, y1 in heads[:2]:
        hw, hh = (x1 - x0) * c.W, (y1 - y0) * c.H
        size_px = hw * 0.62
        cx_h = (x0 + x1) / 2 * c.W + 0.02 * hw
        cy_h = max(size_px * 0.62, y0 * c.H + 0.12 * hh - 0.52 * size_px)
        s_n = size_px / c.u
        els.append({"type": "santa_hat", "at": [cx_h / c.W, cy_h / c.H], "size": s_n, "brush": "crayon",
                    "color": "#e8636f", "accent": WHITE, "rot": float(rng.uniform(-9, 9)),
                    "opacity": 0.92, "opts": {"filled": True}})
        c.occupy([cx_h / c.W - c.nx(s_n), cy_h / c.H - c.ny(s_n), cx_h / c.W + c.nx(s_n), cy_h / c.H + c.ny(s_n)],
                 grow=0.02)
    # Place hero text cluster FIRST in the cleanest open space (ref_5 micro-cluster: title + snowflake + yellow ring)
    if primary:
        txt = c.text if c.text is not None else DEFAULT_TEXT["santa_cozy"]
        if txt:
            lc = ["#ee6f7c" if i % 2 == 0 else "#6aa8ee" for i in range(len(txt.split("\n")))]
            t_els = text_free(c, txt, "school", "crayon", "#ee6f7c", 0.068, 0.38, line_colors=lc,
                              bias=lambda x, y: 0.30 * y, extra={"width": 0.85, "halo": True},
                              cn_style="cn_round")
            els += t_els
            if t_els:
                t0 = t_els[0]
                tw, th = dk.text_size(t0["text"], t0["font"], t0["size"] * c.u)
                tx, ty = t0["at"]
                right_x = tx + tw / 2 / c.W + c.nx(0.055)
                if right_x <= 0.94:
                    sx_p, rx_p = right_x, min(0.97, right_x + c.nx(0.032))
                else:
                    sx_p = max(0.05, tx - tw / 2 / c.W - c.nx(0.055))
                    rx_p = max(0.03, sx_p - c.nx(0.032))
                els.append({"type": "snowflake", "at": [sx_p, ty - th * 0.22 / c.H],
                            "size": 0.028, "brush": "fluffy", "color": WHITE, "width": 0.72})
                els.append({"type": "ring", "at": [rx_p, ty + th * 0.24 / c.H],
                            "size": 0.008, "brush": "marker", "color": "#f6e06b"})
    for _ in range(2):
        s = rng.uniform(0.028, 0.038)
        p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), w_subj=10.0, w_busy=0.6, spread=3.2)
        if p:
            els.append({"type": "snowflake", "at": list(p), "size": s, "brush": "fluffy", "color": WHITE, "width": 0.72})
    for col in ("#f6e37a", "#f49bb4", "#7fb6f0", WHITE):
        s = rng.uniform(0.010, 0.015)
        p = c.find_spot(2 * c.nx(s) + 0.02, 2 * c.ny(s) + 0.02, w_subj=8.0, w_busy=0.5, spread=3.8)
        if p:
            els.append({"type": "dot", "at": list(p), "size": s, "brush": "airbrush", "color": col})
    return els


def look_garland(c: Ctx, primary=True):
    """Draped sketchy winter fairy-light string across the top margin with soft pastel glowing bulbs,
    balanced by a ref_4-style delicate poetic subtitle bookended by tiny sky-blue asterisks."""
    rng = c.rng
    face_top = min((f[1] for f in c.faces), default=0.30)
    y_edge = float(np.clip(min(0.045, face_top * 0.28), 0.025, 0.055))
    y_sag = float(np.clip(min(0.115, face_top * 0.62), y_edge + 0.035, 0.135))
    bulbs = ["#f6e37a", "#f49bb4", "#7fb6f0", "#69d67c", "#f6e37a", "#f49bb4", "#7fb6f0"]
    els = [{"type": "garland", "y0": y_edge, "sag": y_sag - y_edge, "colors": bulbs,
            "brush": "sketch", "color": WHITE, "width": 1.35, "opacity": 0.90}]
    c.occupy([0.0, 0.0, 1.0, y_sag + 0.045], grow=0.0)
    # Place ref_4-style bottom subtitle bookended by tiny sky-blue asterisks FIRST
    if primary:
        txt = c.text if c.text is not None else DEFAULT_TEXT["garland"]
        if txt:
            t_els = text_free(c, txt, "indie", "chalk", WHITE, 0.058, 0.56,
                              region=(0.0, max(0.62, y_sag + 0.08), 1.0, 1.0),
                              bias=lambda x, y: 0.4 * abs(x - 0.5) + 0.25 * (1 - y), rot=-1.5,
                              extra={"halo": True}, cn_style="cn_round")
            els += t_els
            if t_els:
                t0 = t_els[0]
                tw, th = dk.text_size(t0["text"], t0["font"], t0["size"] * c.u)
                tx, ty = t0["at"]
                for dx, dy in ((-0.52, 0.05), (0.52, -0.35), (0.42, 0.55)):
                    ax_p = float(np.clip(tx + dx * tw / c.W + c.nx(0.02) * np.sign(dx), 0.04, 0.96))
                    ay_p = float(np.clip(ty + dy * th / c.H, 0.04, 0.96))
                    els.append({"type": "asterisk", "at": [ax_p, ay_p], "size": 0.015,
                                "brush": "crayon", "color": "#6aa8ee", "opts": {"arms": 4}})
    for _ in range(2):
        s = rng.uniform(0.028, 0.038)
        p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), w_subj=10.0, w_busy=0.6, spread=3.2)
        if p:
            els.append({"type": "snowflake", "at": list(p), "size": s, "brush": "fluffy", "color": WHITE, "width": 0.72})
    for _ in range(3):
        s = rng.uniform(0.013, 0.020)
        p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), w_subj=9.0, w_busy=0.5, spread=3.6)
        if p:
            els.append({"type": "sparkle", "at": list(p), "size": s, "brush": "glow", "color": "#fff2a8",
                        "opacity": 0.85, "rot": float(rng.uniform(-15, 15))})
    return els


def look_polaroid_doodle(c: Ctx, primary=True):
    """Loose hand-drawn white sketchy diary border hugging outer edges (85% center clean), paired
    with ref_7's iconic airy blue scribble-crayon Christmas tree in a clean corner & editorial caps."""
    rng = c.rng
    els = [{"type": "frame", "box": [0.032, 0.032, 0.968, 0.968], "brush": "fluffy", "color": WHITE,
            "width": 1.1, "wobble": 0.55, "opacity": 0.90}]
    for cx_p, cy_p in ((0.065, 0.065), (0.935, 0.065)):
        if not c.hits_face([cx_p - 0.04, cy_p - 0.04, cx_p + 0.04, cy_p + 0.04]):
            els.append({"type": "star", "at": [cx_p, cy_p], "size": 0.022, "brush": "glow", "color": "#fff099",
                        "opts": {"filled": True}, "rot": float(rng.uniform(-20, 20))})
            c.occupy([cx_p - 0.04, cy_p - 0.04, cx_p + 0.04, cy_p + 0.04])
    # Place editorial diary caption FIRST in the cleanest upper/lower space inside the frame
    if primary:
        txt = c.text if c.text is not None else DEFAULT_TEXT["polaroid_doodle"]
        if txt:
            t_els = text_free(c, txt, "caps", "marker", WHITE, 0.056, 0.44, region=(0.07, 0.07, 0.93, 0.93),
                              bias=lambda x, y: 0.35 * y, rot=0.0, extra={"width": 1.0, "halo": True},
                              cn_style="cn_round")
            els += t_els
    # 1 iconic ref_7-style airy scribble-crayon sky-blue Christmas tree tucked in the emptiest lower corner
    s_tree = 0.092
    p_tree = c.find_spot(2 * c.nx(s_tree), 2 * c.ny(s_tree), region=(0.06, 0.64, 0.94, 0.94),
                         w_subj=9.0, w_busy=0.6, bias=lambda x, y: -0.6 * abs(x - 0.5) + 0.3 * (1 - y))
    if p_tree:
        els.append({"type": "tree", "at": list(p_tree), "size": s_tree, "brush": "crayon",
                    "color": "#5b8fd9", "accent": "#f6e37a", "accent2": WHITE,
                    "opacity": 0.92, "opts": {"star": True, "filled": False}})
    for _ in range(3):
        s = rng.uniform(0.012, 0.018)
        p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), region=(0.07, 0.07, 0.93, 0.93),
                        w_subj=8.5, w_busy=0.5, spread=3.5)
        if p:
            els.append({"type": "sparkle", "at": list(p), "size": s, "brush": "marker", "color": WHITE,
                        "glow": True, "opacity": 0.88})
    return els


def look_ribbon_bow(c: Ctx, primary=True):
    """Reference-aligned soft macaron ribbon bows (dusty pink + misty white) placed strictly in open
    margins, with typography-first cute rounded-pen cluster flanked by tiny sketchy hearts & sparkles."""
    rng = c.rng
    els = []
    # Place hero text FIRST so it always claims the single cleanest open space (never on clothes!)
    if primary:
        txt = c.text if c.text is not None else DEFAULT_TEXT["ribbon_bow"]
        if txt:
            t_els = text_free(c, txt, "round", "crayon", WHITE, 0.068, 0.38,
                              bias=lambda x, y: 0.35 * y, extra={"width": 0.85, "halo": True},
                              cn_style="cn_round")
            els += t_els
            if t_els:
                t0 = t_els[0]
                tw, th = dk.text_size(t0["text"], t0["font"], t0["size"] * c.u)
                tx, ty = t0["at"]
                hw, hh = tw / 2 / c.W, th / 2 / c.H
                # tiny ref_7-style micro-accents framing the text cleanly
                for dx, dy, typ in ((-1.15, -0.45, "asterisk"), (1.15, 0.35, "ring"), (1.05, -0.55, "dot")):
                    ax_p, ay_p = tx + dx * hw, ty + dy * hh
                    if 0.03 < ax_p < 0.97 and 0.03 < ay_p < 0.97 and not c.hits_face([ax_p - 0.02, ay_p - 0.02, ax_p + 0.02, ay_p + 0.02]):
                        sz_m = {"asterisk": 0.016, "ring": 0.008, "dot": 0.006}[typ]
                        els.append({"type": typ, "at": [ax_p, ay_p], "size": sz_m, "brush": "fluffy",
                                    "color": "#f49bb4", "width": 0.85})
    bow_specs = [("#f085a2", 0.054), (WHITE, 0.046)]
    for col, sz in bow_specs:
        p, cost = c.find_spot(2.2 * c.nx(sz), 2.2 * c.ny(sz), region=(0.04, 0.04, 0.96, 0.58),
                              w_subj=16.0, w_busy=0.6, spread=3.2, return_cost=True)
        if p and cost < 3.5:
            els.append({"type": "bow", "at": list(p), "size": sz, "brush": "fluffy", "color": col,
                        "width": 0.78, "opacity": 0.92, "rot": float(rng.uniform(-16, 16))})
    for _ in range(2):
        s = rng.uniform(0.017, 0.023)
        p, cost = c.find_spot(2 * c.nx(s), 2 * c.ny(s), w_subj=14.0, w_busy=0.5, spread=3.5, return_cost=True)
        if p and cost < 3.5:
            els.append({"type": "heart", "at": list(p), "size": s, "brush": "sketch", "color": WHITE,
                        "width": 1.45, "rot": float(rng.uniform(-18, 18))})
    for _ in range(3):
        s = rng.uniform(0.013, 0.020)
        p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), w_subj=10.0, w_busy=0.5, spread=3.5)
        if p:
            els.append({"type": "sparkle", "at": list(p), "size": s, "brush": "glow", "color": "#fff2b2",
                        "opacity": 0.88})
    return els


def look_ornament_drop(c: Ctx, primary=True):
    """Soft pastel macaron Christmas baubles hanging at staggered heights from the top edge on thin
    sketchy white strings (face-safe), paired with ref_8-style flowing cursive & delicate pen curls."""
    rng = c.rng
    els = []
    candidates = [0.13, 0.25, 0.77, 0.88, 0.36, 0.65]
    chosen = []
    for cx_b in candidates:
        if len(chosen) >= 3:
            break
        near_high_face = any(f[1] < 0.28 and (f[0] - 0.08 < cx_b < f[2] + 0.08) for f in c.faces)
        if near_high_face or any(abs(cx_b - old) < 0.11 for old in chosen):
            continue
        chosen.append(cx_b)
    if not chosen:
        chosen = [0.12, 0.88]
    # Soft macaron winter palette matching assets/style-refs/
    bauble_cols = ["#ee7482", "#f6e078", "#74b0f0"]
    drops = [0.14, 0.22, 0.16]
    for i, cx_b in enumerate(chosen):
        cy_b = float(drops[i % len(drops)] + rng.uniform(-0.02, 0.02))
        s_b = float(rng.uniform(0.042, 0.052))
        box_b = [cx_b - c.nx(s_b), cy_b - c.ny(s_b), cx_b + c.nx(s_b), cy_b + c.ny(s_b)]
        if c.hits_face(box_b, 0.03):
            cy_b = max(0.08, min((f[1] for f in c.faces), default=0.20) - c.ny(s_b) * 1.4)
        els.append({"type": "ornament_drop", "at": [cx_b, cy_b], "size": s_b, "brush": "crayon",
                    "color": bauble_cols[i % len(bauble_cols)], "accent": "#f6e37a", "accent2": WHITE,
                    "opacity": 0.90, "rot": float(rng.uniform(-7, 7))})
        c.occupy([cx_b - c.nx(s_b) * 1.2, 0.0, cx_b + c.nx(s_b) * 1.2, cy_b + c.ny(s_b) * 1.3], grow=0.01)
    # Place hero cursive text FIRST in cleanest open margin with ref_8-style pen curls
    if primary:
        txt = c.text if c.text is not None else DEFAULT_TEXT["ornament_drop"]
        if txt:
            t_els = text_free(c, txt, "script", "crayon", WHITE, 0.068, 0.40,
                              bias=lambda x, y: 0.30 * y, extra={"width": 0.90, "halo": True},
                              cn_style="cn_round")
            els += t_els
            if t_els:
                t0 = t_els[0]
                tw, th = dk.text_size(t0["text"], t0["font"], t0["size"] * c.u)
                tx, ty = t0["at"]
                hw, hh = tw / 2 / c.W, th / 2 / c.H
                for dx, dy in ((-1.05, -0.25), (1.02, 0.45)):
                    cx_c, cy_c = tx + dx * hw, ty + dy * hh
                    if 0.04 < cx_c < 0.96 and 0.04 < cy_c < 0.96 and not c.hits_face([cx_c - 0.03, cy_c - 0.03, cx_c + 0.03, cy_c + 0.03]):
                        els.append({"type": "curl", "at": [cx_c, cy_c], "size": 0.028, "brush": "sketch",
                                    "color": WHITE, "rot": float(rng.uniform(-25, 25)), "width": 1.35, "opacity": 0.88})
    for _ in range(2):
        s = rng.uniform(0.026, 0.036)
        p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), w_subj=11.0, w_busy=0.6, spread=3.2)
        if p:
            els.append({"type": "snowflake", "at": list(p), "size": s, "brush": "fluffy", "color": WHITE, "width": 0.72})
    for _ in range(3):
        s = rng.uniform(0.013, 0.020)
        p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), w_subj=9.5, w_busy=0.5, spread=3.5)
        if p:
            els.append({"type": "sparkle", "at": list(p), "size": s, "brush": "glow", "color": "#fff2a8", "opacity": 0.88})
    return els


def look_candy_frame(c: Ctx, primary=True):
    """Soft macaron hand-drawn Christmas stickers in two opposite clean corners (candy cane + cozy
    cotton snowman / pastel gift / stocking) paired with ref_3/ref_6-style 3-line balanced lettering."""
    rng = c.rng
    els = []
    # Place ref_3/ref_6-style balanced multi-line typography FIRST in the cleanest open space
    if primary:
        txt = c.text if c.text is not None else DEFAULT_TEXT["candy_frame"]
        if txt:
            lc = [WHITE if ln.strip() in ("&", "+", "and") else ("#ee7482" if i % 2 == 0 else "#6aa8ee")
                  for i, ln in enumerate(txt.split("\n"))]
            els += text_free(c, txt, "coming", "crayon", "#ee7482", 0.066, 0.40, line_colors=lc,
                             bias=lambda x, y: 0.30 * y, extra={"width": 0.85, "halo": True},
                             cn_style="cn_round")
    # Cleanest upper corner: soft hand-colored striped candy cane
    s_cane = 0.064
    p_cane = c.find_spot(2.2 * c.nx(s_cane), 2.2 * c.ny(s_cane), region=(0.04, 0.04, 0.96, 0.45),
                         w_subj=13.0, w_busy=0.6, bias=lambda x, y: -0.5 * abs(x - 0.5) + 0.4 * y)
    if p_cane:
        els.append({"type": "candy_cane", "at": list(p_cane), "size": s_cane, "brush": "cotton",
                    "color": WHITE, "accent": "#ee6b78", "opacity": 0.90,
                    "rot": float(rng.uniform(-20, 20)), "opts": {"filled": True}})
    # Opposite lower corner: soft pastel snowman, gift box, or stocking
    opp_reg = (0.50, 0.55, 0.96, 0.95) if (p_cane and p_cane[0] < 0.5) else (0.04, 0.55, 0.50, 0.95)
    s_bot = 0.068
    p_bot = c.find_spot(2.2 * c.nx(s_bot), 2.2 * c.ny(s_bot), region=opp_reg,
                        w_subj=13.0, w_busy=0.6, bias=lambda x, y: 0.4 * (1 - y))
    if p_bot:
        pick = int(rng.integers(0, 3))
        if pick == 0:
            els.append({"type": "snowman", "at": list(p_bot), "size": s_bot, "brush": "cotton",
                        "color": WHITE, "accent": "#f29b4b", "accent2": "#ee6b78", "opacity": 0.92,
                        "rot": float(rng.uniform(-8, 8)), "opts": {"filled": True}})
        elif pick == 1:
            els.append({"type": "gift", "at": list(p_bot), "size": s_bot, "brush": "crayon",
                        "color": "#ee7482", "accent": "#f6e37a", "opacity": 0.90,
                        "rot": float(rng.uniform(-10, 10)), "opts": {"filled": True}})
        else:
            els.append({"type": "stocking", "at": list(p_bot), "size": s_bot, "brush": "crayon",
                        "color": "#ee6b78", "accent": WHITE, "opacity": 0.90,
                        "rot": float(rng.uniform(-12, 12)), "opts": {"filled": True}})
    for col in ("#6aa8ee", "#5ccf6a"):
        s = rng.uniform(0.026, 0.036)
        p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), w_subj=11.0, w_busy=0.5, spread=3.2)
        if p:
            els.append({"type": "snowflake", "at": list(p), "size": s, "brush": "crayon", "color": col, "width": 0.82})
    for col in ("#f6e37a", "#f49bb4", "#69d67c", "#7fb6f0"):
        s = rng.uniform(0.010, 0.014)
        p = c.find_spot(2 * c.nx(s), 2 * c.ny(s), w_subj=10.0, w_busy=0.4, spread=4.0)
        if p:
            els.append({"type": "dot", "at": list(p), "size": s, "brush": "airbrush", "color": col})
    return els


def look_heart_badge(c: Ctx, primary=True):
    """Directly inspired by ref_2_mitten's iconic corner sketchy heart badge: a gently tilted sketchy
    white heart framing stacked handwritten lines in the cleanest corner, paired with soft airbrushed
    sky-blue & white snow puffs and 1 dendritic blue snowflake (works on ANY portrait/bouquet/pet!)."""
    rng = c.rng
    els = []
    r = 0.145
    p_h = c.find_spot(2 * c.nx(r), 2 * c.ny(r) * 1.08, w_subj=14.0, w_busy=0.8,
                      bias=lambda x, y: 0.35 * y - 0.15 * abs(x - 0.5))
    if p_h:
        rot_h = float(-11.0 if p_h[0] < 0.5 else 10.0)
        els.append({"type": "heart", "at": list(p_h), "size": r, "brush": "sketch", "color": WHITE,
                    "width": 1.85, "rot": rot_h, "halo": True})
        if primary:
            txt = c.text if c.text is not None else DEFAULT_TEXT["heart_badge"]
            if txt:
                fk = pick_font(txt, "caps", cn_style="cn_round", override=getattr(c, "font_override", None))
                px = dk.fit_px(txt, fk, 1.18 * r * c.u, 1.02 * r * c.u, hi=0.085 * c.u)
                els.append({"type": "text", "text": txt, "at": [p_h[0] + c.nx(0.006), p_h[1]],
                            "size": px / c.u, "font": fk, "brush": "marker", "color": WHITE,
                            "rot": rot_h * 1.05, "line_gap": 1.12, "width": 1.25, "halo": True})
    # 1 ref_2-style dendritic sky-blue snowflake in another open margin
    s_sf = 0.052
    p_sf = c.find_spot(2 * c.nx(s_sf), 2 * c.ny(s_sf), w_subj=11.0, w_busy=0.6, spread=3.0)
    if p_sf:
        els.append({"type": "snowflake", "at": list(p_sf), "size": s_sf, "brush": "cotton",
                    "color": "#6aa8ee", "opts": {"branches": 3}, "width": 0.9})
    # soft airbrushed sky-blue & white cotton snow puffs (off clothes/faces)
    for col, sz_rng, cnt in (("#6aa8ee", (0.018, 0.028), 3), (WHITE, (0.009, 0.014), 5)):
        for _ in range(cnt):
            s = rng.uniform(*sz_rng)
            p = c.find_spot(2 * c.nx(s) + 0.02, 2 * c.ny(s) + 0.02, w_subj=10.0, w_busy=0.5, spread=3.8)
            if p:
                els.append({"type": "dot", "at": list(p), "size": s,
                            "brush": "airbrush" if col != WHITE else "cotton", "color": col})
    return els


LOOKS = {"rings": look_rings, "human_tree": look_human_tree, "mitten": look_mitten, "notes": look_notes,
         "snowfall": look_snowfall, "confetti": look_confetti, "poem": look_poem, "starry": look_starry,
         "santa_cozy": look_santa_cozy, "garland": look_garland,
         "polaroid_doodle": look_polaroid_doodle, "ribbon_bow": look_ribbon_bow,
         "ornament_drop": look_ornament_drop, "candy_frame": look_candy_frame,
         "heart_badge": look_heart_badge}

# Visual families: hard anti-monotony grouping so multi-photo batches NEVER repeat similar looks
# (in particular, human_tree and rings are EACH capped at <= 1 per batch of <= 7 photos!)
LOOK_FAMILY = {
    "human_tree": "human_tree",
    "rings": "rings",
    "santa_cozy": "hat_warm",
    "garland": "top_arch",
    "ornament_drop": "top_arch",
    "candy_frame": "border_frame",
    "polaroid_doodle": "border_frame",
    "ribbon_bow": "ribbon_badge",
    "heart_badge": "ribbon_badge",
    "mitten": "mitten_story",
    "notes": "music_trail",
    "snowfall": "snow_air",
    "confetti": "party_confetti",
    "poem": "minimal_type",
    "starry": "night_glow",
}

BATCH_PHRASES = [
    "Merry\nChristmas",
    "warm winter nights",
    "cozy\ndecember",
    "Have fun, be silly\n&\nkeep warm",
    "first snow",
    "sweet\ndecember",
    "WINTER DIARY",
    "Ho Ho Ho",
    "Winter\njust is\nromantic",
    "stay warm\n&\nsparkle",
    "hello\nwinter",
    "snowy\ndays",
    "magic\nof winter",
    "Merry\n&\nBright",
    "december\nmemories",
    "silent\nnight",
    "hot cocoa\nweather",
    "jingle\nall the way",
]


def _photo_hash(rgb: np.ndarray, key: str = "") -> int:
    small = cv2.resize(rgb, (16, 16), interpolation=cv2.INTER_AREA)
    h = hashlib.blake2b(small.tobytes() + key.encode("utf-8", "ignore"), digest_size=8).digest()
    return int.from_bytes(h, "little")


def score_look(c: Ctx, rgb: np.ndarray, lk: str, jitter: float = 0.0) -> float:
    """Score how naturally a look fits this photo's framing/lighting (balanced so no single look dominates)."""
    S = c.S
    sw, sh = S[2] - S[0], S[3] - S[1]
    area = sw * sh
    sky = float(1.0 - c.busy[: max(1, c.lh // 2)].mean())
    n = len(c.subjects)
    has_face = len(c.faces) > 0
    face_area = max(((f[2] - f[0]) * (f[3] - f[1]) for f in c.faces), default=0.0)
    mean_lum = float(rgb.mean() / 255.0) if rgb is not None else 0.5
    is_solo_upright = (n == 1 and sh >= 0.48 and sw <= 0.60 and S[0] >= 0.06 and S[2] <= 0.94 and face_area <= 0.045)
    is_closeup = face_area > 0.035 or sw > 0.55 or S[1] < 0.24 or area > 0.38
    is_wide = area < 0.28 and S[1] > 0.26

    score = 5.0
    if lk == "human_tree":
        score = (6.3 if (has_face and is_solo_upright and S[1] >= 0.16) else 1.2)
    elif lk == "rings":
        score = (6.3 if (has_face and (is_solo_upright or (S[3] > 0.78 and sw < 0.58 and S[1] > 0.18))) else 1.2)
    elif lk == "santa_cozy":
        score = 6.2 if has_face else 1.0
        if has_face and is_closeup:
            score += 0.4
    elif lk == "garland":
        score = 6.2 if (S[1] >= 0.14 or not has_face) else 4.8
        if sky > 0.45:
            score += 0.3
    elif lk == "ornament_drop":
        score = 6.1 if (S[1] >= 0.15 or not has_face) else 4.6
        if mean_lum < 0.55:
            score += 0.3
    elif lk == "ribbon_bow":
        score = 6.2 if (is_closeup or not is_wide or not has_face) else 5.5
    elif lk == "candy_frame":
        score = 6.1 if (not has_face or (sw < 0.72 and sh < 0.88)) else 5.4
    elif lk == "polaroid_doodle":
        score = 6.3 if not has_face else (6.0 if (is_solo_upright or is_wide) else 5.5)
    elif lk == "confetti":
        score = 6.2 if mean_lum >= 0.44 else 5.2
    elif lk == "snowfall":
        score = 6.4 if mean_lum < 0.50 else 5.3
    elif lk == "starry":
        score = 6.4 if (mean_lum < 0.48 or n >= 2) else 5.1
    elif lk == "notes":
        score = 6.0 if (has_face and S[1] > 0.22 and not is_closeup) else 2.2
    elif lk == "mitten":
        score = 6.2 if (is_wide and sky > 0.50 and area < 0.26) else 1.8
    elif lk == "poem":
        score = 6.2 if (S[1] > 0.36 and sky > 0.55 and area < 0.28) else 1.8
    elif lk == "heart_badge":
        score = 6.2 if (n >= 2 or is_closeup or not has_face) else 5.4
    return score + jitter


def auto_look(c: Ctx, rgb: np.ndarray | None = None, exclude=None, photo_key: str = ""):
    """Pick ONE single look matching the framing without collapsing every upright shot into human_tree."""
    excl = set(exclude or ())
    cands = [lk for lk in LOOKS if lk not in excl] or list(LOOKS.keys())
    h = _photo_hash(rgb, photo_key) if rgb is not None else 7
    scored = []
    for idx, lk in enumerate(cands):
        # deterministic per-photo tie-break across equally suitable looks
        jt = (((h >> ((idx * 5) % 48)) & 0xFF) / 255.0) * 0.95
        scored.append((score_look(c, rgb, lk, jt), lk))
    scored.sort(key=lambda x: -x[0])
    return [scored[0][1]]


def plan_batch_looks(contexts_and_rgbs: list, photo_keys: list[str] | None = None, exclude=None) -> list[str]:
    """Globally assign 1 look per photo across a batch with HARD diversity guarantees:
    - Zero repeated looks up to 15 photos.
    - Hard visual-family caps: human_tree <= 1 (<=2 only if N>=8), rings <= 1 (<=2 only if N>=8).
    - Strongly penalizes repeating ANY visual family until all 12 families have been used."""
    n = len(contexts_and_rgbs)
    excl = set(exclude or ())
    pool = [lk for lk in LOOKS if lk not in excl] or list(LOOKS.keys())
    human_tree_cap = 1 if n <= 7 else 2
    rings_cap = 1 if n <= 7 else 2
    family_counts: dict[str, int] = {}
    used_looks: dict[str, int] = {}
    chosen: list[str] = [""] * n

    # Assign most framing-constrained photos first (e.g. dark/wide/solo upright), spreading diversity fairly
    order = list(range(n))
    for i in order:
        c, rgb = contexts_and_rgbs[i]
        pk = photo_keys[i] if photo_keys else str(i)
        h = _photo_hash(rgb, pk)
        best_lk, best_sc = None, -1e9
        for idx, lk in enumerate(pool):
            fam = LOOK_FAMILY.get(lk, lk)
            if fam == "human_tree" and family_counts.get("human_tree", 0) >= human_tree_cap:
                continue
            if fam == "rings" and family_counts.get("rings", 0) >= rings_cap:
                continue
            jt = (((h >> ((idx * 5) % 48)) & 0xFF) / 255.0) * 0.65
            sc = score_look(c, rgb, lk, jt)
            sc -= used_looks.get(lk, 0) * 12.0
            sc -= family_counts.get(fam, 0) * 5.0
            if sc > best_sc:
                best_sc, best_lk = sc, lk
        if best_lk is None:
            best_lk = pool[i % len(pool)]
        chosen[i] = best_lk
        used_looks[best_lk] = used_looks.get(best_lk, 0) + 1
        fam = LOOK_FAMILY.get(best_lk, best_lk)
        family_counts[fam] = family_counts.get(fam, 0) + 1
    return chosen


def add_xmas(c: Ctx, items, look):
    brush, mono = LOOK_XMAS.get(look, ("crayon", False))
    els = []
    for it in items:
        it = XMAS_ALIASES.get(it, it)
        if it not in XMAS_COLORS:
            print(f"unknown extra '{it}' (choose from {', '.join(XMAS_COLORS)})", file=sys.stderr)
            continue
        main, acc, acc2 = XMAS_COLORS[it]
        s = c.rng.uniform(0.06, 0.08) if it not in ("star", "snowflake") else c.rng.uniform(0.03, 0.045)
        p = c.find_spot(2.2 * c.nx(s), 2.2 * c.ny(s), w_subj=8, bias=lambda x, y: 0.25 * (1 - y), spread=1.6,
                        mark=False)
        if not p:
            continue
        hb = [p[0] - c.nx(s), p[1] - c.ny(s), p[0] + c.nx(s), p[1] + c.ny(s)]
        x0, y0 = int(max(0, hb[0]) * c.lw), int(max(0, hb[1]) * c.lh)
        x1, y1 = max(x0 + 1, int(hb[2] * c.lw)), max(y0 + 1, int(hb[3] * c.lh))
        if c.subj[y0:y1, x0:x1].mean() > 0.3 or c.occ[y0:y1, x0:x1].mean() > 0.3:
            print(f"extra '{it}' skipped: no free space (place it via an explicit element)", file=sys.stderr)
            continue
        c.occupy([p[0] - 0.8 * 2.2 * c.nx(s), p[1] - 0.8 * 2.2 * c.ny(s), p[0] + 0.8 * 2.2 * c.nx(s),
                  p[1] + 0.8 * 2.2 * c.ny(s)])
        el = {"type": it, "at": list(p), "size": s, "brush": brush, "color": WHITE if mono else main,
              "rot": float(c.rng.uniform(-12, 12))}
        if acc:
            el["accent"] = acc
        if acc2:
            el["accent2"] = acc2
        if it == "star":
            el["opts"] = {"filled": True}
        if it == "tree":
            el["opts"] = {"star": True}
        els.append(el)
    return els


def add_hats(c: Ctx, heads):
    els = []
    for x0, y0, x1, y1 in heads:
        hw, hh = (x1 - x0) * c.W, (y1 - y0) * c.H
        size_px = hw * 0.66
        cx = (x0 + x1) / 2 * c.W + 0.04 * hw
        cy = y0 * c.H + 0.22 * hh - 0.62 * size_px
        els.append({"type": "santa_hat", "at": [cx / c.W, cy / c.H], "size": size_px / c.u, "brush": "airbrush",
                    "color": "#e23a46", "accent": WHITE, "rot": float(c.rng.uniform(-8, 8)),
                    "opts": {"filled": True}})
    return els


# ============================================================================
# element renderer
# ============================================================================

def _colors(el):
    return {"main": dk.hex2rgb(el.get("color", WHITE)), "accent": dk.hex2rgb(el.get("accent", el.get("color", WHITE))),
            "accent2": dk.hex2rgb(el.get("accent2", el.get("accent", el.get("color", WHITE))))}


def render_element(P: dk.Painter, el: dict, rng, subject_mask=None):
    typ = el["type"]
    W, H, u = P.W, P.H, P.u
    brush = el.get("brush", "fluffy")
    t = dk.BRUSH_W[brush] * u * el.get("width", 1.0)
    colors = _colors(el)
    op = el.get("opacity", 1.0)
    wob = el.get("wobble", 1.0)
    occl = subject_mask if el.get("behind_subject") else None
    P.halo = el.get("halo", "auto")

    if typ in dk.SHAPES:
        size_px = el["size"] * u
        tt = min(t, max(1.2, size_px * 0.2))
        g = dk.Geo()
        dk.SHAPES[typ](g, rng, **el.get("opts", {}))
        sx = -1 if el.get("flip") else 1
        cx, cy = el["at"][0] * W, el["at"][1] * H
        rot = el.get("rot", 0.0)
        g.transform(lambda a: dk.rot2(a * np.array([sx, 1.0]) * size_px, rot) + np.array([cx, cy]))
        P.draw_geo(g, colors, brush, tt, rng, size_px, wob=wob, glow=el.get("glow"), opacity=op, occlude=occl)

    elif typ in dk.BOX_SHAPES:
        x0, y0, x1, y1 = el["box"]
        bw, bh = (x1 - x0) * W, (y1 - y0) * H
        flip = el.get("flip", False)
        g = dk.Geo()
        dk.BOX_SHAPES[typ](g, rng, **el.get("opts", {}))
        g.transform(lambda a: np.stack([x0 * W + ((1 - a[:, 0]) if flip else a[:, 0]) * bw, y0 * H + a[:, 1] * bh], 1))
        P.draw_geo(g, colors, brush, t, rng, min(bw, bh), wob=wob * 0.6, glow=el.get("glow"), opacity=op,
                   occlude=occl)

    elif typ == "text":
        text = el["text"].replace("\\n", "\n")
        fk = el.get("font") or pick_font(text, "kid")
        if dk.has_cjk(text) and not fk.startswith("cn"):
            fk = "cn"
        px = el["size"] * u
        lc = el.get("line_colors")
        if el.get("case") == "kid":
            text = dk.kidcase(text, rng)
        mono = el.get("monoline", brush not in ("glow",))
        scale = 2 if mono else 1
        layers, (tw, th) = dk.text_mask(text, fk, px * scale, rng, align=el.get("align", "center"),
                                        line_gap=el.get("line_gap", 1.25), jitter=el.get("jitter", 1.0),
                                        line_colors=lc,
                                        tracking=el.get("tracking", 1.04 if fk in ("script", "caps") else 1.13))
        tt = min(t, max(1.0, px * 0.06))
        if wob > 0:
            layers = [dk.hand_warp(m, px * scale, rng, amount=wob) for m in layers]
        if mono:
            layers = [dk.monoline(m, tt, scale) for m in layers]
            th, tw = layers[0].shape
        rot = el.get("rot", 0.0)
        cx, cy = el["at"][0] * W, el["at"][1] * H
        g = dk.Geo()
        for i, m in enumerate(layers):
            if rot:
                M = cv2.getRotationMatrix2D((tw / 2, th / 2), -rot, 1.0)
                cos, sin = abs(M[0, 0]), abs(M[0, 1])
                nw, nh = int(th * sin + tw * cos) + 2, int(th * cos + tw * sin) + 2
                M[0, 2] += nw / 2 - tw / 2
                M[1, 2] += nh / 2 - th / 2
                m = cv2.warpAffine(m, M, (nw, nh), flags=cv2.INTER_LINEAR)
            col = lc[i % len(lc)] if lc else None
            g.part(role="main", color=col).masks.append((m, cx - m.shape[1] / 2, cy - m.shape[0] / 2))
        P.draw_geo(g, colors, brush, tt, rng, px, glow=el.get("glow"), opacity=op, occlude=occl)

    elif typ == "rings":
        wrap = el.get("wrap", False)
        for r in el["rings"]:
            cx, cy = r["cx"] * W, r["y"] * H
            rx, ry = r["rx"] * W, r["ry"] * H
            a = np.linspace(r["a0"], r["a0"] + r["sweep"], int(r["sweep"] / (2 * math.pi) * 260))
            # loose hand-swept loop: uneven bulge + wavy vertical hand-drift + open non-closing ends
            prog = (a - a[0]) / (2 * math.pi)
            ep = r.get("egg_phase", 0.0)
            grow = (1 + r.get("grow", 0.08) * prog) * (
                1 + r.get("egg", 0.0) * np.cos(a - ep) + 0.45 * r.get("egg", 0.0) * np.sin(2 * a + ep)
            )
            x = rx * grow * np.cos(a)
            wave = r.get("wave", 0.0) * ry * np.sin(2.3 * a + r.get("wave_phase", 0.0))
            y = ry * grow * np.sin(a) + prog * ry * r.get("drift", 0.35) + wave
            ct, st = math.cos(r.get("tilt", 0)), math.sin(r.get("tilt", 0))
            pts = np.stack([cx + x * ct - y * st, cy + x * st + y * ct], 1)
            g_front, g_back = dk.Geo(), dk.Geo()
            if wrap:
                back = np.sin(a) < 0
                for gg, sel in ((g_front, ~back), (g_back, back)):
                    idx = np.where(sel)[0]
                    if len(idx) == 0:
                        continue
                    splits = np.where(np.diff(idx) > 1)[0] + 1
                    for chunk in np.split(idx, splits):
                        if len(chunk) > 2:
                            gg.path(pts[chunk], color=r["color"])
            else:
                g_front.path(pts, color=r["color"])
            if wrap and g_back.parts:
                occ = subject_mask
                if occ is None:
                    occ = np.zeros((H, W), np.float32)
                    sb = el.get("subject_box")
                    if sb:
                        x0, y0, x1, y1 = (np.array(sb) * [W, H, W, H]).astype(int)
                        occ[y0:y1, x0:x1] = 1.0
                        occ = cv2.GaussianBlur(occ, (0, 0), 3)
                # far side of the ring: hidden by the body and a little fainter (depth cue, ref 3)
                P.draw_geo(g_back, colors, brush, t, rng, rx, wob=wob, opacity=op * el.get("back_opacity", 0.7),
                           occlude=occ)
            P.draw_geo(g_front, colors, brush, t, rng, rx, wob=wob, opacity=op)

    elif typ == "staff":
        A = np.array(el["from"]) * [W, H]
        B = np.array(el["to"]) * [W, H]
        L = np.linalg.norm(B - A)
        d = (B - A) / (L + 1e-9)
        nrm = np.array([-d[1], d[0]])
        ctrl = (A + B) / 2 + nrm * el.get("bend", 0.1) * L
        tt_ = np.linspace(0, 1, 120)[:, None]
        curve = (1 - tt_) ** 2 * A + 2 * (1 - tt_) * tt_ * ctrl + tt_ ** 2 * B
        tang = np.gradient(curve, axis=0)
        tang /= np.linalg.norm(tang, axis=1, keepdims=True) + 1e-9
        cn = np.stack([-tang[:, 1], tang[:, 0]], 1)
        sp = el.get("spacing", 0.011) * u
        g = dk.Geo()
        for k in range(5):
            spread = 1 + 0.5 * tt_[:, 0]  # staff fans out a little
            g.path(curve + cn * ((k - 2) * sp * spread)[:, None])
        if el.get("text"):
            m, mx, my = dk.text_on_curve(el["text"], el.get("font", "caps"), sp * 1.75,
                                         curve + cn * (0.5 * sp * (1 + 0.5 * tt_)), rng, start=0.12)
            g.part().masks.append((m, mx, my))
        P.draw_geo(g, colors, brush, t, rng, L, wob=wob * 0.5, opacity=op)
        for nt in el.get("notes", []):
            i = int(np.clip(nt.get("t", 0.5), 0, 1) * (len(curve) - 1))
            pos = curve[i] - cn[i] * sp * nt.get("lift", 0.3)
            sub = {"type": nt["type"], "at": [pos[0] / W, pos[1] / H], "size": nt.get("size", sp * 2.3 / u),
                   "brush": nt.get("brush", "crayon"), "color": nt.get("color", WHITE), "rot": nt.get("rot", 0)}
            render_element(P, sub, rng)

    elif typ == "ornament_drop":
        cx_b, cy_b = el["at"][0] * W, el["at"][1] * H
        sz_px = el["size"] * u
        # sketchy white string from top edge down to bauble ring
        gs = dk.Geo()
        gs.path([(cx_b + rng.normal(0, 2.0), -2.0), (cx_b, max(4.0, cy_b - sz_px * 0.80))])
        P.draw_geo(gs, {"main": (1.0, 1.0, 1.0)}, "sketch", dk.BRUSH_W["sketch"] * u * 1.3, rng, max(20.0, cy_b),
                   wob=0.45, opacity=op * 0.9)
        sub = {"type": "ornament", "at": el["at"], "size": el["size"], "brush": el.get("brush", "crayon"),
               "color": el.get("color", RED), "accent": el.get("accent", YELLOW), "accent2": el.get("accent2", WHITE),
               "rot": el.get("rot", 0.0), "opts": {"filled": True}}
        render_element(P, sub, rng)

    elif typ == "garland":
        y0 = el.get("y0", 0.04) * H
        sag = el.get("sag", 0.07) * H
        xs = np.linspace(-0.02 * W, 1.02 * W, 140)
        u_t = xs / W
        # gentle twin-swag hand-drawn catenary string across the top edge
        ys = y0 + sag * (0.65 * np.sin(np.pi * np.clip(u_t, 0, 1)) + 0.35 * np.abs(np.sin(2 * np.pi * u_t)))
        curve = np.stack([xs, ys], 1)
        g = dk.Geo()
        g.path(curve)
        P.draw_geo(g, colors, brush, t, rng, W, wob=wob * 0.6, opacity=op)
        bcols = el.get("colors", ["#fff08a", "#f59ab5", "#7fb6f0", "#69d67c"])
        n_b = len(bcols)
        for i, col in enumerate(bcols):
            tx = (i + 0.65) / (n_b + 0.3)
            idx = int(np.clip(tx * (len(curve) - 1), 2, len(curve) - 3))
            px_, py_ = curve[idx]
            drop = rng.uniform(0.018, 0.036) * u
            # tiny hanging stem
            gs = dk.Geo()
            gs.path([(px_, py_), (px_ + rng.normal(0, 2.0), py_ + drop)])
            P.draw_geo(gs, colors, "sketch", t * 0.75, rng, drop, wob=0.5, opacity=op * 0.85)
            # alternate soft glowing bulbs and tiny 5-point stars
            if i % 3 == 1:
                sub = {"type": "star", "at": [px_ / W, (py_ + drop + 0.012 * u) / H], "size": rng.uniform(0.020, 0.026),
                       "brush": "glow", "color": col, "opts": {"filled": True}, "rot": float(rng.uniform(-18, 18))}
            else:
                sub = {"type": "dot", "at": [px_ / W, (py_ + drop + 0.008 * u) / H], "size": rng.uniform(0.014, 0.019),
                       "brush": "glow", "color": col, "opacity": 0.95}
            render_element(P, sub, rng)

    elif typ == "bokeh":
        n = int(el.get("count", 120))
        smin, smax = el.get("size", [0.003, 0.045])
        reg = el.get("region", [0, 0, 1, 1])
        col = dk.hex2rgb(el.get("color", WHITE))
        avoid = el.get("avoid", [])
        for _ in range(n):
            r = math.exp(rng.uniform(math.log(smin), math.log(smax))) * u
            x = rng.uniform(reg[0], reg[2]) * W
            y = rng.uniform(reg[1], reg[3]) * H
            pad_f = 0.025 * u
            if r > 0.007 * u and any(
                    f[0] * W - r - pad_f < x < f[2] * W + r + pad_f and f[1] * H - r - pad_f < y < f[3] * H + r + pad_f
                    for f in avoid):
                continue
            big = r / (smax * u)
            sig = r * rng.uniform(0.08, 0.25 + 0.5 * big)
            pad = int(r + 3 * sig + 2)
            m = np.zeros((2 * pad + 1, 2 * pad + 1), np.float32)
            cv2.circle(m, (pad * 4, pad * 4), int(r * 4), 1.0, -1, cv2.LINE_AA, shift=2)
            m = cv2.GaussianBlur(m, (0, 0), max(0.5, sig))
            a = rng.uniform(0.55, 0.95) * (1 - 0.55 * big)
            P.composite(m * a * op, col, int(x) - pad, int(y) - pad)
        for _ in range(n * 2):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            r = rng.uniform(0.6, 1.8) * u / 1000
            m = np.zeros((9, 9), np.float32)
            cv2.circle(m, (16, 16), max(1, int(r * 4)), 1.0, -1, cv2.LINE_AA, shift=2)
            P.composite(cv2.GaussianBlur(m, (0, 0), 0.6) * rng.uniform(0.4, 0.9), col, int(x) - 4, int(y) - 4)

    elif typ == "image":
        mask = load_lineart(el["src"])
        x0, y0, x1, y1 = el["box"]
        bw, bh = (x1 - x0) * W, (y1 - y0) * H
        mh, mw = mask.shape
        s = min(bw / mw, bh / mh)
        nw, nh = max(2, int(mw * s)), max(2, int(mh * s))
        m = cv2.resize(mask, (nw, nh), interpolation=cv2.INTER_AREA)
        if el.get("normalize", True):
            from skimage.morphology import skeletonize
            sk = skeletonize(m > 0.5).astype(np.uint8) * 255
            th = max(1, int(round(t * el.get("stroke", 1.0))))
            sk = cv2.dilate(sk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (th, th)))
            m = cv2.GaussianBlur(sk.astype(np.float32) / 255.0, (0, 0), 0.6)
        if el.get("flip"):
            m = m[:, ::-1].copy()
        g = dk.Geo()
        g.part().masks.append((m, x0 * W + (bw - nw) / 2, y0 * H + (bh - nh) / 2))
        P.draw_geo(g, colors, brush, t, rng, min(bw, bh), glow=el.get("glow"), opacity=op, occlude=occl)
    else:
        print(f"skip unknown element type {typ}", file=sys.stderr)


def load_lineart(path):
    if not os.path.isabs(path) and not os.path.exists(path):
        path = os.path.join(dk.SKILL_DIR, path)
    im = Image.open(path)
    if im.mode in ("RGBA", "LA") and np.asarray(im.getchannel("A")).std() > 5:
        m = np.asarray(im.getchannel("A"), np.float32) / 255.0
    else:
        g = np.asarray(im.convert("L"), np.float32) / 255.0
        border = np.concatenate([g[:4].ravel(), g[-4:].ravel(), g[:, :4].ravel(), g[:, -4:].ravel()])
        m = 1 - g if border.mean() > 0.5 else g
        thr, _ = cv2.threshold((m * 255).astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        m = (m * 255 > thr).astype(np.float32)
    ys, xs = np.where(m > 0.3)
    if len(xs) == 0:
        raise SystemExit(f"no line art found in {path}")
    p = 4
    return m[max(0, ys.min() - p):ys.max() + p, max(0, xs.min() - p):xs.max() + p]


# ============================================================================
# CLI
# ============================================================================

def parse_boxes(s):
    if not s:
        return []
    if isinstance(s, list):
        return [list(map(float, b)) for b in s]
    return [list(map(float, b.split(","))) for b in s.split(";") if b.strip()]


def save_grid(rgb, path):
    im = Image.fromarray(rgb).convert("RGB")
    W, H = im.size
    d = ImageDraw.Draw(im, "RGBA")
    f = dk.font("kid", max(12, int(min(W, H) * 0.022)))
    for i in range(1, 10):
        x, y = W * i / 10, H * i / 10
        d.line([(x, 0), (x, H)], fill=(255, 40, 40, 150), width=max(1, W // 900))
        d.line([(0, y), (W, y)], fill=(255, 40, 40, 150), width=max(1, W // 900))
        d.text((x + 3, 3), f"{i / 10:.1f}", font=f, fill=(255, 255, 0, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        d.text((3, y + 3), f"{i / 10:.1f}", font=f, fill=(255, 255, 0, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    for b in detect_faces(rgb):
        d.rectangle([b[0] * W, b[1] * H, b[2] * W, b[3] * H], outline=(0, 255, 120, 255), width=3)
    im.save(path, quality=90)


def build(rgb, spec, seed, subject_mask=None):
    rng = np.random.default_rng(seed)
    faces = parse_boxes(spec["faces"]) if "faces" in spec else detect_faces(rgb)
    subjects = parse_boxes(spec.get("subjects")) or faces_to_subjects(faces)
    text = spec.get("text")
    if isinstance(text, str):
        text = text.replace("\\n", "\n")
    looks_req = spec.get("look")
    if isinstance(looks_req, str):
        looks_preview = [x.strip() for x in looks_req.split(",") if x.strip()]
    else:
        looks_preview = list(looks_req or [])
    if subject_mask is None and subjects and any(lk in ("rings", "human_tree", "auto") for lk in looks_preview):
        import segment
        subject_mask = segment.subject_mask(rgb, subjects)
    ctx = Ctx(rgb, subjects, faces, rng, text, mask=subject_mask, font_override=spec.get("font"))
    if spec.get("anchor"):
        ctx.anchor = spec["anchor"]
    looks = spec.get("look")
    if looks == "auto" or (looks is None and not spec.get("elements")):
        excl = spec.get("exclude")
        if isinstance(excl, str):
            excl = [x.strip() for x in excl.split(",") if x.strip()]
        looks = auto_look(ctx, rgb, exclude=excl, photo_key=str(spec.get("_photo_key", "")))
    if isinstance(looks, str):
        looks = [x.strip() for x in looks.split(",") if x.strip()]
    looks = looks or []
    if len(looks) > 1:
        print(f"warning: combining looks ({','.join(looks)}) often looks overcrowded; "
              "prefer ONE single look matching one reference image", file=sys.stderr)
    if spec.get("hats") and any(lk in ("mitten", "human_tree", "santa_cozy") for lk in looks):
        print("warning: combining --hats with mitten/human_tree/santa_cozy usually causes overlap",
              file=sys.stderr)
    els = []
    # explicit elements claim their space first so auto items avoid them
    for e in spec.get("elements", []):
        if "at" in e and "size" in e:
            s = e["size"]
            ctx.occupy([e["at"][0] - ctx.nx(s), e["at"][1] - ctx.ny(s), e["at"][0] + ctx.nx(s), e["at"][1] + ctx.ny(s)])
        elif "box" in e:
            ctx.occupy(e["box"])
    hat_els = add_hats(ctx, parse_boxes(spec["hats"])) if spec.get("hats") else []
    for e in hat_els:  # hats claim their space before any text is placed
        s = e["size"]
        ctx.occupy([e["at"][0] - ctx.nx(s), e["at"][1] - ctx.ny(s), e["at"][0] + ctx.nx(s), e["at"][1] + ctx.ny(s)],
                   grow=0.02)
    for i, lk in enumerate(looks):
        if lk not in LOOKS:
            raise SystemExit(f"unknown look '{lk}'. choose from: {', '.join(LOOKS)}")
        els += LOOKS[lk](ctx, primary=(i == 0))
    if spec.get("extras"):
        ex = spec["extras"]
        ex = [x.strip() for x in ex.split(",")] if isinstance(ex, str) else ex
        els += add_xmas(ctx, ex, looks[0] if looks else "confetti")
    els += hat_els
    els += copy.deepcopy(spec.get("elements", []))
    for i, e in enumerate(els):
        e.setdefault("seed", int(seed * 1000 + i))
    g = spec.get("grade", "auto")
    if g == "auto":
        g = LOOK_GRADE.get(looks[0], "none") if looks else "none"
    return {"look": None, "applied_looks": looks, "grade": g, "seed": seed, "subjects": subjects, "faces": faces,
            "elements": els}


def render(rgb, resolved, subject_mask=None):
    img = dk.grade(rgb.astype(np.float32) / 255.0, resolved.get("grade", "none"))
    P = dk.Painter(img)
    needs = any(e.get("behind_subject") or (e.get("type") == "rings" and e.get("wrap"))
                for e in resolved["elements"] if not e.get("hidden"))
    if subject_mask is None and needs and resolved.get("subjects"):
        import segment
        subject_mask = segment.subject_mask(rgb, resolved["subjects"])
    for e in resolved["elements"]:
        if e.get("hidden"):
            continue
        render_element(P, e, np.random.default_rng(e.get("seed", 0)), subject_mask)
    return (np.clip(P.img, 0, 1) * 255 + 0.5).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", nargs="?", help="input photo (omit when using --batch)")
    ap.add_argument("-o", "--output")
    ap.add_argument("--batch", nargs="+", help="process multiple photos together with guaranteed zero-repeat looks & max 1 human_tree")
    ap.add_argument("--out-dir", help="output directory for --batch mode")
    ap.add_argument("--exclude", help="comma-separated look names to exclude when --look auto or --batch is used")
    ap.add_argument("--spec", help="spec JSON (or a previous OUT.spec.json to re-render)")
    ap.add_argument("--look", help="ONE look: rings|human_tree|santa_cozy|garland|polaroid_doodle|ribbon_bow|ornament_drop|candy_frame|heart_badge|mitten|notes|snowfall|confetti|poem|starry|auto")
    ap.add_argument("--subjects", help='normalised boxes "x0,y0,x1,y1;x0,y0,x1,y1"')
    ap.add_argument("--anchor", help='normalised "x,y" origin for notes trail (raised hand / mouth)')
    ap.add_argument("--hats", help="head boxes to put Santa hats on, same format")
    ap.add_argument("--text", help="handwritten text, \\n for new lines ('' for none)")
    ap.add_argument("--font", help="override font: kid|tall|coming|school|round|indie|caps|script|cn|cn_round")
    ap.add_argument("--extras", help="strict whitelist: gift,candy_cane,snowman,santa_hat,tree,star,snowflake")
    ap.add_argument("--grade", help="auto|none|film|soft|dreamy|icy")
    ap.add_argument("--mask", help="optional subject mask PNG (white = person) for behind_subject / wrap")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--variants", type=int, default=1)
    ap.add_argument("--grid", help="write a coordinate-grid preview to this path and exit")
    ap.add_argument("--spec-out", help="write resolved spec JSON to this path instead of next to output")
    ap.add_argument("--no-spec", action="store_true", help="do not write a sidecar .spec.json file")
    ap.add_argument("--max-side", type=int, default=4096)
    a = ap.parse_args()

    # Batch mode: globally plan distinct looks & visual families across all photos
    if a.batch:
        if not a.out_dir:
            ap.error("--out-dir is required with --batch")
        os.makedirs(a.out_dir, exist_ok=True)
        excl = [x.strip() for x in a.exclude.split(",") if x.strip()] if a.exclude else []
        base_seed = a.seed if a.seed is not None else 7
        loaded = []
        ctxs_rgbs = []
        keys = []
        for idx, inp in enumerate(a.batch):
            im = ImageOps.exif_transpose(Image.open(inp)).convert("RGB")
            if max(im.size) > a.max_side:
                s = a.max_side / max(im.size)
                im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
            rgb = np.asarray(im)
            faces = detect_faces(rgb)
            subs = faces_to_subjects(faces)
            ctx = Ctx(rgb, subs, faces, np.random.default_rng(base_seed + idx * 17))
            loaded.append((inp, rgb, faces, subs))
            ctxs_rgbs.append((ctx, rgb))
            keys.append(os.path.basename(inp))
        planned = plan_batch_looks(ctxs_rgbs, photo_keys=keys, exclude=excl)
        used_phrases: set[str] = set()
        for idx, ((inp, rgb, faces, subs), lk) in enumerate(zip(loaded, planned)):
            seed = base_seed + idx * 17
            run_mask = None
            if subs and lk in ("rings", "human_tree"):
                import segment
                run_mask = segment.subject_mask(rgb, subs)
            if a.text is not None:
                phrase = a.text
            else:
                cand_phrase = DEFAULT_TEXT.get(lk, "Merry\nChristmas")
                if cand_phrase.lower() in used_phrases:
                    cand_phrase = next((p for p in BATCH_PHRASES if p.lower() not in used_phrases), cand_phrase)
                used_phrases.add(cand_phrase.lower())
                phrase = cand_phrase
            spec = {"look": lk, "faces": faces, "subjects": subs, "text": phrase}
            if a.font is not None:
                spec["font"] = a.font
            if a.extras is not None:
                spec["extras"] = a.extras
            if a.grade is not None:
                spec["grade"] = a.grade
            resolved = build(rgb, spec, seed, subject_mask=run_mask)
            out = render(rgb, resolved, run_mask)
            stem = os.path.splitext(os.path.basename(inp))[0]
            out_path = os.path.join(a.out_dir, f"{idx + 1:02d}_{stem}_{lk}.jpg")
            Image.fromarray(out).save(out_path, quality=95)
            sp = None
            if not a.no_spec:
                sp = os.path.splitext(out_path)[0] + ".spec.json"
                with open(sp, "w", encoding="utf-8") as f:
                    json.dump(resolved, f, ensure_ascii=False, indent=1,
                              default=lambda o: o.item() if hasattr(o, "item") else list(o))
            spec_note = f"; spec: {sp}" if sp else ""
            print(f"{out_path}  (looks: {lk}; family: {LOOK_FAMILY.get(lk, lk)}; grade: {resolved.get('grade')}{spec_note})")
        return

    if not a.input:
        ap.error("input photo is required (or pass --batch photo1 photo2 ... --out-dir DIR)")

    im = ImageOps.exif_transpose(Image.open(a.input)).convert("RGB")
    if max(im.size) > a.max_side:
        s = a.max_side / max(im.size)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    rgb = np.asarray(im)
    if a.grid:
        save_grid(rgb, a.grid)
        print(a.grid)
        return
    if not a.output:
        ap.error("-o/--output is required")
    spec = {}
    if a.spec:
        with open(a.spec, encoding="utf-8-sig") as f:
            spec = json.load(f)
    for k in ("look", "subjects", "hats", "text", "font", "extras", "grade", "exclude"):
        v = getattr(a, k)
        if v is not None:
            spec[k] = v
    spec["_photo_key"] = os.path.basename(a.input)
    if a.anchor:
        spec["anchor"] = [float(v) for v in a.anchor.split(",")]
    mask = None
    if a.mask:
        m = Image.open(a.mask).convert("L").resize(im.size)
        mask = np.asarray(m, np.float32) / 255.0
    resolved_input = spec.get("look") is None and spec.get("elements") and "applied_looks" in spec
    base_seed = a.seed if a.seed is not None else spec.get("seed", 7)
    root, ext = os.path.splitext(a.output)
    ext = ext or ".png"
    for v in range(a.variants):
        seed = base_seed + v * 101
        if resolved_input:
            resolved = spec
            run_mask = mask
        else:
            run_mask = mask
            looks_req = spec.get("look")
            l_list = [x.strip() for x in looks_req.split(",")] if isinstance(looks_req, str) else list(looks_req or [])
            if run_mask is None and any(lk in ("rings", "human_tree", "auto") for lk in l_list):
                faces_tmp = parse_boxes(spec["faces"]) if "faces" in spec else detect_faces(rgb)
                subs_tmp = parse_boxes(spec.get("subjects")) or faces_to_subjects(faces_tmp)
                if subs_tmp:
                    import segment
                    run_mask = segment.subject_mask(rgb, subs_tmp)
            resolved = build(rgb, spec, seed, subject_mask=run_mask)
        out = render(rgb, resolved, run_mask)
        path = a.output if a.variants == 1 else f"{root}_{v + 1}{ext}"
        Image.fromarray(out).save(path, quality=95)
        sp = None
        if not a.no_spec:
            sp = a.spec_out if (a.spec_out and a.variants == 1) else (os.path.splitext(path)[0] + ".spec.json")
            os.makedirs(os.path.dirname(os.path.abspath(sp)), exist_ok=True)
            with open(sp, "w", encoding="utf-8") as f:
                json.dump(resolved, f, ensure_ascii=False, indent=1,
                          default=lambda o: o.item() if hasattr(o, "item") else list(o))
        spec_note = f"; spec: {sp}" if sp else ""
        print(f"{path}  (looks: {','.join(resolved.get('applied_looks') or []) or 'explicit'}; "
              f"grade: {resolved.get('grade')}{spec_note})")
        if resolved_input:
            break


if __name__ == "__main__":
    main()
