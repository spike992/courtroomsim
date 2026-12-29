"""Draws the main menu's art into courtroomsim/assets/menu/.

    pip install pillow
    python make_menu_art.py                 # writes the PNGs
    python make_menu_art.py some/folder     # writes them somewhere else

No randomness: running it again gives the same files. All of it is temporary
art, see courtroomsim/assets/menu/README.txt.
"""
import math
import os
import sys

from px import Px, chance, rot, sheet, text_width

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "courtroomsim", "assets", "menu")

# --------------------------------------------------
# palette: dark to light. Wood, brass, red and green are sampled from courtroom_bg.png
# --------------------------------------------------
LINE = "#1c110d"
WOOD = ["#2c1a13", "#42271c", "#603724", "#7a492e", "#925c38", "#ae7446"]
BRASS = ["#4a3014", "#8a6630", "#c69a4a", "#e6c674", "#fbeeb8"]
FOLDER = ["#7e5f3c", "#a98a58", "#cbab74", "#dcc08a", "#ecd6a6"]
SAGE = ["#565c48", "#7e8468", "#a2a888", "#bcc0a0", "#d6d9bc"]
KRAFT = ["#6e4a2a", "#946a3e", "#b38750", "#c89e64", "#dfbd86"]
STONE = ["#58545a", "#827c80", "#a49e9e", "#bfb8b2", "#d9d3ca"]
SHEET = ["#a89c84", "#ccc2a8", "#e8e2ce", "#f7f3e6"]
INK = "#2a1a16"
RED = ["#52161c", "#702026", "#a02c30", "#c8483e"]
GREEN = ["#213e2e", "#2c523c", "#286e48", "#4a9464"]
BLUE = ["#22344e", "#34527a", "#4f78a8", "#7e9ab0"]
OCHRE = ["#6a4418", "#a06a20", "#cf9430", "#ecc05c"]
SLATE = ["#24242c", "#3c3c46", "#5c5c6a", "#888898"]
GLOVE = ["#8f8a98", "#c9c6cc", "#f2efe8"]
SHADED_GLOVE = ("#d6d2d4", "#a9a5b0", "#77727f")   # the gavel's hand: darker than the cursor, so that stays visible on it
ROBE = ["#15131a", "#24222c", "#383644"]
STEEL = ["#4a4e5a", "#7e8492", "#babec8", "#e6e8ee"]


def down(ramp):
    """tone -> the next darker tone of the same material"""
    return {ramp[i]: ramp[i - 1] for i in range(1, len(ramp))}


def up(ramp):
    return {ramp[i]: ramp[i + 1] for i in range(len(ramp) - 1)}


# --------------------------------------------------
# furniture
# --------------------------------------------------

def bench():
    """The judge's bench, seen from the judge's chair. Repeats sideways every 384 px."""
    W, H = 384, 56
    p = Px(W, H)
    # the top: long boards, lit along the far edge
    p.rect(0, 0, W, 38, WOOD[3])
    p.rect(0, 0, W, 1, LINE)
    p.rect(0, 1, W, 1, WOOD[5])
    p.rect(0, 2, W, 1, WOOD[4])
    for y, tone in ((11, 0), (23, 0)):
        p.rect(0, y, W, 1, WOOD[2])
        p.rect(0, y + 1, W, 1, WOOD[4])
    for i, (bx, by, bh) in enumerate(((58, 3, 8), (246, 3, 8), (140, 13, 10), (330, 13, 10), (30, 25, 12), (214, 25, 12))):
        p.rect(bx, by, 1, bh, WOOD[2])
        p.rect(bx + 1, by, 1, bh, WOOD[4])
    # grain: long broken strokes that never cross a joint
    for y in range(4, 37):
        if y in (11, 12, 23, 24):
            continue
        x = int(chance(1, y, 5) * 40)
        while x < W:
            n = 6 + int(chance(x, y, 6) * 26)
            if chance(x, y, 7) > 0.62:
                tone = WOOD[2] if chance(x, y, 8) > 0.35 else WOOD[4]
                for i in range(x, min(W, x + n)):
                    if p.at(i, y) == WOOD[3]:
                        p.put(i, y, tone)
            x += n + 8
    # knots, scratches, and the ring of somebody's coffee
    for kx, ky in ((96, 18), (290, 30), (206, 7)):
        p.ellipse(kx, ky, 3, 1.6, WOOD[2])
        p.rect(kx - 1, ky, 2, 1, WOOD[1])
    for sx, sy, n in ((176, 28, 9), (182, 30, 6), (356, 17, 8), (20, 8, 7)):
        p.line(sx, sy, sx + n, sy - 2, WOOD[5])
    # rounded front edge, a brass bead, then the front board in shadow
    p.rect(0, 38, W, 1, WOOD[5])
    p.rect(0, 39, W, 2, WOOD[4])
    p.rect(0, 41, W, 2, WOOD[3])
    p.rect(0, 43, W, 1, WOOD[2])
    p.rect(0, 44, W, 1, LINE)
    p.rect(0, 45, W, 1, BRASS[3])
    p.rect(0, 46, W, 1, BRASS[2])
    p.rect(0, 47, W, 1, BRASS[1])
    p.rect(0, 48, W, 1, LINE)
    p.rect(0, 49, W, 7, WOOD[1])
    p.rect(0, 49, W, 2, WOOD[0])
    for x in range(W):   # beads catch the light one by one
        if x % 6 == 0:
            p.put(x, 45, BRASS[4])
        if x % 6 == 4:
            p.rect(x, 45, 1, 2, BRASS[1])
    for x, y, n in ((44, 38, 5), (152, 38, 3), (268, 38, 6), (371, 38, 4)):   # worn corners
        p.rect(x, y, n, 1, WOOD[4])
        p.rect(x + 1, y + 1, n - 2, 1, WOOD[5])
    return p


def file_stand():
    """The slanted reading board the case files are piled on."""
    W, H = 172, 196
    p = Px(W, H)
    p.rect(0, 0, W, H, WOOD[2])
    p.rect(1, 1, W - 2, 1, WOOD[4])
    p.rect(1, 1, 1, H - 2, WOOD[4])
    p.rect(W - 3, 2, 2, H - 3, WOOD[1])
    for y in range(3, H - 14):   # grain runs down the side rails
        for x in (3, 4, W - 6, W - 5):
            if chance(x, y // 7, 3) > 0.6:
                p.put(x, y, WOOD[3] if x < 80 else WOOD[1])
    # green leather with a tooled gold line, scuffed where files get dragged
    p.rect(7, 7, W - 14, H - 22, GREEN[1])
    p.rect(7, 7, W - 14, 1, LINE)
    p.rect(7, 7, 1, H - 22, LINE)
    p.rect(8, 8, W - 16, 2, GREEN[0])
    p.rect(8, 8, 2, H - 24, GREEN[0])
    p.frame(11, 12, W - 22, H - 32, BRASS[1])
    for x, y in ((11, 12), (W - 12, 12), (11, H - 21), (W - 12, H - 21)):
        p.rect(x - 1, y - 1, 3, 3, BRASS[1])
        p.put(x, y, BRASS[2])
    for i in range(26):
        x, y = 14 + int(chance(i, 1) * 140), 15 + int(chance(i, 2) * 150)
        for k in range(3 + int(chance(i, 3) * 5)):
            if p.at(x + k, y) == GREEN[1]:
                p.put(x + k, y, GREEN[0])
    for x in range(12, W - 12):   # the gold has worn off in places
        for y in (12, H - 21):
            if chance(x // 3, y, 4) > 0.8:
                p.put(x, y, GREEN[0])
    # the ledge that stops the files sliding off
    p.rect(0, H - 14, W, 14, WOOD[3])
    p.rect(0, H - 14, W, 1, WOOD[5])
    p.rect(0, H - 13, W, 2, WOOD[4])
    p.rect(0, H - 4, W, 4, WOOD[1])
    for x in range(4, W, 1):
        if chance(x // 9, 9, 2) > 0.6:
            p.tint(x, H - 8, {WOOD[3]: WOOD[2]})
    for x in (6, W - 11):
        p.rect(x, H - 9, 4, 4, BRASS[1])
        p.rect(x, H - 9, 3, 3, BRASS[2])
        p.put(x, H - 9, BRASS[4])
    p.frame(0, 0, W, H, LINE)
    p.put(0, 0, None), p.put(W - 1, 0, None)
    return p


# --------------------------------------------------
# case files
# --------------------------------------------------

ICONS = {
    "play": ["#.#####.#", "#########", "#########", "#.#####.#", "....#....", "....#....", "...###...", "...###...", "...###..."],
    "character": ["..#####..", ".#######.", ".#..#..#.", ".#..#..#.", ".#######.", ".##...##.", "..#####..", "...###..."],
    "howto": ["..####..", ".##..##.", ".....##.", "....##..", "...##...", "...##...", "........", "...##..."],
    "settings": ["...##...", ".#.##.#.", "..####..", "###..###", "###..###", "..####..", ".#.##.#.", "...##..."],
    "quit": ["#####....", "#...#..#.", "#...#...#", "#.#.#####", "#...#...#", "#...#..#.", "#...#....", "#####...."],
}
FOLD_W, FOLD_H = 172, 66      # canvas of every file


def folder(ramp, w, h, tab, icon, tab_y, slope, label, wear):
    """One case file: back flap, loose papers, tab, cover, label. `label` is
    (x, y, w, h) of the paper sticker the title is typed on, `wear` adds this
    file's own damage."""
    p = Px(FOLD_W, FOLD_H)
    p.ramp = ramp
    x0, y0 = 3, 3
    y1 = y0 + h
    # back flap
    p.rect(x0 + 2, y0 + 3, w + 1, h, ramp[1])
    p.rect(x0 + 2, y1 + 2, w + 1, 1, ramp[0])
    # papers that never quite fit: every sheet sticks out somewhere else
    p.rect(x0 + 5, y0 + 2, w - 2, h - 2, SHEET[1])
    p.rect(x0 + w + 1, y0 + 6, 1, h - 12, SHEET[0])
    p.rect(x0 + 4, y0 + 1, w - 3, h - 5, SHEET[2])
    p.rect(x0 + 12, y1, w // 2, 1, SHEET[2])
    p.rect(x0 + 12 + w // 2, y1, w // 3, 1, SHEET[1])
    # coloured tab, glued to the back flap
    tx, ty = x0 + w + 1, tab_y
    p.rect(tx, ty, 17, 19, tab[1])
    p.rect(tx, ty, 16, 1, tab[3])
    p.rect(tx, ty + 1, 16, 1, tab[2])
    p.rect(tx + 15, ty + 1, 2, 18, tab[0])
    p.rect(tx, ty + 18, 17, 1, tab[0])
    p.put(tx + 16, ty, None), p.put(tx + 16, ty + 18, None)
    ic = ICONS[icon]
    ix, iy = tx + 7 - len(ic[0]) // 2, ty + 10 - len(ic) // 2
    p.rows(ix + 1, iy + 1, ic, {"#": tab[0]})
    p.rows(ix, iy, ic, {"#": SHEET[3]})
    # front cover
    p.rect(x0, y0, w, h, ramp[3])
    p.rect(x0, y0, w, 1, ramp[4])
    p.rect(x0, y0, 1, h, ramp[4])
    p.rect(x0 + 1, y1 - 1, w - 1, 1, ramp[1])
    p.rect(x0 + 1, y1 - 2, w - 2, 1, ramp[2])
    p.rect(x0 + w - 1, y0 + 1, 1, h - 1, ramp[1])
    p.rect(x0 + w - 2, y0 + 1, 1, h - 2, ramp[2])
    p.rect(x0 + 4, y0 + 1, 1, h - 3, ramp[2])          # where the card is scored to fold
    p.rect(x0 + 5, y0 + 1, 1, h - 3, ramp[4])
    for y in range(y0 + 2, y1 - 2):                      # specks in the card
        for x in range(x0 + 7, x0 + w - 3):
            c = chance(x, y, w)
            if c > 0.985:
                p.put(x, y, ramp[2])
            elif c < 0.008:
                p.put(x, y, ramp[4])
    # the label: a gummed sticker with a coloured rule, edges lifting a little
    lx, ly, lw, lh = x0 + label[0], y0 + label[1], label[2], label[3]
    p.rect(lx + 1, ly + 1, lw, lh, ramp[1])
    p.rect(lx, ly, lw, lh, SHEET[2])
    p.rect(lx, ly, lw, 1, SHEET[3])
    p.rect(lx, ly + lh - 1, lw, 1, SHEET[1])
    p.rect(lx + lw - 1, ly + 1, 1, lh - 1, SHEET[1])
    p.rect(lx + 2, ly, 2, lh, tab[2])
    p.rect(lx + 5, ly, 1, lh, tab[2])
    for k in range(3):
        p.rect(lx + lw - 3 + k, ly + lh - 1 - k, 3 - k, 1, ramp[2] if k else ramp[1])
    p.put(lx, ly, ramp[3])
    wear(p, x0, y0, w, h)
    for cx, cy in ((x0, y0), (x0, y1 - 1)):              # rubbed corners
        p.put(cx, cy, None)
    p.put(x0 + w - 1, y0, ramp[2])
    p.outline(LINE)
    p.shear(slope)
    return p


def crease(p, x0, y0, x1, y1):
    """A fold line: lit on one side, dark on the other."""
    r = p.ramp
    n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(n + 1):
        x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
        p.tint(x, y, {r[3]: r[1], r[2]: r[1], r[4]: r[2], SHEET[2]: SHEET[1], SHEET[3]: SHEET[1]})
        p.tint(x + 1, y, {r[3]: r[4], SHEET[2]: SHEET[3]})


def ring(p, cx, cy, r, gap):
    """A coffee ring, with `gap` = (from, to) degrees where the mug sat dry."""
    c = p.ramp
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            d = math.hypot(x - cx, y - cy)
            a = math.degrees(math.atan2(y - cy, x - cx)) % 360
            if gap[0] <= a <= gap[1]:
                continue
            if r - 0.6 <= d <= r + 0.5:
                p.tint(x, y, {c[3]: c[1], c[4]: c[2], c[2]: c[1], SHEET[2]: "#c8ae84", SHEET[3]: "#c8ae84", SHEET[1]: "#b09668"})
            elif r - 1.7 <= d < r - 0.6 and chance(x, y, 3) > 0.25:
                p.tint(x, y, {c[3]: c[2], SHEET[2]: "#dcc9a2"})


def blot(p, cx, cy, rx, ry):
    c = p.ramp
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1:
                p.tint(x, y, {c[3]: c[2], c[4]: c[3], SHEET[2]: "#dcc9a2"})
            if 0.62 <= d <= 1 and chance(x, y, 11) > 0.35:
                p.tint(x, y, {c[2]: c[1]})


def tape(p, x, y, w, h):
    """Yellowed sticky tape."""
    p.rect(x, y, w, h, "#e9d79a")
    p.rect(x, y, w, 1, "#f7ecc0")
    p.rect(x, y + h - 1, w, 1, "#c4ab66")
    for j in range(y, y + h, 2):   # torn ends
        p.put(x, j, p.ramp[2]), p.put(x + w - 1, j, p.ramp[2])


def wear_play(p, x, y, w, h):
    ring(p, x + 101, y + 43, 12, (185, 245))
    blot(p, x + 84, y + 50, 2, 1.5), blot(p, x + 80, y + 52, 1.2, 1)
    crease(p, x + 118, y + 1, x + 143, y + 11)
    crease(p, x + 7, y + h - 8, x + 13, y + h - 3)
    # tied shut with red ribbon
    rx = x + 117
    p.rect(rx + 5, y + 1, 1, h - 2, p.ramp[1])
    p.rect(rx, y, 5, h, RED[2]), p.rect(rx, y, 1, h, RED[3]), p.rect(rx + 4, y, 1, h, RED[1])
    for yy in range(y + 3, y + h, 4):
        p.put(rx + 2, yy, RED[1])
    # and sealed with wax: a lopsided blob, pressed with a tiny pair of scales
    cx, cy = rx + 2, y + 28
    p.ellipse(cx + 2, cy + 2, 12, 11.5, p.ramp[1])
    p.ellipse(cx, cy, 12, 11, RED[1]), p.ellipse(cx - 9, cy + 7, 3.4, 3, RED[1]), p.ellipse(cx + 9, cy + 6, 3.2, 3.6, RED[1])
    p.ellipse(cx - 0.6, cy - 0.6, 11, 10, RED[2])
    p.ellipse(cx, cy, 8.4, 7.8, RED[1]), p.ellipse(cx + 0.6, cy + 0.6, 7.8, 7.2, RED[2])
    p.rows(cx - 5, cy - 5, [".....#.....", "..#######..", ".#...#...#.", "#.#..#..#.#", "###..#..###", ".....#.....", ".....#.....", "...#####..."], {"#": RED[0]})
    for q in ((-8, -5), (-7, -6), (-6, -7), (-5, -8), (-4, -8), (-9, -3)):
        p.put(cx + q[0], cy + q[1], RED[3])
    p.put(cx - 7, cy - 5, "#f0948a"), p.put(cx - 6, cy - 6, "#f0948a")


def wear_character(p, x, y, w, h):
    crease(p, x + w - 17, y + h - 3, x + w - 3, y + h - 17)
    blot(p, x + w - 9, y + h - 6, 6, 3)
    tape(p, x + 1, y + h - 8, 12, 5)


def wear_howto(p, x, y, w, h):
    ring(p, x + w - 11, y + h - 9, 10, (20, 120))
    crease(p, x + 7, y + h - 9, x + 12, y + h - 3)


def wear_settings(p, x, y, w, h):
    # an oily thumbprint, from whoever keeps adjusting things
    for i, r in enumerate((5, 3, 1)):
        for yy in range(-7, 8):
            for xx in range(-5, 6):
                d = math.hypot(xx, yy * 0.75)
                if r - 0.5 <= d <= r + 0.4 and chance(xx + 9, yy + 9, i) > 0.12:
                    p.tint(x + w - 13 + xx, y + h - 12 + yy, {p.ramp[3]: p.ramp[1], p.ramp[4]: p.ramp[2]})
    crease(p, x + 74, y + h - 2, x + 88, y + h - 7)


def wear_quit(p, x, y, w, h):
    # torn along the bottom, and patched once already
    for i, d in enumerate((1, 2, 3, 3, 4, 3, 2, 2, 1)):
        for k in range(d):
            p.put(x + 100 + i, y + h - 1 - k, SHEET[2] if k < d - 1 else SHEET[3])
        p.put(x + 100 + i, y + h - 1 - d, p.ramp[1])
    tape(p, x + w - 21, y + h - 12, 18, 5)
    crease(p, x + 7, y + h - 12, x + 18, y + h - 2)


def curl(p, n):
    """Lift the bottom right corner of the cover by n pixels (0 = flat)."""
    if n == 0:
        return p
    o = Px(p.w, p.h)
    o.d = [r[:] for r in p.d]
    cx, cy = 3 + 148 - 1, 3 + 55 - 1
    for i in range(n + 1):
        for j in range(n + 1 - i):       # lifted away: the papers underneath, in shade
            o.put(cx - i, cy - j, SHEET[1] if i + j < n - 1 else SHEET[0])
    for i in range(n + 1):               # the flap folded back over the cover
        for j in range(n + 1):
            if i + j >= n and i <= n and j <= n and i + j <= n + n // 2 + 1:
                x, y = cx - i, cy - j
                edge = i + j == n + n // 2 + 1 or i == n or j == n
                o.put(x, y, LINE if edge else p.ramp[4] if i + j == n else p.ramp[2] if i + j < n + n // 2 else p.ramp[1])
    return o


def files():
    play = folder(FOLDER, 148, 55, RED, "play", 19, 0.0, (9, 5, 92, 31), wear_play)
    yield "file_play", sheet([curl(play, n) for n in (0, 4, 6, 8)])
    yield "file_character", folder(FOLDER, 144, 57, BLUE, "character", 38, 0.014, (9, 32, 116, 22), wear_character)
    yield "file_howto", folder(SAGE, 148, 57, GREEN, "howto", 38, -0.012, (8, 32, 126, 22), wear_howto)
    yield "file_settings", folder(KRAFT, 142, 57, OCHRE, "settings", 38, 0.010, (9, 32, 104, 22), wear_settings)
    yield "file_quit", folder(STONE, 146, 57, SLATE, "quit", 38, -0.016, (10, 32, 66, 22), wear_quit)


# --------------------------------------------------
# hands
# --------------------------------------------------

def crossed_hand(twitch=0):
    """The "i" of FIB: a gloved hand with its fingers crossed behind the court's back."""
    p = Px(30, 48)
    t = (GLOVE[2], GLOVE[1], GLOVE[0])
    # cuff
    p.rect(8, 39, 15, 8, RED[1])
    p.rect(8, 39, 15, 2, RED[2])
    p.rect(8, 45, 15, 2, RED[0])
    p.rect(20, 41, 3, 4, RED[0])
    p.rect(10, 42, 2, 2, BRASS[3])
    p.frame(7, 38, 17, 10, LINE)
    # palm, then ring and little finger folded in
    p.capsule((15.5, 31), (15.5, 34), 7.4, 6.4, t, LINE, (0.3, -0.45))
    # middle finger leans left behind the index finger, which leans right
    p.capsule((18.5, 26), (12.0 - twitch, 7.5 + twitch), 3.3, 2.9, (GLOVE[1], GLOVE[1], GLOVE[0]), LINE, (0.5, -0.1))
    p.capsule((12.0, 26), (18.8 + twitch, 5.0), 3.3, 2.9, t, LINE, (0.2, -0.45))
    p.capsule((20.0, 28.5), (20.4, 33.0), 2.9, 2.7, (GLOVE[1], GLOVE[1], GLOVE[0]), LINE, (0.5, -0.1))
    p.capsule((15.6, 29.0), (15.8, 34.0), 2.9, 2.7, t, LINE, (0.2, -0.45))
    # thumb across the folded fingers
    p.capsule((8.6, 33.5), (17.0, 35.4), 2.9, 2.5, t, LINE, (0.1, -0.5))
    # stitching on the back of the glove
    return p


# --------------------------------------------------
# the title plaque
# --------------------------------------------------

BIG = {   # 28 px tall, for FIB
    "F": [(0, 0, 21, 28), "cut", (9, 6, 12, 6), (9, 17, 12, 11), (0, 0, 0, 0)],
}

SMALL = {   # 12 px tall slab capitals
    "P": ["########.", ".###..###", ".###...##", ".###...##", ".###..###", ".#######.", ".###.....", ".###.....", ".###.....", ".###.....", ".###.....", "#####...."],
    "L": ["#####....", ".###.....", ".###.....", ".###.....", ".###.....", ".###.....", ".###.....", ".###.....", ".###...##", ".###...##", ".###..###", "#########"],
    "E": ["#########", ".###..###", ".###...##", ".###.....", ".###.##..", ".######..", ".###.##..", ".###.....", ".###.....", ".###...##", ".###..###", "#########"],
    "A": ["...###...", "...###...", "..#####..", "..##.##..", "..##.##..", ".###.###.", ".##...##.", ".#######.", ".##...##.", "###...###", "###...###", "###...###"],
    "D": ["#######..", ".###.###.", ".###..###", ".###...##", ".###...##", ".###...##", ".###...##", ".###...##", ".###...##", ".###..###", ".###.###.", "#######.."],
    "T": ["#########", "#########", "##.###.##", "#..###..#", "...###...", "...###...", "...###...", "...###...", "...###...", "...###...", "...###...", "..#####.."],
    "H": ["####.####", ".###.###.", ".###.###.", ".###.###.", ".###.###.", ".#######.", ".#######.", ".###.###.", ".###.###.", ".###.###.", ".###.###.", "####.####"],
}


def big_f():
    m = Px(21, 28)
    m.rect(0, 0, 21, 4, "1"), m.rect(3, 0, 8, 28, "1"), m.rect(0, 24, 14, 4, "1")
    m.rect(17, 0, 4, 9, "1"), m.rect(11, 12, 5, 4, "1"), m.rect(14, 10, 3, 8, "1")
    return m


def big_b():
    m = Px(23, 28)
    m.rect(0, 0, 18, 4, "1"), m.rect(3, 0, 8, 28, "1"), m.rect(0, 24, 19, 4, "1"), m.rect(8, 12, 10, 4, "1")
    m.rect(14, 2, 7, 11, "1"), m.rect(15, 15, 8, 11, "1")
    for x, y in ((20, 2), (20, 12), (22, 15), (22, 25), (18, 27), (17, 0), (22, 16)):
        m.put(x, y, None)
    m.rect(18, 26, 4, 1, "1")
    return m


def engrave(p, mask, x, y):
    """Cut a letter into the brass: dark inside, a lit lip on the far side."""
    for j in range(mask.h):
        for i in range(mask.w):
            if mask.at(i, j):
                p.put(x + i, y + j, BRASS[0] if (mask.at(i - 1, j) and mask.at(i, j - 1)) else LINE)
    for j in range(mask.h + 1):
        for i in range(mask.w + 1):
            if not mask.at(i, j) and (mask.at(i - 1, j) or mask.at(i, j - 1) or mask.at(i - 1, j - 1)):
                p.put(x + i, y + j, BRASS[4])


PLAQUE_HAND = (110, -10)   # where MainMenu puts the crossed fingers on the plaque


def plaque():
    W, H = 172, 50
    p = Px(W, H)
    p.rect(0, 0, W, H, BRASS[2])
    # bevel
    p.rect(0, 0, W, 2, BRASS[4]), p.rect(0, 0, 2, H, BRASS[3])
    p.rect(1, 2, W - 2, 1, BRASS[3])
    p.rect(0, H - 2, W, 2, BRASS[1]), p.rect(W - 2, 1, 2, H - 1, BRASS[1])
    p.rect(2, H - 3, W - 4, 1, BRASS[1])
    # brushed brass: broad, hard-edged bands of reflection
    for y in range(3, H - 3):
        for x in range(2, W - 2):
            k = (x + y * 2) % 118
            if k < 16 or 22 <= k < 26:
                p.put(x, y, BRASS[3])
    # tooled inner line
    p.frame(5, 5, W - 10, H - 10, BRASS[1])
    p.rect(6, 6, W - 12, 1, BRASS[4])
    for x, y in ((5, 5), (W - 10, 5), (5, H - 10), (W - 10, H - 10)):   # notched corners
        p.rect(x, y, 5, 5, BRASS[2])
        p.put(x + (4 if x < 80 else 0), y + (4 if y < 20 else 0), BRASS[1])
    # clipped plate corners
    for cx, sx in ((0, 1), (W - 1, -1)):
        for cy, sy in ((0, 1), (H - 1, -1)):
            for i in range(3):
                for j in range(3 - i):
                    p.put(cx + sx * i, cy + sy * j, None)
    # screws, no two turned the same way
    for (x, y), slot in zip(((8, 8), (W - 9, 8), (8, H - 9), (W - 9, H - 9)), (((-1, 0), (1, 0)), ((-1, -1), (1, 1)), ((0, -1), (0, 1)), ((1, -1), (-1, 1)))):
        p.ellipse(x, y, 2.6, 2.6, BRASS[1])
        p.ellipse(x - 0.4, y - 0.4, 1.8, 1.8, BRASS[3])
        for sx, sy in slot + ((0, 0),):
            p.put(x + sx, y + sy, LINE)
    # lettering
    x = 17
    for ch in "PLEAD":
        m = Px(9, 12)
        m.rows(0, 0, SMALL[ch], {"#": "1"})
        engrave(p, m, x, 11)
        x += 10
    x = 27
    for ch in "THE":
        m = Px(9, 12)
        m.rows(0, 0, SMALL[ch], {"#": "1"})
        engrave(p, m, x, 27)
        x += 10
    for bx in (17, 58):   # little rules either side of THE
        p.rect(bx, 32, 7, 1, LINE), p.rect(bx, 33, 7, 1, BRASS[4])
        p.rect(bx + 2, 34, 3, 1, LINE), p.rect(bx + 2, 35, 3, 1, BRASS[4])
    engrave(p, big_f(), 84, 11)
    engrave(p, big_b(), 134, 11)
    # tarnish, dents and polish marks
    for bx, by, n in ((22, 42, 9), (96, 43, 12), (150, 7, 8), (60, 7, 6)):
        for i in range(n):
            if p.at(bx + i, by) in (BRASS[2], BRASS[3]):
                p.put(bx + i, by, BRASS[1])
    for x0, y0 in ((72, 26), (76, 14), (160, 24), (12, 26)):
        for i in range(4):
            if p.at(x0 + i, y0 - i) == BRASS[2]:
                p.put(x0 + i, y0 - i, BRASS[3])
    p2 = Px(W + 2, H + 2)
    p2.blit(p, 1, 1)
    p2.outline(LINE)
    return p2


def chain():
    """One link pair of the plaque's chain. Repeats downwards every 8 px."""
    p = Px(5, 8)
    p.rows(0, 0, [".hhm.", "h...d", "h...d", "m...d", ".mdd.", "..h..", "..m..", "..d.."],
           {"h": BRASS[3], "m": BRASS[2], "d": BRASS[1]})
    return p


def glint():
    """The light that crosses the plaque. Hard-edged slanted bars."""
    p = Px(46, 52)
    for y in range(52):
        x = 34 - y // 2
        p.rect(x, y, 7, 1, "#fffbe0a8")
        p.rect(x + 9, y, 2, 1, "#fffbe070")
        p.rect(x - 3, y, 2, 1, "#fffbe048")
    return p


# --------------------------------------------------
# the gavel, held by the judge (that's you)
# --------------------------------------------------

GW, GH = 112, 104
PIVOT = (86, 92)       # the wrist: every pose turns around it


def gavel(deg, tap=0, smear=None, squash=0):
    p = Px(GW, GH)
    r = lambda x, y: rot((x, y), PIVOT, deg)
    wood = (WOOD[5], WOOD[4], WOOD[2])
    if smear:   # the swing leaves a hard-edged arc behind the head
        for y in range(GH):
            for x in range(GW):
                d = math.hypot(x - PIVOT[0], y - PIVOT[1])
                a = math.degrees(math.atan2(PIVOT[1] - y, PIVOT[0] - x)) - 32 - deg
                for lo, hi, a0, a1, tone in smear:
                    if lo <= d <= hi and a0 <= a <= a1:
                        p.put(x, y, tone)
    # black sleeve, white cuff
    p.capsule(r(88, 90), (104, 118), 9, 13, (ROBE[2], ROBE[1], ROBE[0]), LINE, (0.55, -0.2))
    p.capsule(r(83, 80), r(86, 87), 6.5, 7, (SHEET[3], SHEET[2], SHEET[1]), LINE, (0.2, -0.5))
    # handle
    p.capsule(r(32, 57), r(62, 65), 2.2, 2.6, wood, LINE, (0.2, -0.3))
    p.capsule(r(62, 65), r(92, 73), 3.0, 3.4, wood, LINE, (0.2, -0.3))
    # head: a turned cylinder standing on its striking face
    for y in range(GH):
        for x in range(GW):
            lx, ly = rot((x, y), PIVOT, -deg)
            ax, ay = lx - 30, ly - 57 + squash * 0.5
            ca, sa = math.cos(math.radians(-15)), math.sin(math.radians(-15))
            u, v = ax * ca - ay * sa, ax * sa + ay * ca     # u across the barrel, v along it
            u, v = ax, ay
            half = 9.4 if abs(v) > 8.5 else 8.2 if abs(v) > 6.5 else 9.0
            if abs(v) <= 13 - squash and abs(u) <= half + 1:
                if abs(u) > half or abs(v) > 12 - squash:
                    p.put(x, y, LINE)
                    continue
                k = u / half
                band = abs(v) <= 2.6
                ramp = BRASS[1:] if band else WOOD[2:]
                tone = 1 if k < -0.75 else 3 if k < -0.35 else 2 if k < 0.2 else 1 if k < 0.65 else 0
                if band and abs(v) > 1.9:
                    tone = max(0, tone - 1)
                if 6.5 < abs(v) <= 8.5:
                    tone = max(0, tone - 1)
                p.put(x, y, ramp[min(tone, len(ramp) - 1)])
    # the glove around the handle
    t = SHADED_GLOVE
    p.capsule(r(78, 73), r(82, 76), 7.5, 7, t, LINE, (0.1, -0.6))
    for i, x in enumerate((66, 71, 76, 81)):
        lift = tap * 4 if i == 0 else 0
        y = 63 + i * 1.2
        p.capsule(r(x + 1, y - lift), r(x - 1.5, y + 8 - lift), 2.6, 2.4, t, LINE, (0.1, -0.5))
    p.capsule(r(80, 68), r(69, 63.5), 2.5, 2.2, t, LINE, (0.0, -0.6))
    return p


def gavel_frames():
    # (inner radius, outer radius, from degrees, to degrees, tone)
    fan = ((55, 77, 0, 14, "#fbeeb8b0"), (57, 75, 14, 27, "#e6c67488"), (60, 73, 27, 40, "#c69a4a60"), (64, 70, 40, 50, "#c69a4a38"))
    return sheet([
        gavel(0), gavel(0, tap=1),            # resting, finger lifted
        gavel(16), gavel(34), gavel(52),      # picked up, raised, fully drawn back
        gavel(8, smear=fan),                  # coming down
        gavel(-3, squash=1), gavel(6),        # hit, bounce
    ])


def gavel_block():
    """The sound block. Frame 2 is the hit: pressed into the bench."""
    out = []
    for hit in (0, 1):
        p = Px(48, 18)
        y = 2 + hit
        p.ellipse(24, y + 9, 22, 5.6 - hit * 0.4, WOOD[1])
        p.rect(3, y + 5, 43, 4, WOOD[2])
        p.ellipse(24, y + 5, 21.4, 4.8, WOOD[4])
        p.ellipse(24, y + 5, 16.5, 3.2, WOOD[3])
        p.ellipse(24, y + 5.4, 15, 2.6, WOOD[2])
        for x in range(4, 45):       # brass band round the side
            e = 4.8 * math.sqrt(max(0, 1 - ((x - 24) / 21.4) ** 2))
            yy = round(y + 6 + e)
            p.put(x, yy, BRASS[3] if x < 16 else BRASS[2] if x < 34 else BRASS[1])
            p.put(x, yy + 1, BRASS[1] if x < 34 else BRASS[0])
        for x in range(10, 24):
            if p.at(x, y + 1) == WOOD[4]:
                p.put(x, y + 1, WOOD[5])
        p.outline(LINE)
        out.append(p)
    return sheet(out)


# --------------------------------------------------
# the rubber stamp
# --------------------------------------------------

def stamp():
    """Frames: in the air, pressed down."""
    out = []
    wood = (WOOD[5], WOOD[4], WOOD[2])
    for hit in (0, 1):
        p = Px(62, 50)
        d = hit * 2
        # turned handle: knob, waist, skirt
        p.capsule((31, 20 + d), (31, 30 + d), 4.4, 6.0, wood, LINE, (0.35, -0.3))
        p.capsule((31, 11 + d), (31, 12 + d), 8.6, 8.6, wood, LINE, (0.45, -0.3))
        p.rect(26, 7 + d, 3, 2, "#d29a68"), p.put(25, 9 + d, "#d29a68")
        for x in range(25, 38):
            p.put(x, 21 + d, WOOD[2])
        # brass collar
        p.rect(22, 32 + d, 19, 4, BRASS[2])
        p.rect(22, 32 + d, 19, 1, BRASS[4])
        p.rect(22, 35 + d, 19, 1, BRASS[1])
        p.rect(36, 33 + d, 5, 3, BRASS[1])
        p.frame(21, 31 + d, 21, 6, LINE)
        # wooden mount and the inky rubber under it
        p.rect(4, 37 + d, 54, 7 - hit, WOOD[4])
        p.rect(4, 37 + d, 54, 1, WOOD[5])
        p.rect(4, 42 + d - hit, 54, 2, WOOD[2])
        p.rect(50, 38 + d, 8, 4, WOOD[3])
        for x, n in ((10, 14), (30, 9), (43, 5)):
            p.rect(x, 40 + d, n, 1, WOOD[3])
        p.rect(6, 44 + d - hit, 50, 3 - hit, RED[1])
        p.rect(6, 44 + d - hit, 50, 1, RED[2])
        p.outline(LINE)
        out.append(p)
    return sheet(out)


SLANT = -0.06


def ink(lines, salt):
    """The mark the stamp leaves: bold capitals in a double border, inked unevenly
    and slammed on at a slight angle."""
    w = max(text_width(s, True) for s in lines) + 14
    h = len(lines) * 9 + 9
    p = Px(w, h + 10)
    y0 = 5
    p.frame(0, y0, w, h, RED[2]), p.frame(1, y0 + 1, w - 2, h - 2, RED[2])
    p.frame(3, y0 + 3, w - 6, h - 6, RED[2])
    for x, y in ((0, y0), (w - 1, y0), (0, y0 + h - 1), (w - 1, y0 + h - 1)):
        p.put(x, y, None)
    for y in range(p.h):
        for x in range(w):
            if p.at(x, y):
                border = min(x, w - 1 - x, y - y0, y0 + h - 1 - y) < 4
                if chance(x // 3, y // 2, salt) > (0.86 if border else 0.985):
                    p.put(x, y, None)                 # the rubber missed a spot
                elif chance(x // 6, y // 4, salt + 3) > 0.7:
                    p.put(x, y, RED[1])               # pooled ink
    p.shear(SLANT)
    # letters step up one by one, whole, so they stay readable
    for i, s in enumerate(lines):
        x = (w - text_width(s, True)) // 2
        for ch in s:
            n = text_width(ch, True) if ch != " " else 3
            step = round(SLANT * (x + n / 2 - w / 2))
            q = Px(n, 9)
            q.text(0, 0, ch, RED[2], True)
            for yy in range(9):
                for xx in range(n):
                    if q.at(xx, yy):
                        c = chance(x + xx, yy, salt + i)
                        p.put(x + xx, y0 + 5 + i * 9 + yy + step, None if c > 0.985 else RED[1] if c < 0.12 else RED[2])
            x += n + 1
    return p


def dust_puff():
    """Dust kicked out both ways from under an impact. 6 frames."""
    lit, mid, dark = "#efe4cc", "#cdbd9e", "#9a8a70"
    # per puff: angle, how far it travels, size
    puffs = [(0.02, 24, 1.0), (0.42, 19, 0.85), (0.95, 14, 0.7), (0.12, 12, 1.1), (0.62, 27, 0.55)]
    travel = (0.30, 0.62, 0.82, 0.93, 1.0, 1.06)
    size = (4.6, 5.6, 5.0, 3.6, 2.2, 1.1)
    out = []
    for f in range(6):
        p = Px(132, 30)
        for side in (-1, 1):
            for i, (a, reach, k) in enumerate(puffs):
                far = reach * (1.0 + 0.16 * side * (i % 2)) * travel[f]     # not a mirror image
                x, y = 66 + side * (30 + far * math.cos(a)), 24 - far * math.sin(a) + f * 0.4
                r = size[f] * k
                if r < 0.6:
                    p.put(x, y, dark)
                    continue
                p.ellipse(x + 0.6, y + 0.6, r, r * 0.86, dark)
                p.ellipse(x, y, r * 0.9, r * 0.78, mid)
                if r > 1.6:
                    p.ellipse(x - r * 0.25, y - r * 0.28, r * 0.55, r * 0.46, lit)
        for x in range(p.w):
            for y in range(26, 30):       # it settles on the surface, never below it
                p.put(x, y, None)
        out.append(p)
    return sheet(out)


# --------------------------------------------------
# paper things
# --------------------------------------------------

def paper(w, h, tone=SHEET):
    p = Px(w, h)
    p.rect(0, 0, w, h, tone[2])
    p.rect(0, 0, w, 1, tone[3]), p.rect(0, 0, 1, h, tone[3])
    p.rect(1, h - 1, w - 1, 1, tone[1]), p.rect(w - 1, 1, 1, h - 1, tone[1])
    return p


def id_card():
    """The player's court ID, clipped to its own paperwork. The portrait window is
    at (9, 17), 27x36; the name goes right of it."""
    W, H = 124, 66
    p = Px(W, H)
    back = paper(110, 58)                       # paperwork behind
    for y in range(8, 58, 5):
        back.rect(6, y, 98, 1, SHEET[1])
    back.shear(0.03)
    p.blit(back, 12, 2)
    c = paper(114, 58)
    c.rect(0, 0, 114, 11, BLUE[1])
    c.rect(0, 0, 114, 1, BLUE[2]), c.rect(0, 10, 114, 1, BLUE[0])
    c.text(31, 2, "COURT ID", SHEET[3], True)
    c.rect(5, 13, 31, 40, SHEET[0])             # portrait window
    c.rect(6, 14, 30, 39, BLUE[3]), c.rect(6, 14, 29, 38, "#a8c2d2")
    for y in range(14, 52):                      # height chart, like a proper mugshot
        if (y - 14) % 8 == 0:
            c.rect(6, y, 29, 1, BLUE[3])
    for y in (28, 39):                           # name lines
        c.rect(41, y, 68, 1, SHEET[0])
    # signature: a confident lie
    sx = [0, 2, 3, 5, 6, 8, 9, 11, 13, 14, 16, 18, 20, 23, 26, 30]
    sy = [3, 0, 4, 1, 4, 2, 4, 1, 4, 3, 4, 2, 4, 3, 4, 3]
    for i in range(len(sx) - 1):
        c.line(44 + sx[i], 45 + sy[i], 44 + sx[i + 1], 45 + sy[i + 1], BLUE[1])
    c.rect(41, 51, 40, 1, SHEET[0])
    # the seal says APPROVED if you don't look closely
    c.ellipse(97, 46, 8, 8, RED[2]), c.ellipse(97, 46, 6, 6, SHEET[2]), c.ellipse(97, 46, 4, 4, RED[2])
    c.rows(94, 43, ["...#...", "..###..", ".#####.", "..###..", ".##.##."], {"#": SHEET[2]})
    for y in range(37, 56):
        for x in range(88, 107):
            if c.at(x, y) == RED[2] and chance(x, y, 21) > 0.86:
                c.put(x, y, SHEET[2])
    for q in ((0, 0), (113, 0), (0, 57), (113, 57)):
        c.put(q[0], q[1], None)
    c2 = Px(116, 60)
    c2.blit(c, 1, 1), c2.outline(LINE)
    # shadow of the card on the paperwork
    for y in range(60):
        for x in range(116):
            if c2.at(x, y) and p.at(3 + x + 2, 5 + y + 2) in (SHEET[1], SHEET[2], SHEET[3]):
                p.put(3 + x + 2, 5 + y + 2, SHEET[0])
    o = Px(W, H)
    o.blit(p, 0, 0), o.outline(LINE), o.blit(c2, 2, 5)
    return o


def name_form():
    """Form 7-B, change of name. The line to write on is at y = 53."""
    W, H = 196, 118
    p = paper(W - 4, H - 4)
    # a second carbon copy peeking out
    o = Px(W, H)
    pink = paper(W - 6, H - 5, ["#a87c74", "#d0a498", "#e4c0b2", "#f0d4c8"])
    o.blit(pink, 5, 4)
    o.outline(LINE)
    for x in (10, 176):                          # punched holes
        p.ellipse(x, 7, 2.6, 2.6, SHEET[0]), p.ellipse(x + 0.4, 7.4, 1.9, 1.9, LINE)
    p.rect(10, 27, 172, 1, INK), p.rect(10, 29, 172, 1, SHEET[1])
    p.rect(12, 56, 168, 1, INK)                  # the line you write on
    p.rows(12, 48, ["#...#", ".#.#.", "..#..", ".#.#.", "#...#"], {"#": RED[2]})
    p.rect(12, 63, 7, 7, SHEET[1]), p.frame(11, 62, 9, 9, INK)   # box, already ticked for you
    p.rows(12, 61, [".......##", "......##.", "##...##..", ".##.##...", "..###....", "...#....."], {"#": BLUE[1]})
    for x0, y0, x1, y1 in ((150, 0, 191, 26), (0, 92, 14, 113)):   # folds
        n = max(x1 - x0, y1 - y0)
        for i in range(n):
            p.tint(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), {SHEET[2]: SHEET[1], SHEET[3]: SHEET[2]})
            p.tint(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n) + 1, {SHEET[2]: SHEET[3]})
    for x, y, r in ((180, 67, 2.4), (184, 72, 1.3), (176, 73, 0.9)):   # ink drops
        p.ellipse(x, y, r, r, BLUE[1])
    o2 = Px(W, H)
    o2.blit(p, 1, 1), o2.outline(LINE)
    o.blit(o2, 0, 0)
    return o


def form_button():
    """A small card tag. Frames: normal, hover, pressed."""
    out = []
    for f in range(3):
        p = Px(78, 24)
        y = 1 + (2 if f == 2 else 0)
        base = FOLDER if f != 1 else [FOLDER[1], FOLDER[2], FOLDER[3], FOLDER[4], "#f7e8c4"]
        if f != 2:
            p.rect(3, y + 3, 74, 19, "#1c110d60")
        p.rect(1, y, 75, 19, base[3])
        p.rect(1, y, 75, 1, base[4]), p.rect(1, y, 1, 19, base[4])
        p.rect(1, y + 17, 75, 2, base[1]), p.rect(75, y + 1, 1, 18, base[1])
        p.frame(4, y + 3, 69, 12, base[2])
        for q in ((1, y), (75, y), (1, y + 18), (75, y + 18)):
            p.put(q[0], q[1], None)
        body = Px(78, 24)
        for yy in range(24):
            for xx in range(78):
                if p.at(xx, yy) and p.at(xx, yy) != "#1c110d60":
                    body.put(xx, yy, p.at(xx, yy))
        body.outline(LINE)
        p.blit(body, 0, 0)
        out.append(p)
    return sheet(out)


# --------------------------------------------------
# light and dust
# --------------------------------------------------

def light_shaft():
    """Sunlight from the tall window, falling to the left. Flat, see-through steps."""
    p = Px(200, 150)
    for y in range(150):
        x = 172 - y
        for a, b, c in ((0, 13, "#ffe6b01c"), (15, 28, "#ffe6b01c"), (3, 10, "#ffe6b02c"), (18, 24, "#ffe6b02c")):
            p.rect(x + a, y, b - a + y // 9, 1, c)
    return p


def dust_mote():
    """Frames: small, medium, bright."""
    a, b, c = Px(3, 3), Px(3, 3), Px(3, 3)
    a.put(1, 1, "#e8dcc490")
    b.put(1, 1, "#f7ecd0d0")
    c.rows(0, 0, [".o.", "oXo", ".o."], {"o": "#f7ecd060", "X": "#fffbe8"})
    return sheet([a, b, c])


# --------------------------------------------------
# cursors
# --------------------------------------------------

HAND = {"#": LINE, "w": GLOVE[2], "s": GLOVE[1], "d": GLOVE[0], "r": "#d8342e", "R": "#8e1f24", "L": "#f0645a",
        "b": BRASS[3], "B": BRASS[1]}

CURSOR_NORMAL = [
    ".##............",
    "#ww#...........",
    "#wws#..........",
    ".#wws#.........",
    "..#wws#.##.....",
    "...#wws#ws#....",
    "....#wwsws###..",
    ".##..#wwwws#s#.",
    "#ww###wwwwwws#.",
    "#wwwwwwwwwwws##",
    ".##wwwwwwwwwss#",
    "...#wwwwwwwss#.",
    "....#wwwwwss##..",
    ".....##wss##Lr#.",
    ".......##Lrrrr##",
    "........#Lrbrrr##",
    ".........#rrrrrrR#",
    "..........#rrrrR#.",
    "...........#rRR#..",
    "............###...",
]
CURSOR_POINT = [
    "....##.......",
    "...#ws#......",
    "...#ws#......",
    "...#ws#......",
    "...#ws#......",
    "...#ws###....",
    "...#ws#ws##..",
    ".###ws#ws#s#.",
    "#ww#wwwws#ws#",
    "#wwwwwwwwwws#",
    ".#wwwwwwwwws#",
    "..#wwwwwwwsd#",
    "..#wwwwwwsd#.",
    "...#wwwssd#..",
    "..##########.",
    "..#LLLLLLr#..",
    "..#LrrbrrR#..",
    "..#LrrrrrR#..",
    "..#LrrbrrR#..",
    "..#rrrrrRR#..",
    "...#######...",
]
CURSOR_PRESS = [
    ".............",
    ".............",
    "....##.......",
    "...#ws#......",
    "...#ws#......",
    "...#ws###....",
    ".###ws#ws##..",
    "#ww#ws#ws#s#.",
    "#wwwwwwwwwws#",
    ".#wwwwwwwwws#",
    "..#wwwwwwwsd#",
    "..#wwwwwwsd#.",
    "...#wwwssd#..",
    "..##########.",
    "..#LLLLLLr#..",
    "..#LrrbrrR#..",
    "..#LrrrrrR#..",
    "..#rrrrrRR#..",
    "...#######...",
]
CURSOR_CROSSED = [
    "........###....",
    "...##..#wws#...",
    "..#ss#.#wws#...",
    "..#sss#wwws#...",
    "...#ss#wws#....",
    "...#sd#wws#....",
    "....#d#wws#....",
    "....##wwws##...",
    ".....#wws#sd#..",
    "....#wwws#ss#..",
    "....#wws#sss#..",
    ".##.#wws#ssd##.",
    "#ww##www##s#ws#",
    "#wwwwwwwwwwwws#",
    ".##wwwwwwwwwsd#",
    "...#wwwwwwsd#..",
    "..###########..",
    "..#LLLLLLLr#...",
    "..#LrrbrrrR#...",
    "..#LrrrrrrR#...",
    "..#LrrbrrrR#...",
    "..#rrrrrrRR#...",
    "...########....",
]
CURSOR_TEXT = [
    "###.###",
    "#w###w#",
    "##www##",
    ".##w##.",
    "..#w#..",
    "..#w#..",
    "..#w#..",
    "..#w#..",
    "..#w#..",
    "..#w#..",
    "..#w#..",
    ".##w##.",
    "##www##",
    "#w###w#",
    "###.###",
]


def cursor(rows):
    p = Px(max(len(r) for r in rows) + 2, len(rows) + 2)
    p.rows(1, 1, rows, HAND)
    p.outline(LINE)          # twice as thick, so white gloves stand out on paper too
    return p


# --------------------------------------------------

def everything():
    yield "bench", bench()
    yield "file_stand", file_stand()
    yield from files()
    yield "plaque", plaque()
    yield "plaque_chain", chain()
    yield "plaque_glint", glint()
    yield "crossed_fingers", sheet([crossed_hand(0), crossed_hand(1)])
    yield "gavel", gavel_frames()
    yield "gavel_block", gavel_block()
    yield "stamp", stamp()
    yield "ink_character", ink(["SWORN"], 1)
    yield "ink_howto", ink(["READ"], 2)
    yield "ink_settings", ink(["RIGGED"], 3)
    yield "ink_quit", ink(["CASE", "DISMISSED"], 4)
    yield "dust_puff", dust_puff()
    yield "dust_mote", dust_mote()
    yield "light_shaft", light_shaft()
    yield "id_card", id_card()
    yield "name_form", name_form()
    yield "form_button", form_button()
    yield "cursor_normal", cursor(CURSOR_NORMAL)
    yield "cursor_point", cursor(CURSOR_POINT)
    yield "cursor_press", cursor(CURSOR_PRESS)
    yield "cursor_crossed", cursor(CURSOR_CROSSED)
    yield "cursor_text", cursor(CURSOR_TEXT)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, art in everything():
        art.image().save(os.path.join(OUT, name + ".png"))
        print(f"{name}.png  {art.w}x{art.h}")
