"""A tiny pixel-art canvas: hard edges, flat tones, no blending or blur.

Colors are "#rrggbb" strings (or "#rrggbbaa"), None is transparent. Everything
is drawn at 1 image pixel = 1 art pixel. Light always comes from the top left.
"""
import json
import math
import os

from PIL import Image

LIGHT = (-0.6, -0.8)   # pointing from the object towards the light

_GLYPHS = json.load(open(os.path.join(os.path.dirname(__file__), "..", "font", "glyphs.json")))


def rgba(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in range(0, 6, 2)) + ((int(c[6:8], 16),) if len(c) == 8 else (255,))


class Px:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.d = [[None] * w for _ in range(h)]

    # ---- single pixels ----
    def put(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.d[y][x] = c

    def at(self, x, y):
        return self.d[y][x] if 0 <= x < self.w and 0 <= y < self.h else None

    def tint(self, x, y, table):
        """Swap the tone under a pixel (for creases and stains that follow the material)."""
        c = self.at(x, y)
        if c in table:
            self.put(x, y, table[c])

    # ---- shapes ----
    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.put(i, j, c)

    def frame(self, x, y, w, h, c):
        self.rect(x, y, w, 1, c)
        self.rect(x, y + h - 1, w, 1, c)
        self.rect(x, y, 1, h, c)
        self.rect(x + w - 1, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            self.put(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
            xs = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= y + 0.5) != (y1 <= y + 0.5):
                    xs.append(x0 + (y + 0.5 - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(math.ceil(a - 0.5), math.ceil(b - 0.5)):
                    self.put(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
            for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.put(x, y, c)

    def capsule(self, p0, p1, r0, r1, tones, outline=None, cuts=(0.45, -0.35)):
        """A round limb from p0 to p1. tones = (light, mid, dark), picked by which
        way the surface faces, so a limb redrawn at another angle is lit right."""
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ll = dx * dx + dy * dy or 1
        m = max(r0, r1) + 2
        x0, x1 = math.floor(min(p0[0], p1[0]) - m), math.ceil(max(p0[0], p1[0]) + m)
        y0, y1 = math.floor(min(p0[1], p1[1]) - m), math.ceil(max(p0[1], p1[1]) + m)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                t = max(0.0, min(1.0, ((x - p0[0]) * dx + (y - p0[1]) * dy) / ll))
                r = r0 + (r1 - r0) * t
                ox, oy = x - (p0[0] + dx * t), y - (p0[1] + dy * t)
                dist = math.hypot(ox, oy)
                if dist <= r:
                    lit = (ox * LIGHT[0] + oy * LIGHT[1]) / r
                    self.put(x, y, tones[0] if lit > cuts[0] else tones[2] if lit < cuts[1] else tones[1])
                elif outline and dist <= r + 1.0:
                    self.put(x, y, outline)

    # ---- whole-canvas operations ----
    def blit(self, o, x, y):
        for j in range(o.h):
            for i in range(o.w):
                if o.d[j][i] is not None:
                    self.put(x + i, y + j, o.d[j][i])

    def rows(self, x, y, rows, key):
        """Stamp hand-drawn rows: one character per pixel, looked up in `key`."""
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch in key:
                    self.put(x + i, y + j, key[ch])

    def outline(self, c, corners=False):
        near = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        if corners:
            near += [(1, 1), (-1, 1), (1, -1), (-1, -1)]
        add = [(x, y) for y in range(self.h) for x in range(self.w)
               if self.d[y][x] is None and any(self.at(x + a, y + b) is not None for a, b in near)]
        for x, y in add:
            self.d[y][x] = c

    def shear(self, slope):
        """A small drawn tilt: columns step up or down by whole pixels."""
        o = Px(self.w, self.h)
        for x in range(self.w):
            s = round(slope * (x - self.w / 2))
            for y in range(self.h):
                if self.d[y][x] is not None:
                    o.put(x, y + s, self.d[y][x])
        self.d = o.d

    def text(self, x, y, s, c, bold=False, gap=1):
        """The game font at 1 art pixel per font pixel. Returns the x after the text."""
        for ch in s:
            if ch == " ":
                x += 4
                continue
            g = _GLYPHS[ch]
            w = max(len(r) for r in g)
            for j, r in enumerate(g):
                for i, p in enumerate(r):
                    if p == "#":
                        self.put(x + i, y + j, c)
                        if bold:
                            self.put(x + i + 1, y + j, c)
            x += w + gap + (1 if bold else 0)
        return x

    def image(self):
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([rgba(c) if c else (0, 0, 0, 0) for r in self.d for c in r])
        return im


def text_width(s, bold=False, gap=1):
    return Px(1, 1).text(0, 0, s, None, bold, gap) - gap


def sheet(frames):
    """Frames side by side in one strip."""
    o = Px(sum(f.w for f in frames), frames[0].h)
    x = 0
    for f in frames:
        o.blit(f, x, 0)
        x += f.w
    return o


def rot(p, pivot, deg):
    a = math.radians(deg)
    x, y = p[0] - pivot[0], p[1] - pivot[1]
    return (pivot[0] + x * math.cos(a) - y * math.sin(a), pivot[1] + x * math.sin(a) + y * math.cos(a))


def chance(x, y, salt=0):
    """A fixed 0..1 value per pixel, so wear lands in the same place every run."""
    n = (x * 374761393 + y * 668265263 + salt * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
