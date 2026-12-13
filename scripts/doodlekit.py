"""doodlekit - hand-drawn winter / Christmas doodle brushes and shapes.

Everything here is drawn with numpy + OpenCV + Pillow. The photo is never
modified except where a doodle is composited on top of it.

Brushes (all operate on a coverage mask, so they work for shapes, text and
imported line art alike):

    fluffy  毛绒笔   solid core + hairy fibre edge + soft glow   (mitten, rings, pink words)
    crayon  蜡笔     grainy wax core with short fibres            (blue words, trees, snowflakes)
    marker  马克笔   clean opaque line                            (house outline, notes)
    sketch  草稿线   thin line drawn 2-3 times, edges overshoot   (stars with red scribble, heart)
    chalk   粉笔点   broken sparkly dotted line + glow            (初雪 / 送给我身处冬天的朋友)
    glow    柔光     soft blurred light shape, screen blended     (yellow stars, bokeh)
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass, field

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
FONT_DIR = os.path.join(SKILL_DIR, "fonts")

FONTS = {
    "kid": "AnnieUseYourTelescope-Regular.ttf",  # airy tall thin diary hand closest to ref 3 / ref 6 (default)
    "tall": "SueEllenFrancisco-Regular.ttf",     # narrower tall hand
    "coming": "ComingSoon-Regular.ttf",          # wider childlike print (ref 7 poem)
    "school": "Schoolbell-Regular.ttf",          # rounder kid print
    "round": "Gaegu-Regular.ttf",                # softer round hand
    "indie": "IndieFlower-Regular.ttf",          # loose print
    "caps": "WaitingfortheSunrise.ttf",          # thin marker caps (ref 2 heart)
    "script": "LaBelleAurore.ttf",               # thin pen script (ref 8)
    "cn": "LongCang-Regular.ttf",                # Chinese casual hand (refs 4/5)
    "cn_round": "ZCOOLKuaiLe-Regular.ttf",       # Chinese playful round
}

# default stroke width per brush, as a fraction of min(W, H)
BRUSH_W = {"fluffy": 0.0026, "cotton": 0.0048, "crayon": 0.0026, "marker": 0.0058,
           "sketch": 0.0017, "chalk": 0.0040, "glow": 0.0050, "airbrush": 0.0040}

_font_cache: dict = {}


def font(key: str, px: int) -> ImageFont.FreeTypeFont:
    path = FONTS.get(key, key)
    if not os.path.isabs(path):
        path = os.path.join(FONT_DIR, path)
    k = (path, int(px))
    if k not in _font_cache:
        _font_cache[k] = ImageFont.truetype(path, int(max(6, px)))
    return _font_cache[k]


def has_cjk(s: str) -> bool:
    return any("\u2e80" <= ch <= "\u9fff" or "\uf900" <= ch <= "\ufaff" or "\u3000" <= ch <= "\u303f"
               for ch in s)


def hex2rgb(c) -> tuple:
    if isinstance(c, (list, tuple)):
        v = [float(x) for x in c[:3]]
        return tuple(x / 255.0 if max(v) > 1 else x for x in v)
    c = str(c).lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return tuple(int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


# ----------------------------------------------------------------------------
# geometry helpers
# ----------------------------------------------------------------------------

def catmull(pts, closed=False, n=14) -> np.ndarray:
    P = np.asarray(pts, float)
    if len(P) < 3:
        return P
    if closed:
        P = np.vstack([P[-1], P, P[0], P[1]])
    else:
        P = np.vstack([P[0], P, P[-1]])
    out = []
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2][None])
    return np.vstack(out)


def arc(cx, cy, rx, ry, a0, a1, n=None, rot=0.0) -> np.ndarray:
    n = n or max(12, int(abs(a1 - a0) / (2 * math.pi) * 90))
    a = np.linspace(a0, a1, n)
    x, y = rx * np.cos(a), ry * np.sin(a)
    if rot:
        c, s = math.cos(rot), math.sin(rot)
        x, y = x * c - y * s, x * s + y * c
    return np.stack([cx + x, cy + y], 1)


def resample(path: np.ndarray, step: float) -> np.ndarray:
    path = np.asarray(path, float)
    if len(path) < 2:
        return path
    d = np.sqrt((np.diff(path, axis=0) ** 2).sum(1))
    s = np.concatenate([[0], np.cumsum(d)])
    if s[-1] < 1e-6:
        return path[:1]
    n = max(2, int(s[-1] / step) + 1)
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, path[:, 0]), np.interp(t, s, path[:, 1])], 1)


def smooth_noise(n: int, rng, corr: float) -> np.ndarray:
    corr = max(1.0, corr)
    k = int(corr * 3) + 1
    raw = rng.normal(size=n + 2 * k)
    x = np.arange(-k, k + 1)
    ker = np.exp(-0.5 * (x / corr) ** 2)
    ker /= ker.sum()
    sm = np.convolve(raw, ker, mode="same")[k:k + n]
    # normalise by the filter's theoretical std (not the sample std, which explodes on short paths)
    return sm / (np.sqrt((ker ** 2).sum()) + 1e-9)


def wobble(path: np.ndarray, amp: float, rng, corr_px: float = 40.0, step: float = 1.5) -> np.ndarray:
    """Hand jitter: displace a resampled path along its normals with smooth noise."""
    p = resample(path, step)
    if len(p) < 3 or amp <= 0:
        return p
    tan = np.gradient(p, axis=0)
    tan /= (np.linalg.norm(tan, axis=1, keepdims=True) + 1e-9)
    nrm = np.stack([-tan[:, 1], tan[:, 0]], 1)
    disp = smooth_noise(len(p), rng, corr_px / step) * amp
    return p + nrm * disp[:, None]


def rot2(pts: np.ndarray, deg: float) -> np.ndarray:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return pts @ np.array([[c, s], [-s, c]])


def zigzag(p0, p1, n, amp, rng=None) -> np.ndarray:
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    t = np.linspace(0, 1, n)
    base = p0[None] + (p1 - p0)[None] * t[:, None]
    d = p1 - p0
    nrm = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
    sgn = np.where(np.arange(n) % 2 == 0, -1, 1) * amp
    if rng is not None:
        sgn = sgn * rng.uniform(0.6, 1.3, n)
    sgn[0] = sgn[-1] = 0
    return base + nrm[None] * sgn[:, None]


# ----------------------------------------------------------------------------
# shape geometry container
# ----------------------------------------------------------------------------

@dataclass
class Part:
    role: str = "main"          # main / accent / accent2 / or explicit colour
    color: object = None
    brush: str | None = None    # override element brush
    width: float = 1.0          # stroke multiplier
    paths: list = field(default_factory=list)   # (pts, closed, poly)
    fills: list = field(default_factory=list)   # pts
    masks: list = field(default_factory=list)   # (float mask, x0, y0) in pixel space


class Geo:
    def __init__(self):
        self.parts: list[Part] = []

    def part(self, role="main", color=None, brush=None, width=1.0) -> Part:
        for p in self.parts:
            if p.role == role and p.color == color and p.brush == brush and p.width == width:
                return p
        p = Part(role, color, brush, width)
        self.parts.append(p)
        return p

    def path(self, pts, closed=False, poly=False, **kw):
        self.part(**kw).paths.append((np.asarray(pts, float), closed, poly))

    def fill(self, pts, **kw):
        self.part(**kw).fills.append(np.asarray(pts, float))

    def dot(self, x, y, r, **kw):
        self.fill(arc(x, y, r, r, 0, 2 * math.pi, 28), **kw)

    def transform(self, fn):
        for p in self.parts:
            p.paths = [(fn(a), c, q) for a, c, q in p.paths]
            p.fills = [fn(a) for a in p.fills]
        return self


# ----------------------------------------------------------------------------
# shape library.  "centered" shapes live in roughly [-1, 1]^2 (y down);
# "box" shapes (house, mitten) live in [0, 1]^2 and are stretched to a box.
# ----------------------------------------------------------------------------

def sh_star(g, rng, points=5, inner=0.44, filled=False, scribble=False, **_):
    a = -math.pi / 2 + np.arange(2 * points) * math.pi / points
    r = np.tile([1.0, inner], points) * rng.uniform(0.9, 1.08, 2 * points)
    pts = np.stack([np.cos(a) * r, np.sin(a) * r], 1)
    if filled:
        g.fill(pts)
    else:
        g.path(pts, closed=True, poly=True)
    if scribble:  # small red zig-zag inside the top arm (ref 1)
        g.path(zigzag((0.02, -0.78), (0.02, -0.18), 13, 0.07, rng), role="accent", brush="sketch", width=1.3)


def sh_sparkle(g, rng, **_):
    pts = []
    for k in range(4):
        a = k * math.pi / 2 - math.pi / 2
        pts.append((math.cos(a), math.sin(a)))
        b = a + math.pi / 4
        pts.append((0.22 * math.cos(b), 0.22 * math.sin(b)))
    g.fill(catmull(pts, closed=True, n=6))


def sh_asterisk(g, rng, arms=3, **_):
    base = rng.uniform(0, math.pi)
    for k in range(arms):
        a = base + k * math.pi / arms + rng.normal(0, 0.08)
        L1, L2 = rng.uniform(0.8, 1.05), rng.uniform(0.8, 1.05)
        g.path([(-L1 * math.cos(a), -L1 * math.sin(a)), (L2 * math.cos(a), L2 * math.sin(a))])


def sh_cross(g, rng, **_):
    g.path([(-0.8, -0.85), (0.85, 0.8)])
    g.path([(0.8, -0.8), (-0.85, 0.85)])


def sh_dot(g, rng, **_):
    r = rng.uniform(0.92, 1.0, 10)
    a = np.linspace(0, 2 * math.pi, 10, endpoint=False)
    g.fill(catmull(np.stack([np.cos(a) * r, np.sin(a) * r], 1), closed=True))


def sh_ring(g, rng, **_):
    g.path(arc(0, 0, 1, rng.uniform(0.9, 1.0), 0, 2 * math.pi + 0.25), closed=False)


def sh_snowflake(g, rng, branches=2, **_):
    rot = rng.uniform(-0.2, 0.2)
    for k in range(6):
        a = k * math.pi / 3 - math.pi / 2 + rot
        d = np.array([math.cos(a), math.sin(a)])
        g.path([(0, 0), tuple(d)])
        levels = [(0.42, 0.32), (0.7, 0.24)] if branches <= 2 else [(0.3, 0.3), (0.52, 0.3), (0.72, 0.22), (0.88, 0.12)]
        for pos, L in levels[:max(1, branches if branches <= 2 else 4)]:
            base = d * pos
            for s in (1, -1):
                b = np.array([math.cos(a + s * 0.95), math.sin(a + s * 0.95)])
                g.path([tuple(base), tuple(base + b * L)])


def sh_heart(g, rng, **_):
    t = np.linspace(-0.06, 2 * math.pi + 0.1, 160)
    x = 16 * np.sin(t) ** 3
    y = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    x, y = x / 17.0, (y + 2.0) / 15.0 * 1.12
    x = x * (1 + 0.06 * np.sin(t * 1.7 + rng.uniform(0, 6)))
    g.path(np.stack([x, y], 1))


def sh_balloon(g, rng, **_):
    pts = [(0.0, 0.55), (-0.62, 0.3), (-0.75, -0.25), (-0.35, -0.75), (0.3, -0.78),
           (0.75, -0.35), (0.62, 0.25), (0.15, 0.55)]
    body = catmull(pts, closed=False)
    g.path(body)
    g.path(catmull([(0.15, 0.55), (0.2, 0.72), (0.05, 0.85), (-0.1, 0.7), (0.0, 0.55)]))


def sh_note(g, rng, **_):
    g.fill(arc(-0.32, 0.6, 0.3, 0.2, 0, 2 * math.pi, 30, rot=-0.45))
    g.path([(-0.06, 0.55), (-0.06, -0.92)])
    g.path(catmull([(-0.06, -0.92), (0.22, -0.68), (0.36, -0.36), (0.22, -0.06)]))


def sh_notes2(g, rng, **_):
    g.fill(arc(-0.58, 0.68, 0.27, 0.19, 0, 2 * math.pi, 30, rot=-0.45))
    g.fill(arc(0.36, 0.5, 0.27, 0.19, 0, 2 * math.pi, 30, rot=-0.45))
    g.path([(-0.34, 0.62), (-0.34, -0.7)])
    g.path([(0.6, 0.44), (0.6, -0.88)])
    g.fill([(-0.36, -0.7), (0.62, -0.9), (0.62, -0.7), (-0.36, -0.5)])


def sh_clef(g, rng, **_):
    pts = [(-0.02, 1.1), (-0.2, 1.06), (-0.2, 0.92), (-0.04, 0.92), (0.03, 0.6), (0.04, 0.0),
           (-0.02, -0.55), (0.12, -0.95), (0.24, -0.78), (0.05, -0.45), (-0.3, -0.12),
           (-0.38, 0.28), (-0.12, 0.52), (0.26, 0.44), (0.3, 0.16), (0.06, 0.04), (-0.12, 0.22)]
    g.path(catmull(pts, n=10))


def sh_tree(g, rng, star=False, ornaments=True, filled=False, **_):
    tiers = [(-1.0, -0.38, 0.42), (-0.62, 0.18, 0.64), (-0.2, 0.74, 0.86)]
    if filled:
        g.fill([(-0.14, 0.68), (0.14, 0.68), (0.16, 1.02), (-0.16, 1.02)], color="#8b5a3c", brush="crayon")
    for top, bot, hw in tiers:
        apex = (rng.normal(0, 0.02), top)
        left = (-hw, bot)
        right = (hw, bot)
        outline = np.vstack([zigzag(apex, left, 9, 0.035, rng), zigzag(left, right, 11, 0.04, rng)[1:],
                             zigzag(right, apex, 9, 0.035, rng)[1:]])
        if filled:
            g.fill(outline)
        else:
            g.path(outline)
            rows = np.linspace(top + 0.12, bot - 0.06, 5)
            for y in rows:
                w = hw * (y - top) / (bot - top) * 0.85
                if w > 0.05:
                    g.path(zigzag((-w, y), (w, y + 0.02), max(4, int(w * 16)), 0.05, rng), width=0.8)
    if not filled:
        g.path([(-0.1, 0.74), (-0.1, 1.0), (0.1, 1.0), (0.1, 0.74)])
    if ornaments:
        orn_cols = ["#fff08a", "#e8545e", "#ffffff", "#7fb6f0"]
        for k in range(7):
            y = rng.uniform(-0.72, 0.62)
            tier = [t for t in tiers if t[0] <= y <= t[1]][-1]
            w = tier[2] * (y - tier[0]) / (tier[1] - tier[0]) * 0.72
            if filled:
                g.dot(rng.uniform(-w, w), y, 0.062, color=orn_cols[k % len(orn_cols)], brush="cotton")
            else:
                g.dot(rng.uniform(-w, w), y, 0.045, role="accent2")
    if star:
        a = -math.pi / 2 + np.arange(10) * math.pi / 5
        r = np.tile([0.24 if filled else 0.2, 0.11 if filled else 0.09], 5)
        g.fill(np.stack([np.cos(a) * r, np.sin(a) * r - 1.08], 1), role="accent",
               brush="glow" if filled else None)


def sh_gift(g, rng, filled=False, **_):
    if filled:
        g.fill([(-0.72, -0.2), (0.72, -0.2), (0.72, 0.92), (-0.72, 0.92)])
        g.fill([(-0.85, -0.48), (0.85, -0.48), (0.85, -0.18), (-0.85, -0.18)])
        g.fill([(-0.13, -0.48), (0.13, -0.48), (0.13, 0.92), (-0.13, 0.92)], role="accent", brush="cotton")
        g.fill([(-0.74, 0.26), (0.74, 0.26), (0.74, 0.44), (-0.74, 0.44)], role="accent", brush="cotton")
        g.path(catmull([(0, -0.5), (-0.40, -0.92), (-0.60, -0.68), (-0.30, -0.50), (0, -0.5)]),
               role="accent", brush="fluffy", width=1.4)
        g.path(catmull([(0, -0.5), (0.40, -0.94), (0.60, -0.68), (0.30, -0.50), (0, -0.5)]),
               role="accent", brush="fluffy", width=1.4)
    else:
        g.path([(-0.72, -0.2), (-0.72, 0.92), (0.72, 0.92), (0.72, -0.2)])
        g.path([(-0.85, -0.2), (-0.85, -0.48), (0.85, -0.48), (0.85, -0.2), (-0.85, -0.2)])
        for x in (-0.1, 0.1):
            g.path([(x, -0.48), (x, 0.92)], role="accent")
        g.path(catmull([(0, -0.5), (-0.35, -0.9), (-0.55, -0.7), (-0.3, -0.52), (0, -0.5)]), role="accent")
        g.path(catmull([(0, -0.5), (0.35, -0.92), (0.55, -0.7), (0.3, -0.52), (0, -0.5)]), role="accent")


def sh_candy_cane(g, rng, filled=False, **_):
    c = np.vstack([np.linspace((0.2, 1.0), (0.2, -0.38), 20), arc(-0.17, -0.38, 0.37, 0.4, 0, -math.pi, 40),
                   [(-0.54, -0.2)]])
    c = resample(c, 0.02)
    tan = np.gradient(c, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-9
    nrm = np.stack([-tan[:, 1], tan[:, 0]], 1)
    hw = 0.17 if filled else 0.15
    L, R = c + nrm * hw, c - nrm * hw
    poly = np.vstack([L, R[::-1], L[:1]])
    if filled:
        g.fill(poly, brush="cotton")
        k = 8
        for i in range(4, len(c) - k, 13):
            g.path([tuple(L[i]), tuple(R[i + k])], role="accent", brush="crayon", width=2.2)
        g.path(poly, role="accent", brush="sketch", width=0.85)
    else:
        g.path(poly)
        k = 9
        for i in range(4, len(c) - k, 12):
            g.path([tuple(L[i]), tuple(R[i + k])], role="accent", width=1.6)


def sh_bell(g, rng, **_):
    rh = [(0.0, -0.72), (0.28, -0.64), (0.4, -0.25), (0.46, 0.25), (0.74, 0.58)]
    lh = [(-x, y) for x, y in rh[::-1]]
    g.path(catmull(lh + rh[1:]))
    g.path(arc(0, 0.6, 0.74, 0.12, 0, math.pi * 2.05))
    g.dot(0, 0.82, 0.12)
    g.path(catmull([(0, -0.72), (-0.42, -1.0), (-0.5, -0.78), (0, -0.72)]), role="accent")
    g.path(catmull([(0, -0.72), (0.42, -1.0), (0.5, -0.78), (0, -0.72)]), role="accent")


def sh_stocking(g, rng, filled=False, **_):
    pts = [(-0.36, -0.6), (-0.38, 0.2), (-0.2, 0.7), (0.25, 0.92), (0.66, 0.8), (0.72, 0.5),
           (0.3, 0.3), (0.28, -0.6)]
    cuff = [(-0.46, -0.60), (-0.46, -0.94), (0.38, -0.94), (0.38, -0.60), (-0.46, -0.60)]
    if filled:
        g.fill(catmull(pts, closed=True, n=12))
        g.fill(cuff[:-1], role="accent", brush="cotton")
        g.dot(0.18, 0.56, 0.10, role="accent", brush="cotton")
    else:
        g.path(catmull(pts, n=12))
        g.path(cuff, role="accent")


def sh_snowman(g, rng, filled=False, **_):
    if filled:
        g.fill(arc(0, 0.38, 0.56, 0.56, 0, 2 * math.pi, 40), brush="cotton")
        g.fill(arc(0, -0.52, 0.34, 0.33, 0, 2 * math.pi, 36), brush="cotton")
        # cute twig arms
        g.path([(-0.50, 0.18), (-0.96, -0.14)], color="#7a5236", brush="crayon", width=1.1)
        g.path([(0.50, 0.18), (0.96, -0.12)], color="#7a5236", brush="crayon", width=1.1)
        # cozy red scarf + tail
        g.path(catmull([(-0.35, -0.22), (0, -0.14), (0.35, -0.22)]), role="accent2", brush="crayon", width=2.4)
        g.path([(0.16, -0.18), (0.25, 0.16)], role="accent2", brush="crayon", width=2.2)
    else:
        g.path(arc(0, -0.55, 0.3, 0.3, -1.4, 2 * math.pi - 1.3))
        g.path(arc(0, 0.38, 0.55, 0.56, -1.2, 2 * math.pi - 1.1))
        g.path(catmull([(-0.32, -0.28), (0, -0.2), (0.32, -0.28)]), role="accent2", width=1.6)
        g.path([(0.15, -0.24), (0.22, 0.05)], role="accent2", width=1.6)
        g.path([(-0.52, 0.2), (-0.95, -0.15)])
        g.path([(0.52, 0.2), (0.95, -0.12)])
    for x in (-0.11, 0.11):
        g.dot(x, -0.58, 0.048 if filled else 0.04, role="accent2", color="#2b2b2b", brush="marker")
    for y in (0.16, 0.38, 0.60):
        g.dot(0, y, 0.052 if filled else 0.045, role="accent2", color="#2b2b2b", brush="marker")
    g.fill([(0, -0.50), (0.32, -0.44), (0, -0.40)], role="accent", brush="crayon")


def sh_santa_hat(g, rng, filled=False, **_):
    body = catmull([(-0.72, 0.42), (-0.52, -0.2), (-0.1, -0.68), (0.4, -0.82), (0.74, -0.58),
                    (0.5, -0.46), (0.32, -0.12), (0.55, 0.22), (0.72, 0.42)], n=12)
    (g.fill if filled else g.path)(body)
    band = catmull([(-0.82, 0.4), (0, 0.34), (0.82, 0.4), (0.84, 0.62), (0, 0.58), (-0.84, 0.62)], closed=True)
    if filled:
        g.fill(band, role="accent", brush="cotton")
        g.dot(0.78, -0.56, 0.15, role="accent", brush="cotton")
    else:
        g.path(np.vstack([band, band[:1]]), role="accent")
        g.path(arc(0.78, -0.56, 0.18, 0.18, 0, 2 * math.pi + 0.2), role="accent")


def sh_ornament(g, rng, filled=False, **_):
    if filled:
        g.fill(arc(0, 0.22, 0.72, 0.72, 0, 2 * math.pi, 44))
        g.fill([(-0.22, -0.66), (0.22, -0.66), (0.22, -0.46), (-0.22, -0.46)], role="accent", brush="crayon")
        g.path(arc(0, -0.78, 0.11, 0.13, 0, 2 * math.pi), role="accent", brush="sketch", width=1.2)
        g.path(zigzag((-0.66, 0.22), (0.66, 0.22), 11, 0.11, rng), role="accent2", brush="cotton", width=1.15)
        for dx in (-0.34, 0.0, 0.34):
            g.dot(dx, -0.06, 0.065, role="accent2", brush="cotton")
    else:
        g.path(arc(0, 0.22, 0.72, 0.72, -1.35, 2 * math.pi - 1.25))
        g.path([(-0.2, -0.5), (-0.2, -0.68), (0.2, -0.68), (0.2, -0.5)], role="accent")
        g.path(arc(0, -0.8, 0.1, 0.12, 0, 2 * math.pi), role="accent")
        g.path(zigzag((-0.68, 0.18), (0.68, 0.18), 11, 0.08, rng), role="accent")


def sh_house(g, rng, chimney=True, window=True, door=True, floor=False, **_):
    """Box shape in [0,1]^2: walls drop to y=1.03 (meant to run off the bottom edge) unless floor."""
    yb = 1.0 if floor else 1.03
    walls = [(0.06, yb), (0.06, 0.43), (-0.03, 0.43), (-0.03, 0.37), (0.47, 0.0), (1.03, 0.37),
             (1.03, 0.43), (0.94, 0.43), (0.94, yb)]
    if floor:
        walls.append((0.04, yb + 0.004))
    g.path(walls, poly=True)
    if chimney:
        s0, s1 = 0.28, 0.43
        p = lambda s: (-0.03 + s * 0.5, 0.37 - s * 0.37)  # noqa: E731 point on left roof slope
        a, b = p(s0), p(s1)
        top = a[1] - 0.14
        g.path([a, (a[0], top), (a[0] - 0.03, top), (a[0] - 0.03, top - 0.035), (b[0] + 0.03, top - 0.035),
                (b[0] + 0.03, top), (b[0], top), b], poly=True)
        cx = (a[0] + b[0]) / 2
        g.path(np.vstack([[(cx + 0.03, top - 0.06)], catmull([(cx + 0.03, top - 0.06), (cx, top - 0.1),
               (cx - 0.12, top - 0.14), (cx - 0.14, top - 0.26), (cx - 0.04, top - 0.33), (cx + 0.06, top - 0.27),
               (cx + 0.05, top - 0.15), (cx + 0.0, top - 0.1)])]))
    if window:
        x0, y0, s = 0.74, 0.55, 0.11
        g.path([(x0, y0), (x0 + s, y0), (x0 + s, y0 + s * 1.25), (x0, y0 + s * 1.25), (x0, y0)], poly=True)
        g.path([(x0 + s / 2, y0), (x0 + s / 2, y0 + s * 1.25)])
        g.path([(x0, y0 + s * 0.55), (x0 + s, y0 + s * 0.55)])
    if door:
        g.path([(0.14, yb), (0.14, 0.87), (0.33, 0.87), (0.33, yb)], poly=True)
        g.dot(0.19, 0.95, 0.008)


def sh_mitten(g, rng, cuff=True, **_):
    pts = [(0.06, 0.85), (0.03, 0.55), (0.02, 0.3), (0.12, 0.08), (0.36, 0.0), (0.6, 0.06),
           (0.72, 0.26), (0.75, 0.46), (0.86, 0.34), (0.96, 0.36), (0.97, 0.5), (0.86, 0.66),
           (0.79, 0.86)]
    g.path(catmull(pts, n=16))
    if cuff:
        x0, x1, y0, y1 = 0.05, 0.8, 0.85, 1.0
        g.path([(x0, y0), (x1, y0)], role="accent", width=1.3, brush="airbrush")
        nx, ny = 14, 4
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            g.path(zigzag((x, y0), (x, y1 + 0.02), 6, 0.006, rng), role="accent", width=1.8, brush="airbrush")
        for j in range(1, ny + 1):
            y = y0 + (y1 - y0) * j / ny
            g.path(zigzag((x0, y), (x1, y), 18, 0.004, rng), role="accent", width=1.8, brush="airbrush")


def sh_zigzag(g, rng, **_):
    g.path(zigzag((-1, 0), (1, 0), 12, 0.25, rng))


def sh_curl(g, rng, **_):
    """Decorative pen flourish used next to script text (ref 8)."""
    v = rng.choice([0, 1, 2])
    if v == 0:   # bracket with a loop at the bottom
        pts = [(0.1, -1.0), (-0.2, -0.5), (-0.25, 0.2), (0.0, 0.7), (0.35, 0.75), (0.3, 0.45), (0.05, 0.6)]
    elif v == 1:  # flat tilde tail
        pts = [(-1.0, 0.1), (-0.5, -0.15), (0.0, 0.1), (0.5, 0.25), (1.0, 0.0)]
    else:        # hook
        pts = [(-0.6, -0.4), (0.0, -0.8), (0.5, -0.4), (0.3, 0.3), (-0.2, 0.9)]
    g.path(catmull(pts, n=12))


def sh_bow(g, rng, **_):
    """Airy, dainty hand-drawn ribbon bow with wide graceful wings, tiny knot, and flowing tails."""
    l_loop = catmull([(0.0, -0.02), (-0.42, -0.44), (-1.05, -0.34), (-1.02, 0.14), (-0.42, 0.18), (0.0, 0.02)], n=14)
    r_loop = catmull([(0.0, -0.02), (0.42, -0.42), (1.05, -0.30), (1.00, 0.16), (0.42, 0.18), (0.0, 0.02)], n=14)
    g.path(l_loop)
    g.path(r_loop)
    g.path(arc(0.0, 0.0, 0.12, 0.11, 0, 2 * math.pi + 0.3, 22))
    l_tail = catmull([(-0.06, 0.08), (-0.28, 0.44), (-0.64, 0.86), (-0.82, 0.98)], n=10)
    r_tail = catmull([(0.06, 0.08), (0.30, 0.46), (0.60, 0.84), (0.82, 0.96)], n=10)
    g.path(l_tail)
    g.path(r_tail)


def sh_frame(g, rng, **_):
    """Box shape in [0,1]^2: loose hand-drawn sketchy diary border hugging outer edges."""
    g.path([(-0.01, 0.01), (0.5, 0.005), (1.01, 0.012)])
    g.path([(0.992, -0.01), (0.996, 0.5), (0.99, 1.01)])
    g.path([(1.01, 0.99), (0.5, 0.995), (-0.01, 0.988)])
    g.path([(0.008, 1.01), (0.004, 0.5), (0.01, -0.01)])


SHAPES = {
    "star": sh_star, "star5": sh_star,
    "star6": lambda g, rng, **k: sh_star(g, rng, points=6, inner=0.5, **{**k, "filled": k.get("filled", True)}),
    "sparkle": sh_sparkle, "asterisk": sh_asterisk, "cross": sh_cross, "dot": sh_dot, "ring": sh_ring,
    "snowflake": sh_snowflake, "heart": sh_heart, "balloon": sh_balloon,
    "note": sh_note, "notes2": sh_notes2, "clef": sh_clef,
    "tree": sh_tree, "gift": sh_gift, "candy_cane": sh_candy_cane, "bell": sh_bell, "stocking": sh_stocking,
    "snowman": sh_snowman, "santa_hat": sh_santa_hat, "ornament": sh_ornament, "zigzag": sh_zigzag,
    "curl": sh_curl, "bow": sh_bow,
}
BOX_SHAPES = {"house": sh_house, "mitten": sh_mitten, "frame": sh_frame}


# ----------------------------------------------------------------------------
# hand-written text -> coverage mask
# ----------------------------------------------------------------------------

def text_mask(text: str, font_key: str, px: float, rng, align="center", line_gap=1.25,
              jitter=1.0, line_colors=None, tracking=1.04):
    """Render jittered handwriting. Returns list of (mask, colour_index) layers sharing one canvas,
    plus the canvas size.  Each glyph wobbles in size, rotation and baseline."""
    lines = text.split("\n")
    px = float(px)
    asc = px * 1.1
    pad = int(px * 0.6)
    measures = []
    for ln in lines:
        w = 0.0
        for ch in ln:
            f = font(font_key, px)
            w += f.getlength(ch) * (tracking if not has_cjk(ch) else 0.98)
        measures.append(w)
    W = int(max(measures + [px]) + 2 * pad)
    Hh = int(len(lines) * px * line_gap + 2 * pad)
    n_layers = 1 if not line_colors else len(set(range(len(lines))))
    layers = [np.zeros((Hh, W), np.float32) for _ in range(len(lines) if line_colors else 1)]
    y = pad
    for li, ln in enumerate(lines):
        lw = measures[li]
        x = pad + {"left": 0, "right": W - 2 * pad - lw}.get(align, (W - 2 * pad - lw) / 2)
        drift = rng.normal(0, 0.025) * jitter
        tgt = layers[li if line_colors else 0]
        for ci, ch in enumerate(ln):
            s = px * (1 + rng.normal(0, 0.045 * jitter))
            f = font(font_key, s)
            adv = f.getlength(ch) * (tracking if not has_cjk(ch) else 0.98) * (1 + rng.normal(0, 0.03 * jitter))
            if ch.strip():
                bb = f.getbbox(ch)
                gw, gh = bb[2] + int(s * 0.5), int(s * 1.6)
                im = Image.new("L", (max(4, gw), max(4, gh)), 0)
                ImageDraw.Draw(im).text((int(s * 0.25), int(s * 0.1)), ch, font=f, fill=255)
                im = im.rotate(rng.normal(0, 3.2 * jitter), resample=Image.BICUBIC, expand=True)
                g = np.asarray(im, np.float32) / 255.0
                gx = int(x - s * 0.25 - (im.width - gw) / 2)
                gy = int(y + (asc - s * 1.1) + rng.normal(0, 0.038 * s * jitter) + drift * ci * s * 0.14
                         - s * 0.1 - (im.height - gh) / 2)
                x0, y0 = max(0, gx), max(0, gy)
                x1, y1 = min(W, gx + g.shape[1]), min(Hh, gy + g.shape[0])
                if x1 > x0 and y1 > y0:
                    tgt[y0:y1, x0:x1] = np.maximum(tgt[y0:y1, x0:x1], g[y0 - gy:y1 - gy, x0 - gx:x1 - gx])
            x += adv
        y += px * line_gap
    return layers, (W, Hh)


def text_size(text, font_key, px, line_gap=1.25):
    lines = text.split("\n")
    f = font(font_key, px)
    w = max([sum(f.getlength(c) * (1.13 if not has_cjk(c) else 0.98) for c in ln) for ln in lines] + [1])
    return w, len(lines) * px * line_gap


def hand_warp(mask: np.ndarray, px: float, rng, amount: float = 1.0) -> np.ndarray:
    """Two-scale elastic hand tremor on a text mask so straight font stems bend and wobble
    like finger/crayon handwriting on a phone screen (applied before monoline skeletonisation)."""
    if amount <= 0 or mask.size == 0:
        return mask
    h, w = mask.shape

    def field(sig):
        n = rng.normal(0, 1, (h, w)).astype(np.float32)
        sm = cv2.GaussianBlur(n, (0, 0), max(1.5, sig))
        return sm / (float(sm.std()) + 1e-6)

    s1, s2 = max(2.2, px * 0.18), max(5.0, px * 0.50)
    a1, a2 = amount * px * 0.015, amount * px * 0.012
    dx = field(s1) * a1 + field(s2) * a2
    dy = field(s1) * a1 + field(s2) * a2
    gy, gx = np.indices((h, w), dtype=np.float32)
    return cv2.remap(mask.astype(np.float32), gx + dx, gy + dy, cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def monoline(mask_hi: np.ndarray, t_px: float, scale: int = 2) -> np.ndarray:
    """Turn rendered glyphs into a single pen stroke: skeletonise the (scale x) mask and redraw it
    with a round nib of width t_px, so text looks *written with the brush* instead of typeset."""
    from skimage.morphology import skeletonize
    sk = skeletonize(mask_hi > 0.5).astype(np.uint8) * 255
    r = max(1, int(round(t_px * scale / 2)))
    th = cv2.dilate(sk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    h, w = mask_hi.shape
    return cv2.resize(th.astype(np.float32) / 255.0, (max(1, w // scale), max(1, h // scale)),
                      interpolation=cv2.INTER_AREA)


def kidcase(text: str, rng, p=0.4) -> str:
    """Childlike mixed case like 'WinTer SNow LOVE' (ref 7)."""
    out = []
    for i, ch in enumerate(text):
        if ch in "tnervsolw" and i > 0 and rng.random() < p:
            out.append(ch.upper())
        else:
            out.append(ch)
    return "".join(out)


def fit_px(text, font_key, max_w, max_h, line_gap=1.25, hi=400):
    lo, hi = 6.0, float(hi)
    for _ in range(18):
        mid = (lo + hi) / 2
        w, h = text_size(text, font_key, mid, line_gap)
        if w <= max_w and h <= max_h:
            lo = mid
        else:
            hi = mid
    return lo


def text_on_curve(text, font_key, px, curve: np.ndarray, rng, start=0.1):
    """Glyphs laid along a pixel-space polyline. Returns (mask, x0, y0)."""
    c = resample(curve, 1.0)
    seg = np.sqrt((np.diff(c, axis=0) ** 2).sum(1))
    s = np.concatenate([[0], np.cumsum(seg)])
    x0, y0 = c.min(0) - px * 2
    x1, y1 = c.max(0) + px * 2
    W, H = int(x1 - x0) + 1, int(y1 - y0) + 1
    m = np.zeros((H, W), np.float32)
    pos = start * s[-1]
    for ch in text:
        f = font(font_key, px * (1 + rng.normal(0, 0.05)))
        adv = f.getlength(ch) * 1.08
        if pos + adv > s[-1]:
            break
        i = int(np.searchsorted(s, pos + adv / 2))
        i = min(max(i, 1), len(c) - 2)
        tdir = c[i + 1] - c[i - 1]
        ang = math.degrees(math.atan2(tdir[1], tdir[0]))
        if ch.strip():
            gw, gh = int(adv + px), int(px * 1.8)
            im = Image.new("L", (gw, gh), 0)
            ImageDraw.Draw(im).text((int(px * 0.5), int(px * 0.15)), ch, font=f, fill=255)
            im = im.rotate(-ang + rng.normal(0, 4), resample=Image.BICUBIC, expand=True)
            g = np.asarray(im, np.float32) / 255.0
            cx, cy = c[i] - (x0, y0)
            gx, gy = int(cx - g.shape[1] / 2), int(cy - g.shape[0] / 2 - px * 0.45)
            a0, b0 = max(0, gx), max(0, gy)
            a1, b1 = min(W, gx + g.shape[1]), min(H, gy + g.shape[0])
            if a1 > a0 and b1 > b0:
                m[b0:b1, a0:a1] = np.maximum(m[b0:b1, a0:a1], g[b0 - gy:b1 - gy, a0 - gx:a1 - gx])
        pos += adv
    return m, int(x0), int(y0)


# ----------------------------------------------------------------------------
# brushes
# ----------------------------------------------------------------------------

def _grain(shape, rng, sigma=0.8):
    g = rng.random(shape).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), sigma)
    g -= g.min()
    return g / (g.max() + 1e-6)


def _fur(core: np.ndarray, length: float, rng, density=0.7, per=2, val=(0.35, 0.95), thick=1):
    """Hairy fibres growing from the contour of a coverage mask."""
    h, w = core.shape
    out = np.zeros((h, w), np.uint8)
    binm = (core > 0.45).astype(np.uint8)
    cnts, _ = cv2.findContours(binm, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    step = max(1, int(round(1.0 / max(density, 1e-3))))
    for c in cnts:
        pts = c[::step, 0, :].astype(np.float32)
        n = len(pts)
        if n == 0:
            continue
        ang = rng.uniform(0, 2 * math.pi, (n, per))
        L = length * rng.uniform(0.2, 1.0, (n, per)) ** 0.8
        v = (rng.uniform(*val, (n, per)) * 255).astype(int)
        ex = pts[:, None, 0] + np.cos(ang) * L
        ey = pts[:, None, 1] + np.sin(ang) * L
        for i in range(n):
            px_, py_ = int(pts[i, 0]), int(pts[i, 1])
            for k in range(per):
                cv2.line(out, (px_, py_), (int(ex[i, k]), int(ey[i, k])), int(v[i, k]), thick, cv2.LINE_AA)
    return out.astype(np.float32) / 255.0


def _fur2x(core: np.ndarray, length: float, rng, per=3, val=(0.45, 1.0), spread=0.9, step=1):
    """Fine fibres drawn at 2x resolution (1px hairs = 0.5px at output) then downsampled.
    Fibres leave the contour roughly along the normal (+-spread rad), both directions."""
    h, w = core.shape
    big = cv2.resize(core, (w * 2, h * 2), interpolation=cv2.INTER_LINEAR)
    binm = (big > 0.45).astype(np.uint8)
    out = np.zeros_like(binm)
    cnts, _ = cv2.findContours(binm, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    L2 = length * 2
    for c in cnts:
        pts = c[:, 0, :].astype(np.float32)
        n = len(pts)
        if n < 3:
            continue
        tan = np.roll(pts, -2, 0) - np.roll(pts, 2, 0)
        nang = np.arctan2(tan[:, 0], -tan[:, 1])  # normal angle
        sel = np.arange(0, n, step)
        pts, nang = pts[sel], nang[sel]
        m = len(pts)
        ang = nang[:, None] + rng.normal(0, spread, (m, per)) + np.where(rng.random((m, per)) < 0.5, 0, math.pi)
        L = L2 * rng.uniform(0.25, 1.0, (m, per)) ** 0.9
        v = (rng.uniform(*val, (m, per)) * 255).astype(int)
        ox = rng.uniform(-1, 1, (m, per))
        sx = pts[:, None, 0] + ox
        sy = pts[:, None, 1] + ox * 0.5
        ex = sx + np.cos(ang) * L
        ey = sy + np.sin(ang) * L
        for i in range(m):
            for k in range(per):
                cv2.line(out, (int(sx[i, k]), int(sy[i, k])), (int(ex[i, k]), int(ey[i, k])), int(v[i, k]), 1,
                         cv2.LINE_AA)
    return cv2.resize(out.astype(np.float32) / 255.0, (w, h), interpolation=cv2.INTER_AREA) * 1.6


def _signed_dist(core):
    b = (core > 0.5).astype(np.uint8)
    din = cv2.distanceTransform(b, cv2.DIST_L2, 3)
    dout = cv2.distanceTransform(1 - b, cv2.DIST_L2, 3)
    return din - dout, din


def stylize(core: np.ndarray, brush: str, t: float, rng, glow=None):
    """core: float32 coverage [0,1] at 1x.  Returns (alpha, glow_alpha)."""
    core = np.clip(core, 0, 1).astype(np.float32)
    zero = None
    if brush == "fluffy":   # thin airy core + crisp fuzzy bristles ("毛躁感") + soft coloured outer glow (ref 3)
        g = _grain(core.shape, rng, 0.6)
        body = cv2.GaussianBlur(core, (0, 0), 0.45) * (0.64 + 0.24 * g)
        fur = np.clip(_fur2x(core, max(3.0, t * 2.05), rng, per=5, spread=0.95, val=(0.45, 1.0)), 0, 1)
        fur = cv2.GaussianBlur(fur, (0, 0), 0.28)
        halo = cv2.GaussianBlur(core, (0, 0), max(1.8, t * 2.0)) * 0.36
        alpha = np.clip(np.maximum(np.maximum(body, fur * 0.94), halo), 0, 1)
        gl = cv2.GaussianBlur(core, (0, 0), max(2.0, t * 2.4)) * 0.42
        return alpha, gl
    if brush == "cotton":   # cloudy soft white line with a misty glow (mitten outline, snowflakes)
        g = _grain(core.shape, rng, 0.9)
        d = cv2.GaussianBlur(core, (0, 0), max(0.8, t * 0.5))
        a = np.clip((d * 1.7 - 0.32 + (g - 0.5) * 0.9) * 2.0, 0, 1)
        fur = np.clip(_fur2x(core, max(1.8, t * 1.1), rng, per=4, spread=1.1, val=(0.35, 0.9)), 0, 1)
        alpha = np.clip(np.maximum(a, fur * 0.75), 0, 1)
        gl = cv2.GaussianBlur(core, (0, 0), max(1.5, t * 2.0)) * 0.7
        return alpha, gl
    if brush == "airbrush":  # sprayed fill: soft speckled edge, slight transparency (blue polka dots)
        sd, din = _signed_dist(core)
        r = max(2.0, float(din.max()))
        e = float(np.clip(max(t * 1.6, r * 0.3), 1.5, r * 0.5))
        g = _grain(core.shape, rng, 0.7)
        spray = (rng.random(core.shape) < 0.5).astype(np.float32)
        a = np.clip(0.5 + (sd + (g - 0.5) * e * 1.4) / e, 0, 1)
        edge = (a > 0.02) & (a < 0.9)
        a = np.where(edge, a * (0.55 + 0.6 * spray), a)
        inner = 1 - 0.12 * (g > 0.72)
        alpha = np.clip(cv2.GaussianBlur(a, (0, 0), 0.5) * inner * 0.93, 0, 1)
        return alpha, (cv2.GaussianBlur(core, (0, 0), e) * 0.25 if glow else zero)
    if brush == "crayon":   # thin grainy wax with tiny fibres (blue handwriting, trees)
        g = _grain(core.shape, rng, 0.55)
        g2 = _grain(core.shape, rng, 1.4)
        soft = cv2.GaussianBlur(core, (0, 0), 0.6)
        rough = np.clip((soft - 0.45 + 0.4 * (g2 - 0.5)) * 2.6 + 0.5, 0, 1)
        holes = np.clip(0.35 + 1.5 * (g - 0.3), 0.3, 1.0)
        fur = np.clip(_fur2x(core, max(1.0, t * 0.55), rng, per=2, spread=1.0, val=(0.3, 0.75)), 0, 1)
        alpha = np.clip(np.maximum(rough * holes, fur * 0.65), 0, 1) * 0.95
        return alpha, (cv2.GaussianBlur(core, (0, 0), max(1.0, t)) * 0.12 if glow else zero)
    if brush == "marker":
        alpha = cv2.GaussianBlur(core, (0, 0), 0.5) * 0.97
        return alpha, (cv2.GaussianBlur(core, (0, 0), max(1.0, t * 1.4)) * 0.35 if glow else zero)
    if brush == "sketch":
        return core * 0.92, (cv2.GaussianBlur(core, (0, 0), max(1.0, t * 2)) * 0.25 if glow else zero)
    if brush == "chalk":
        k = max(1, int(round(t * 0.35)))
        dil = cv2.dilate(core, np.ones((2 * k + 1, 2 * k + 1), np.uint8))
        dots = (rng.random(core.shape) < 0.5).astype(np.float32)
        dots = cv2.GaussianBlur(dots, (0, 0), 0.6)
        alpha = np.clip(dil * (0.25 + 1.1 * dots), 0, 1)
        alpha = np.maximum(alpha, core * 0.55)
        gl = cv2.GaussianBlur(core, (0, 0), max(1.5, t * 1.6)) * 0.55
        return alpha, gl
    if brush == "glow":
        alpha = cv2.GaussianBlur(core, (0, 0), max(0.8, t * 0.35)) * 0.8
        gl = cv2.GaussianBlur(core, (0, 0), max(1.5, t * 1.6)) * 0.8
        return alpha, gl
    raise ValueError(f"unknown brush {brush}")


# ----------------------------------------------------------------------------
# painter
# ----------------------------------------------------------------------------

class Painter:
    def __init__(self, rgb: np.ndarray):
        self.img = rgb.astype(np.float32)
        self.H, self.W = rgb.shape[:2]
        self.u = min(self.H, self.W)
        self.halo = "auto"

    def composite(self, alpha, color, x0, y0, mode="normal"):
        h, w = alpha.shape
        ax0, ay0 = max(0, -x0), max(0, -y0)
        bx0, by0 = max(0, x0), max(0, y0)
        bx1, by1 = min(self.W, x0 + w), min(self.H, y0 + h)
        if bx1 <= bx0 or by1 <= by0:
            return
        a = np.clip(alpha[ay0:ay0 + by1 - by0, ax0:ax0 + bx1 - bx0], 0, 1)[..., None]
        dst = self.img[by0:by1, bx0:bx1]
        col = np.asarray(color, np.float32)[None, None]
        if mode == "screen":
            dst[:] = 1 - (1 - dst) * (1 - a * col)
        else:
            dst[:] = dst * (1 - a) + col * a

    # ---- drawing a Geo with a brush -----------------------------------
    def draw_geo(self, geo: Geo, colors: dict, brush: str, t: float, rng, size_px: float,
                 wob: float = 1.0, glow=None, opacity=1.0, occlude=None, halo=None):
        halo = self.halo if halo is None else halo
        allpts = []
        for p in geo.parts:
            allpts += [a for a, _, _ in p.paths] + list(p.fills)
            for m, mx, my in p.masks:
                allpts.append(np.array([[mx, my], [mx + m.shape[1], my + m.shape[0]]], float))
        if not allpts:
            return
        P = np.vstack(allpts)
        pad = int(t * 6 + 12)
        x0, y0 = np.floor(P.min(0)).astype(int) - pad
        x1, y1 = np.ceil(P.max(0)).astype(int) + pad
        x0, y0 = max(x0, -pad), max(y0, -pad)
        x1, y1 = min(x1, self.W + pad), min(y1, self.H + pad)
        if x1 <= x0 or y1 <= y0:
            return
        w, h = int(x1 - x0), int(y1 - y0)
        ss = 2
        for p in geo.parts:
            b = p.brush or brush
            tt = t * p.width * (BRUSH_W[b] / BRUSH_W[brush] if p.brush else 1.0)
            core_ss = np.zeros((h * ss, w * ss), np.uint8)
            passes = 2 if b == "sketch" else 1
            for pts, closed, poly in p.paths:
                for _ in range(passes):
                    q = pts.copy()
                    if closed:
                        q = np.vstack([q, q[:1]])
                    segs = [q]
                    if b == "sketch" and poly:  # draw polygon edges separately, overshooting
                        segs = []
                        for i in range(len(q) - 1):
                            a_, c_ = q[i], q[i + 1]
                            d = c_ - a_
                            segs.append(np.array([a_ - d * rng.uniform(0.02, 0.12), c_ + d * rng.uniform(0.02, 0.12)]))
                    for sgm in segs:
                        amp = min(max(0.5, size_px * 0.014), 3.2 + tt * 0.5) * wob * (1.6 if b == "sketch" else 1.0)
                        L = np.sqrt((np.diff(sgm, axis=0) ** 2).sum(1)).sum()
                        q2 = wobble(sgm, amp, rng, corr_px=max(10.0, min(32.0, L / 5)))
                        self._stroke(core_ss, (q2 - (x0, y0)) * ss, tt * ss, taper=(b in ("crayon", "fluffy")
                                                                                     and not closed))
            for f in p.fills:
                q = wobble(np.vstack([f, f[:1]]), max(0.3, size_px * 0.006) * wob, rng, corr_px=20)
                cv2.fillPoly(core_ss, [np.round((q - (x0, y0)) * ss * 16).astype(np.int32)], 255,
                             cv2.LINE_AA, shift=4)
            core = cv2.resize(core_ss, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
            for m, mx, my in p.masks:
                ox, oy = int(mx - x0), int(my - y0)
                a0, b0 = max(0, ox), max(0, oy)
                a1, b1 = min(w, ox + m.shape[1]), min(h, oy + m.shape[0])
                if a1 > a0 and b1 > b0:
                    core[b0:b1, a0:a1] = np.maximum(core[b0:b1, a0:a1], m[b0 - oy:b1 - oy, a0 - ox:a1 - ox])
            if core.max() <= 0:
                continue
            alpha, gl = stylize(core, b, tt, rng, glow=glow)
            if occlude is not None:
                occ = occlude[max(0, y0):max(0, y0) + h, max(0, x0):max(0, x0) + w]
                if occ.shape == alpha.shape:
                    alpha = alpha * (1 - occ)
                    gl = gl * (1 - occ) if gl is not None else None
            col = hex2rgb(p.color) if p.color else colors.get(p.role, colors["main"])
            # low contrast between ink and background: lay a soft halo of the opposite tone underneath
            # (cool shadow under light ink, light glow under coloured/dark ink) so it stays readable
            if halo:
                bx0, by0 = max(0, int(x0)), max(0, int(y0))
                bg = self.img[by0:min(self.H, int(y0) + h), bx0:min(self.W, int(x0) + w)]
                cc = core[by0 - int(y0):by0 - int(y0) + bg.shape[0], bx0 - int(x0):bx0 - int(x0) + bg.shape[1]]
                if cc.size and cc.sum() > 0:
                    lum = (bg * np.array([0.299, 0.587, 0.114], np.float32)).sum(2)
                    m = float((lum * cc).sum() / (cc.sum() + 1e-6))
                    il = 0.299 * col[0] + 0.587 * col[1] + 0.114 * col[2]
                    diff = abs(il - m)
                    sd = float(np.sqrt(((lum - m) ** 2 * cc).sum() / (cc.sum() + 1e-6)))  # busy background
                    k = 0.42 if halo is True else float(np.clip((0.32 - diff) * 1.6 + (sd - 0.08) * 2.5,
                                                                    0, 0.5))
                    if k > 0.01:
                        light_ink = il > 0.62
                        sh = cv2.GaussianBlur(alpha, (0, 0), max(1.2, tt * (0.9 if light_ink else 1.4)))
                        sh = np.clip(sh * (1.0 if light_ink else 1.6), 0, 1) * k
                        self.composite(sh * opacity, (0.36, 0.41, 0.5) if light_ink else (1.0, 1.0, 1.0),
                                       int(x0), int(y0))
            if gl is not None:
                self.composite(gl * opacity, col, int(x0), int(y0), mode="screen")
            self.composite(alpha * opacity, col, int(x0), int(y0))

    @staticmethod
    def _stroke(canvas, pts, t, taper=False):
        n = len(pts)
        if n < 2:
            if n == 1:
                cv2.circle(canvas, tuple(np.round(pts[0] * 16).astype(int)), int(max(1, t / 2) * 16), 255,
                           -1, cv2.LINE_AA, shift=4)
            return
        if not taper:
            th = max(1, int(round(t)))
            cv2.polylines(canvas, [np.round(pts * 16).astype(np.int32)], False, 255, th, cv2.LINE_AA, shift=4)
            return
        seg = np.sqrt((np.diff(pts, axis=0) ** 2).sum(1))
        s = np.concatenate([[0], np.cumsum(seg)])
        L = s[-1]
        tl = min(L * 0.3, t * 5)
        for i in range(n - 1):
            d = min(s[i], L - s[i])
            k = 1.0 if tl <= 0 else min(1.0, 0.35 + 0.65 * (d / tl) ** 0.6)
            th = max(1, int(round(t * k)))
            p0 = tuple(np.round(pts[i] * 16).astype(int))
            p1 = tuple(np.round(pts[i + 1] * 16).astype(int))
            cv2.line(canvas, p0, p1, 255, th, cv2.LINE_AA, shift=4)


# ----------------------------------------------------------------------------
# colour grades
# ----------------------------------------------------------------------------

def grade(img: np.ndarray, name: str) -> np.ndarray:
    x = img.astype(np.float32)
    if name in (None, "", "none"):
        return x
    lum = (x * np.array([0.299, 0.587, 0.114], np.float32)).sum(2, keepdims=True)
    if name == "film":
        x = lum + (x - lum) * 0.82
        x = 0.05 + x * 0.92
        x = x * np.array([0.97, 1.0, 1.04], np.float32)
    elif name == "soft":
        x = lum + (x - lum) * 0.9
        x = 0.035 + x * 0.95
    elif name == "dreamy":
        x = lum + (x - lum) * 0.8
        x = 0.14 + x * 0.84
        hi = np.clip(lum, 0, 1)
        x = x + (hi * np.array([0.05, -0.01, 0.04]) + (1 - hi) * np.array([-0.02, 0.0, 0.06])).astype(np.float32)
        bloom = cv2.GaussianBlur(x, (0, 0), max(2, min(x.shape[:2]) * 0.01))
        x = 1 - (1 - x) * (1 - bloom * 0.18)
    elif name == "icy":
        x = lum + (x - lum) * 0.75
        x = x * np.array([0.82, 0.92, 1.08], np.float32) + np.array([0.02, 0.06, 0.14], np.float32)
        bloom = cv2.GaussianBlur(x, (0, 0), max(2, min(x.shape[:2]) * 0.012))
        x = 1 - (1 - x) * (1 - bloom * 0.15)
        noise = np.random.default_rng(1).normal(0, 0.018, x.shape[:2])[..., None].astype(np.float32)
        x = x + noise
    return np.clip(x, 0, 1)
