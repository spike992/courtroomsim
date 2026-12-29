"""Draws the art of the screens behind the main menu (Play, Character, How to
Play, Settings) into courtroomsim/assets/menu/.

    pip install pillow
    python make_desk_art.py                 # writes the PNGs
    python make_desk_art.py some/folder     # writes them somewhere else

Same palette and rules as make_menu_art.py: no randomness, all of it temporary,
see courtroomsim/assets/menu/README.txt.
"""
import math
import os

import make_menu_art as menu
from make_menu_art import (BLUE, BRASS, FOLDER, GREEN, INK, KRAFT, LINE, OCHRE, OUT, RED, SAGE, SHEET, SLATE, STEEL,
                           STONE, WOOD, blot, crease, folder, ink, paper, ring, tape)
from px import Px, chance, rot, sheet, text_width

SHADE = "#1c110d60"


def boxed(p, w, h, x=1, y=1):
    """p on a bigger canvas with a dark outline around it."""
    o = Px(w, h)
    o.blit(p, x, y)
    o.outline(LINE)
    return o


def fold(p, x0, y0, x1, y1):
    n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(n):
        x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
        p.tint(x, y, {SHEET[2]: SHEET[1], SHEET[3]: SHEET[2]})
        p.tint(x, y + 1, {SHEET[2]: SHEET[3]})


def holes(p, xs, y=7):
    for x in xs:
        p.ellipse(x, y, 2.6, 2.6, SHEET[0]), p.ellipse(x + 0.4, y + 0.4, 1.9, 1.9, LINE)


# --------------------------------------------------
# on every screen
# --------------------------------------------------

def nameplate_back():
    """A judge's desk name block, turned into the way back. The word goes on the
    brass at x = 22 (typed by the game)."""
    W, H = 76, 28
    p = Px(W, H)
    # the block: a triangular bar seen from the front, lit along the top edge
    p.poly([(3, 25), (6, 2), (70, 2), (73, 25)], WOOD[3])
    p.rect(6, 2, 64, 1, WOOD[5]), p.rect(6, 3, 64, 1, WOOD[4])
    p.rect(3, 23, 70, 2, WOOD[1])
    for y in range(5, 23):
        for x in range(4, 73):
            if p.at(x, y) == WOOD[3] and chance(x // 9, y, 31) > 0.72:
                p.put(x, y, WOOD[2])
    # brass plate with two screws and a worn arrow
    p.rect(7, 5, 62, 16, BRASS[2])
    p.rect(7, 5, 62, 1, BRASS[4]), p.rect(7, 5, 1, 16, BRASS[3])
    p.rect(7, 20, 62, 1, BRASS[1]), p.rect(68, 6, 1, 15, BRASS[1])
    for i in range(13):
        p.tint(44 + i, 19 - i, {BRASS[2]: BRASS[3]}), p.tint(45 + i, 19 - i, {BRASS[2]: BRASS[3]})
        p.tint(49 + i, 19 - i, {BRASS[2]: BRASS[3]})
    for x in (9, 66):
        p.put(x, 7, BRASS[0]), p.put(x, 18, BRASS[0])
    arrow = ["....#...", "...##...", "..######", ".#######", "..######", "...##...", "....#..."]
    p.rows(12, 10, arrow, {"#": BRASS[4]}), p.rows(11, 9, arrow, {"#": BRASS[0]})
    p.outline(LINE)
    return p


def small_tag():
    """Card tag for short words. Frames: normal, hover, pressed."""
    out = []
    for f in range(3):
        p = Px(56, 20)
        y = 1 + (2 if f == 2 else 0)
        b = FOLDER if f != 1 else [FOLDER[1], FOLDER[2], FOLDER[3], FOLDER[4], "#f7e8c4"]
        q = Px(56, 20)
        q.rect(1, y, 53, 15, b[3])
        q.rect(1, y, 53, 1, b[4]), q.rect(1, y, 1, 15, b[4])
        q.rect(1, y + 14, 53, 1, b[1]), q.rect(53, y + 1, 1, 14, b[1])
        for c in ((1, y), (53, y), (1, y + 14), (53, y + 14)):
            q.put(c[0], c[1], None)
        q.outline(LINE)
        if f != 2:
            p.rect(3, 5, 53, 14, SHADE)
        p.blit(q, 0, 0)
        out.append(p)
    return sheet(out)


def checkbox():
    """Frames: empty, ticked with a pen that didn't stay inside."""
    out = []
    for f in range(2):
        p = Px(18, 16)
        p.rect(1, 4, 11, 11, SHEET[1]), p.rect(2, 5, 10, 10, SHEET[3]), p.frame(1, 4, 11, 11, INK)
        p.frame(0, 3, 13, 13, INK)
        if f:
            p.rows(3, 1, ["............##", "...........##.", "..........##..", ".........##...", "#.......##....", "##.....##.....",
                          ".##...##......", "..##.##.......", "...###........", "....#........."], {"#": BLUE[1]})
        out.append(p)
    return sheet(out)


# --------------------------------------------------
# Play: the docket
# --------------------------------------------------

menu.ICONS.update({
    "open": ["......##.", ".....###.", "....###..", "...###...", "..###....", ".###.....", ".##......", "#........", "#####.###"],
    "code": [".........", "#########", "##.....##", "#.#...#.#", "#..#.#..#", "#...#...#", "#.......#", "#########", "........."],
    "docket": ["#.#######", ".........", "#.#######", ".........", "#.#######", ".........", "#.####...", "........."],
})


def wear_open(p, x, y, w, h):
    crease(p, x + w - 15, y + 2, x + w - 3, y + 13)
    crease(p, x + 7, y + h - 9, x + 13, y + h - 3)
    p.rect(x + w - 24, y + 3, 15, 13, RED[2])                    # a court stamp, licked and stuck on crooked
    p.rect(x + w - 24, y + 3, 15, 1, RED[3])
    p.frame(x + w - 22, y + 5, 11, 9, "#e6b0a0")
    p.rows(x + w - 19, y + 7, ["..#..", ".###.", "#####", "..#..", ".###."], {"#": "#e6b0a0"})
    for i in range(0, 15, 2):
        p.put(x + w - 24 + i, y + 3, p.ramp[3]), p.put(x + w - 24 + i, y + 15, p.ramp[3])


def wear_code(p, x, y, w, h):
    # closed with a string around two paper buttons
    for cx, cy in ((x + w - 40, y + 9), (x + w - 14, y + 9)):
        p.ellipse(cx + 1, cy + 1, 4, 4, p.ramp[1]), p.ellipse(cx, cy, 4, 4, RED[2]), p.ellipse(cx - 0.5, cy - 0.5, 2.4, 2.4, RED[3])
        p.put(cx, cy, INK)
    for xx in range(x + w - 36, x + w - 17):
        p.put(xx, y + 6 + (xx // 7) % 2, SHEET[3]), p.put(xx, y + 12 - (xx // 9) % 2, SHEET[2])
    ring(p, x + 24, y + 2, 9, (180, 360))


def wear_docket(p, x, y, w, h):
    for i in range(3):                                          # sticky notes of every colour along the edge
        p.rect(x + w - 30 + i * 9, y - 2, 7, 9 + i % 2 * 2, (OCHRE[3], "#d98a80", "#9cc0a4")[i])
        p.rect(x + w - 30 + i * 9, y + 6 + i % 2 * 2, 7, 1, (OCHRE[2], "#b8685e", "#789c80")[i])
    crease(p, x + 7, y + h - 12, x + 16, y + h - 3)


def docket_files():
    yield "file_open", folder(FOLDER, 148, 57, RED, "open", 26, 0.010, (8, 21, 137, 33), wear_open)
    yield "file_code", folder(KRAFT, 146, 57, OCHRE, "code", 26, -0.012, (5, 21, 141, 33), wear_code)
    yield "file_docket", folder(SAGE, 148, 57, BLUE, "docket", 26, 0.008, (3, 21, 144, 33), wear_docket)


def docket_sheet():
    """The form that belongs to the chosen file. Everything on it is typed by the
    game; the rule under the title is at y = 28."""
    W, H = 196, 182
    o = Px(W, H)
    o.blit(boxed(paper(W - 8, H - 7, ["#5c7468", "#8ca492", "#b4c8b4", "#ccdccc"]), W, H, 5, 4), 0, 0)
    p = paper(W - 5, H - 5)
    p.rect(10, 27, W - 25, 1, INK), p.rect(10, 29, W - 25, 1, SHEET[1])
    for y in range(4, H - 8, 5):                  # torn out of a pad: perforated down the left side
        p.put(3, y, SHEET[0]), p.put(3, y + 1, SHEET[0])
    fold(p, W - 34, H - 6, W - 6, H - 30)
    fold(p, 0, 74, 9, 68)
    p.rect(W - 26, H - 6, 9, 1, SHEET[3])
    o.blit(boxed(p, W, H), 0, 0)
    return o


def docket_row():
    """One room on the public docket. Frames: normal, hovered, chosen."""
    out = []
    for f in range(3):
        p = Px(172, 26)
        if f:
            tone = ("#f3e6a4", "#ecd672")[f - 1]    # highlighter pen: not quite straight
            for x in range(1, 170):
                top = 1 + (chance(x // 23, 1, 41) > 0.5)
                bot = 23 + (chance(x // 31, 2, 41) > 0.5)
                p.rect(x, top, 1, bot - top, tone)
        for x in range(0, 172, 3):
            p.put(x, 25, SHEET[0]), p.put(x + 1, 25, SHEET[0])
        if f == 2:                                   # and a red margin bracket
            p.rect(0, 2, 2, 21, RED[2]), p.rect(0, 2, 4, 2, RED[2]), p.rect(0, 21, 4, 2, RED[2])
        out.append(p)
    return sheet(out)


def lock():
    p = Px(9, 11)
    p.rows(0, 0, ["..#####..", ".#sSSs#.", ".#S###s#.", ".#S#.#s#."], {"#": LINE, "s": STEEL[1], "S": STEEL[3]})
    p.rect(2, 1, 5, 1, STEEL[2])
    p.rect(0, 4, 9, 7, LINE), p.rect(1, 5, 7, 5, BRASS[2]), p.rect(1, 5, 7, 1, BRASS[4]), p.rect(1, 9, 7, 1, BRASS[1])
    p.rect(4, 6, 1, 3, LINE)
    return p


def docket_empty():
    """Nobody on the docket but a spider in a judge's wig, on its thread."""
    p = Px(64, 66)
    ink_ = INK
    p.rect(32, 0, 1, 26, SHEET[0])
    # cobweb strung from the rule above
    for a in (14, 34, 56, 78, 102, 124, 146, 166):
        q = rot((32 + 28, 0), (32, 0), a)
        p.line(32, 0, round(q[0]), round(q[1]), SHEET[1])
    for r in (9, 17, 25):
        last = None
        for a in range(14, 167, 8):
            sag = 1.6 * math.sin(math.radians((a - 14) * 7.4)) ** 2
            q = rot((32 + r - sag, 0), (32, 0), a)
            if last:
                p.line(round(last[0]), round(last[1]), round(q[0]), round(q[1]), SHEET[1])
            last = q
    # legs, body, wig, spectacles
    for side in (-1, 1):
        for i, (kx, ky, fx, fy) in enumerate(((10, 34, 17, 40), (13, 40, 18, 50), (12, 47, 15, 58), (8, 52, 8, 63))):
            p.line(32 + side * 5, 42 + i * 2, 32 + side * kx, ky, ink_)
            p.line(32 + side * kx, ky, 32 + side * fx, fy, ink_)
    p.ellipse(32, 47, 8.4, 8.0, ink_), p.ellipse(31, 45, 5.2, 4.6, SLATE[1]), p.ellipse(29.5, 43.5, 1.6, 1.2, SLATE[2])
    p.ellipse(32, 34, 6.4, 5.6, ink_)
    p.rect(28, 34, 3, 3, SHEET[3]), p.rect(33, 34, 3, 3, SHEET[3]), p.rect(29, 35, 1, 2, ink_), p.rect(34, 35, 1, 2, ink_)
    for x, y in ((26, 30), (29, 28), (32, 27), (35, 28), (38, 30), (25, 34), (39, 34), (25, 38), (39, 38), (26, 41), (38, 41)):
        p.ellipse(x, y, 2.6, 2.4, ink_)
    for x, y in ((26, 30), (29, 28), (32, 27), (35, 28), (38, 30), (25, 34), (39, 34), (25, 38), (39, 38), (26, 41), (38, 41)):
        p.ellipse(x, y, 1.7, 1.5, SHEET[2]), p.put(x - 1, y - 1, SHEET[3]), p.put(x + 1, y + 1, SHEET[0])
    return p


def docket_closed():
    """The sign on the courtroom door when the server can't be reached."""
    W, H = 116, 66
    p = Px(W, H)
    p.line(58, 4, 24, 26, KRAFT[1]), p.line(58, 4, 92, 26, KRAFT[1])      # string over a nail
    p.line(58, 5, 24, 27, KRAFT[0]), p.line(58, 5, 92, 27, KRAFT[0])
    p.ellipse(58, 4, 2.6, 2.6, LINE), p.ellipse(57.6, 3.6, 1.4, 1.4, STEEL[2])
    s = Px(W, H)
    s.rect(6, 25, 104, 34, WOOD[3])
    s.rect(6, 25, 104, 1, WOOD[5]), s.rect(6, 26, 104, 1, WOOD[4]), s.rect(6, 57, 104, 2, WOOD[1])
    for y in range(28, 57):
        for x in range(7, 109):
            if chance(x // 13, y, 51) > 0.74:
                s.put(x, y, WOOD[2])
    s.frame(10, 29, 96, 26, BRASS[1])
    for x, y in ((23, 27), (91, 27)):
        s.ellipse(x, y, 1.6, 1.6, LINE)
    # CLOSED in letters twice the size of the small print
    t = Px(60, 10)
    t.text(0, 0, "CLOSED", SHEET[2], True)
    w = text_width("CLOSED", True)
    x0 = 58 - w
    for dx, dy, c in ((1, 1, WOOD[0]), (0, 0, None)):
        for y in range(10):
            for x in range(w):
                if t.at(x, y):
                    s.rect(x0 + x * 2 + dx, 35 + y * 2 + dy, 2, 2, c or (SHEET[3] if y < 3 else SHEET[2]))
    s.outline(LINE)
    p.blit(s, 0, 0)
    return p


# --------------------------------------------------
# Character: the line-up
# --------------------------------------------------

WALL = ["#6d7f82", "#8b9c9c", "#a5b4b0", "#bccac2"]


def photo(w, h, border, foot):
    """A glossy print: white edge, wider at the foot."""
    p = paper(w, h, ["#a7a49a", "#cfccc0", "#f0ede2", "#fffdf4"])
    p.rect(border - 1, border - 1, w - border * 2 + 2, h - border - foot + 2, "#a7a49a")
    return p


FOOT = 9                                              # height of one foot on the chart, in big pixels
DIGITS = {1: "010110010010111", 2: "111001111100111", 3: "111001111001111", 4: "101101111001001",
          5: "111100111001111", 6: "111100111101111"}


def chart(w, h, floor, salt):
    """The wall with the height chart; heads at the 5 are tall. The figures stand
    on the row `floor`; without one in the picture it's just wall."""
    s = Px(w, h)
    s.rect(0, 0, w, h, WALL[2])
    for y in range(h):
        for x in range(w):
            if chance(x // 5, y // 3, salt) > 0.93:
                s.put(x, y, WALL[1])
    n = 1
    while floor - n * FOOT >= -FOOT:
        y = floor - n * FOOT
        s.rect(0, y, w, 1, WALL[0])
        for x in range(0, w, 2):
            s.put(x, y + 5, WALL[1])
        for x in (1, w - 4):                          # stencilled numbers
            s.rect(x - 1, y + 1, 5, FOOT - 1, WALL[2])
            for i, on in enumerate(DIGITS.get(n, "0" * 15)):
                if on == "1":
                    s.put(x + i % 3, y + 3 + i // 3, WALL[0])
        n += 1
    if floor < h:
        s.rect(0, floor - 3, w, h, SLATE[2]), s.rect(0, floor - 3, w, 1, SLATE[1]), s.rect(0, floor - 1, w, 1, SLATE[3])
        for x in range(w):
            if chance(x // 6, 5, salt + 1) > 0.6:
                s.put(x, floor + 3, SLATE[1])
    return s


def enlarge(p, s, x0, y0, k):
    """Puts the small picture s on p with every pixel k times as big."""
    for y in range(s.h):
        for x in range(s.w):
            p.rect(x0 + x * k, y0 + y * k, k, k, s.at(x, y))


def lineup():
    """The line-up wall, photographed: 104x58 big pixels (2x2) starting at 6,6.
    The figures stand on big row 51 (y = 108), 26 big pixels apart, from 13."""
    s = chart(104, 58, 51, 61)
    for x in range(12, 100, 26):                      # where to stand
        s.rect(x - 1, 53, 5, 1, OCHRE[3]), s.rect(x + 1, 52, 1, 3, OCHRE[3])
    p = photo(218, 140, 5, 19)
    enlarge(p, s, 5, 5, 2)
    for x0, y0, x1, y1 in ((190, 139, 217, 118), (0, 10, 12, 0)):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n):
            x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
            p.tint(x, y, {"#f0ede2": "#cfccc0", SLATE[2]: SLATE[1], WALL[2]: WALL[3], WALL[1]: WALL[3]})
    return boxed(p, 220, 142)


def mugshot():
    """The enlargement of whoever is chosen: 41x39 big pixels (3x3) starting at
    6,6. Heads are at big row 3. 3 frames: camera high, one foot lower, two feet
    lower. The slate for the name is 10,129 114x28."""
    out = []
    for low in range(3):
        s = chart(41, 39, 50 - low * FOOT, 65)
        for y in range(39):                           # flash bulb: a pale halo on the wall
            for x in range(41):
                if math.hypot((x - 20) / 15.5, (y - 19) / 19) < 1:
                    s.tint(x, y, {WALL[2]: WALL[3], WALL[0]: WALL[1], WALL[1]: WALL[2]})
        p = photo(134, 178, 5, 56)
        p.rect(4, 4, 126, 119, "#a7a49a")
        enlarge(p, s, 5, 5, 3)
        p.rect(7, 128, 120, 34, SHADE)                # the slate
        p.rect(6, 126, 120, 34, WOOD[4]), p.rect(6, 126, 120, 1, WOOD[5]), p.rect(6, 158, 120, 2, WOOD[2])
        p.rect(9, 129, 114, 28, SLATE[0]), p.rect(9, 129, 114, 1, LINE), p.rect(9, 129, 1, 28, LINE)
        for y in range(131, 156):
            for x in range(11, 122):
                if chance(x // 7, y, 63) > 0.86:
                    p.put(x, y, SLATE[1])              # wiped, not washed
        tape(Tape(p), 54, 0, 26, 8)
        out.append(boxed(p, 136, 180))
    return sheet(out)


class Tape:
    """tape() wants to know the material it is stuck to."""
    def __init__(self, p):
        self.p, self.ramp = p, SHEET

    def rect(self, *a):
        self.p.rect(*a)

    def put(self, *a):
        self.p.put(*a)


def lineup_note():
    """A strip torn off a yellow legal pad, for the question."""
    pad = ["#c9b25c", "#e0cb78", "#f0e09a", "#faf0bd"]
    p = Px(202, 34)
    for x in range(202):
        low = 31 + (chance(x // 4, 1, 66) > 0.5) + (chance(x, 2, 66) > 0.8)      # torn along the bottom
        p.rect(x, 0, 1, low, pad[2]), p.put(x, low - 1, pad[1])
    for y in (11, 23):
        p.rect(0, y, 202, 1, pad[1])
    p.rect(5, 0, 1, 31, RED[3]), p.rect(7, 0, 1, 31, RED[3])
    p.rect(0, 0, 202, 1, pad[3]), p.rect(0, 0, 1, 31, pad[3]), p.rect(201, 0, 1, 31, pad[1])
    for i in range(12):                               # a dog ear
        p.put(190 + i, 31 - i, pad[0])
    return boxed(p, 204, 36)


def marker_ring():
    """A red grease pencil circling a suspect. 4 frames: a quarter more each time."""
    out = []
    W, H = 52, 112
    for f in range(4):
        p = Px(W, H)
        end = (0.28, 0.58, 0.84, 1.09)[f]
        n = 520
        for i in range(int(n * end)):
            t = i / n
            a = math.radians(-70 + 360 * t)
            k = 1.0 - 0.045 * t + 0.02 * math.sin(a * 3)
            x, y = W / 2 + 23 * k * math.cos(a), H / 2 + 52 * k * math.sin(a)
            wide = 2 if chance(i // 9, 1, 71) > 0.25 else 1
            for dx in range(wide):
                for dy in range(2):
                    if chance(int(x) + dx, int(y) + dy, 72) > 0.07:
                        p.put(x + dx, y + dy, RED[3] if dy == 0 else RED[2])
        out.append(p)
    return sheet(out)


# --------------------------------------------------
# How to Play: the handbook
# --------------------------------------------------

BOOK_W, BOOK_H = 236, 180
PAGE_W, PAGE_H = 226, 170


def staples(p):
    for x in (52, 164):
        p.rect(x, 3, 13, 2, STEEL[2]), p.rect(x, 3, 13, 1, STEEL[3]), p.rect(x, 5, 13, 1, SHEET[0])
        p.put(x, 4, STEEL[0]), p.put(x + 12, 4, STEEL[0])


def handbook():
    """A stapled court handbook, open at some page. Text is written by the game;
    the rule under the title is at y = 31."""
    o = Px(BOOK_W, BOOK_H)
    cover = paper(PAGE_W + 2, PAGE_H + 1, [BLUE[0], BLUE[0], BLUE[1], BLUE[2]])
    o.blit(boxed(cover, BOOK_W, BOOK_H, 7, 7), 0, 0)
    for i in (3, 2, 1):                               # the pages still to come
        q = paper(PAGE_W, PAGE_H, SHEET)
        o.blit(boxed(q, BOOK_W, BOOK_H, 1 + i * 2, 1 + i * 2), 0, 0)
    p = paper(PAGE_W, PAGE_H)
    p.rect(11, 30, PAGE_W - 22, 1, INK), p.rect(11, 32, PAGE_W - 22, 1, SHEET[1])
    p.rect(0, 8, PAGE_W, 1, SHEET[1]), p.rect(0, 9, PAGE_W, 1, SHEET[3])      # creased where it folds over
    staples(p)
    fold(p, PAGE_W - 16, PAGE_H - 1, PAGE_W - 1, PAGE_H - 14)
    p.ramp = FOLDER
    ring(p, 24, PAGE_H - 6, 13, (10, 170))
    o.blit(boxed(p, BOOK_W, BOOK_H), 0, 0)
    return o


TURN_TOP = 64     # room above the book for the page as it flips over


def handbook_turn():
    """A page flipping up over the staples. 5 frames, each with 64 px of air above
    the book. Played backwards to turn back."""
    out = []
    dx, dy = math.sin(math.radians(9)), math.cos(math.radians(9))
    for f, left in enumerate((0.86, 0.62, 0.38, 0.17, 0.05)):
        p = Px(BOOK_W, BOOK_H + TURN_TOP)
        c = left * PAGE_H * dy + (PAGE_W * dx) * (0.5 + 0.35 * (1 - left))
        inside = lambda x, y: 0 <= x < PAGE_W and 0 <= y < PAGE_H
        for sy in range(-TURN_TOP, PAGE_H + 9):
            for sx in range(-2, PAGE_W + 9):
                s = sx * dx + sy * dy
                k = 2 * (c - s)
                bx, by = sx + k * dx, sy + k * dy         # what the folded part shows here
                px_, py = sx + 1, sy + 1 + TURN_TOP
                if s <= c and inside(bx, by):
                    d = c - s
                    edge = not (inside(bx - 1, by) and inside(bx + 1, by) and inside(bx, by - 1) and inside(bx, by + 1))
                    tone = LINE if edge or d < 1 else SHEET[3] if d < 6 else SHEET[1] if d < 14 else SHEET[2]
                    if tone == SHEET[2] and int(by) % 12 in (3, 4) and 14 < bx < PAGE_W - 20 and by > 36:
                        tone = SHEET[1]                      # print showing through from the other side
                    p.put(px_, py, tone)
                elif s <= c and inside(sx, sy):
                    tone = SHEET[2]
                    if sy > 38 and int(sy) % 12 < 6 and 12 < sx < PAGE_W - 30 and chance(sx // 3, sy // 12, 81) > 0.35 and int(sy) % 2 == 0:
                        tone = SHEET[0]                      # lines of print, a blur by now
                    p.put(px_, py, LINE if sx in (0, PAGE_W - 1) or sy in (0, PAGE_H - 1) else tone)
                elif inside(sx, sy) and s - c < 7:
                    p.put(px_, py, SHADE)                  # its shadow on the next page
        if left > 0.1:
            for x in (52, 164):
                p.rect(x + 1, 4 + TURN_TOP, 13, 2, STEEL[2]), p.rect(x + 1, 4 + TURN_TOP, 13, 1, STEEL[3])
        out.append(p)
    return sheet(out)


def handbook_tab(ramp):
    """An index tab on the edge of the handbook. Frames: normal, hovered, pressed."""
    out = []
    for f in range(3):
        p = Px(74, 24)
        r = ramp if f != 1 else [ramp[0], ramp[2], ramp[3], SHEET[2]]
        q = Px(74, 24)
        q.rect(0, 1, 72, 20, r[1])
        q.rect(0, 1, 72, 1, r[3]), q.rect(0, 2, 72, 1, r[2]), q.rect(0, 20, 72, 1, r[0]), q.rect(71, 2, 1, 19, r[0])
        q.put(71, 1, None), q.put(71, 20, None), q.put(70, 1, None), q.put(71, 2, None), q.put(70, 20, None), q.put(71, 19, None)
        q.outline(LINE)
        p.blit(q, 0, 0)
        out.append(p)
    return sheet(out)


def doodles():
    """Ink sketches for the handbook, 48x48 each: theatre masks, scales, gavel,
    magnifying glass, evidence card, witness, clock, open door."""
    A, B = INK, SHEET[0]
    out = []

    p = Px(48, 48)                                  # 0 masks: one laughs, one doesn't
    for cx, cy, mouth, wash in ((31, 28, -1, "#b9c6cc"), (17, 19, 1, "#ecd9a0")):
        p.poly([(cx - 12, cy - 12), (cx + 12, cy - 12), (cx + 11, cy + 4), (cx, cy + 16), (cx - 11, cy + 4)], A)
        p.poly([(cx - 10, cy - 10), (cx + 10, cy - 10), (cx + 9, cy + 3), (cx, cy + 13), (cx - 9, cy + 3)], wash)
        for s in (-1, 1):
            p.ellipse(cx + s * 5, cy - 3, 2.6, 2, A), p.line(cx + s * 3, cy - 7 - mouth, cx + s * 8, cy - 7 + mouth, A)
        for x in range(-5, 6):
            y = round(mouth * (4 - x * x / 6))
            p.rect(cx + x, cy + 4 + y // 2, 1, 2, A)
    out.append(p)

    p = Px(48, 48)                                  # 1 scales, tipped
    p.rect(23, 8, 3, 32, A), p.rect(15, 40, 19, 3, A), p.rect(18, 38, 13, 2, A), p.ellipse(24, 7, 3.2, 3.2, A)
    p.line(6, 10, 42, 16, A), p.line(6, 11, 42, 17, A)
    for x, y in ((7, 11), (41, 17)):
        p.line(x, y, x - 6, y + 13, A), p.line(x, y, x + 6, y + 13, A)
        p.poly([(x - 8, y + 13), (x + 8, y + 13), (x + 4, y + 18), (x - 4, y + 18)], A)
        p.rect(x - 5, y + 14, 11, 1, OCHRE[2])
    p.ellipse(41, 27, 3, 3, RED[2])
    out.append(p)

    p = Px(48, 48)                                  # 2 gavel
    def bar(a, b, r, c):
        p.capsule(a, b, r, r, (c[0], c[1], c[2]), A)
    bar((20, 26), (42, 42), 1.6, (WOOD[5], WOOD[4], WOOD[3]))
    bar((11, 25), (25, 9), 6.0, (WOOD[5], WOOD[4], WOOD[3]))
    p.line(12, 15, 21, 24, BRASS[3]), p.line(13, 14, 22, 23, BRASS[2])
    p.rect(4, 42, 22, 3, A)
    for x, y in ((4, 34), (2, 37), (27, 35), (30, 38)):
        p.rect(x, y, 3, 1, A)
    out.append(p)

    p = Px(48, 48)                                  # 3 magnifying glass over a fingerprint
    p.capsule((29, 29), (42, 42), 2.6, 3.2, (WOOD[4], WOOD[3], WOOD[2]), A)
    p.ellipse(19, 19, 16, 16, A), p.ellipse(19, 19, 13.4, 13.4, "#c4d6da")
    for r in (3, 6, 9):
        for a in range(200, 520, 4):
            if chance(a // 12, r, 91) > 0.15:
                p.put(round(19 + r * 0.8 * math.cos(math.radians(a))), round(20 + r * math.sin(math.radians(a))), A)
    p.line(9, 14, 13, 9, SHEET[3]), p.line(10, 15, 14, 10, SHEET[3])
    out.append(p)

    p = Px(48, 48)                                  # 4 two evidence cards
    for x, y, wash in ((20, 5, "#c9b48c"), (6, 9, SHEET[3])):
        p.rect(x, y, 24, 34, A), p.rect(x + 1, y + 1, 22, 32, wash)
    p.rect(9, 12, 18, 14, RED[1]), p.rect(9, 12, 18, 1, RED[3])
    p.rect(17, 15, 3, 2, SHEET[2]), p.rect(16, 17, 5, 7, SHEET[2]), p.rect(18, 13, 1, 2, SHEET[2])
    for y in (29, 32, 35, 38):
        p.rect(9, y, 18 if y != 38 else 10, 1, B)
    p.ellipse(33, 37, 6, 6, RED[2]), p.rows(30, 34, ["#....", ".#..#", "..##.", "..##.", ".#..#"], {"#": SHEET[3]})
    out.append(p)

    p = Px(48, 48)                                  # 5 a witness who has just remembered something
    p.rect(4, 30, 28, 14, A), p.rect(5, 31, 26, 12, WOOD[4])
    for x in range(8, 30, 5):
        p.rect(x, 33, 2, 9, WOOD[2])
    p.rect(2, 28, 32, 3, A), p.rect(3, 29, 30, 1, WOOD[5])
    p.poly([(9, 28), (11, 21), (25, 21), (27, 28)], A), p.poly([(11, 28), (12, 22), (24, 22), (25, 28)], BLUE[2])
    p.ellipse(18, 14, 6.4, 7, A), p.ellipse(18, 14, 5, 5.6, "#e6bc94"), p.rect(12, 8, 13, 3, A)
    p.put(16, 14, A), p.put(20, 14, A), p.rect(17, 17, 3, 1, A)
    p.ellipse(38, 11, 9, 7, A), p.ellipse(38, 11, 7.6, 5.6, SHEET[3]), p.line(30, 17, 27, 19, A), p.line(31, 17, 28, 19, A)
    for x in (34, 38, 42):
        p.rect(x, 11, 2, 2, A)
    out.append(p)

    p = Px(48, 48)                                  # 6 a clock: where were you at ten past ten?
    p.ellipse(24, 24, 20, 20, A), p.ellipse(24, 24, 17.6, 17.6, SHEET[3])
    for i in range(12):
        q = rot((24, 9), (24, 24), i * 30)
        p.rect(round(q[0]) - (i % 3 == 0), round(q[1]) - (i % 3 == 0), 2 if i % 3 == 0 else 1, 2 if i % 3 == 0 else 1, A)
    p.line(24, 24, 16, 19, A), p.line(24, 25, 16, 20, A), p.line(24, 24, 33, 13, RED[2]), p.line(25, 24, 34, 13, RED[2])
    p.ellipse(24, 24, 2, 2, A)
    out.append(p)

    p = Px(48, 48)                                  # 7 the way out, standing open
    p.rect(8, 3, 30, 42, A), p.rect(11, 6, 24, 39, "#ecd9a0")
    p.poly([(11, 6), (24, 11), (24, 48), (11, 45)], A), p.poly([(12, 8), (22, 12), (22, 46), (12, 43)], WOOD[4])
    p.rect(19, 28, 2, 3, BRASS[4])
    p.rect(2, 45, 44, 1, A)
    for i, (x, y) in enumerate(((29, 40), (33, 37), (38, 41), (42, 38))):
        p.rect(x, y, 3, 2, A)
    out.append(p)
    return sheet(out)


# --------------------------------------------------
# Settings
# --------------------------------------------------

def settings_sheet():
    """The form for the courtroom's sound and sight. Rule under the title at y = 28."""
    W, H = 232, 148
    o = Px(W, H)
    o.blit(boxed(paper(W - 8, H - 7, ["#a48a50", "#cdb47a", "#e6d3a0", "#f2e6c0"]), W, H, 5, 4), 0, 0)
    p = paper(W - 5, H - 5)
    holes(p, (12, W - 18))
    p.rect(10, 27, W - 25, 1, INK), p.rect(10, 29, W - 25, 1, SHEET[1])
    fold(p, W - 6, 60, W - 22, 74)
    fold(p, 0, H - 30, 20, H - 6)
    p.ramp = FOLDER
    ring(p, W - 14, H - 14, 15, (300, 420))
    o.blit(boxed(p, W, H), 0, 0)
    return o


def settings_slip():
    """The fine print, pulled out from under the form."""
    W, H = 206, 46
    p = paper(W - 2, H - 2, ["#8c6e74", "#c39a9a", "#e4c4bc", "#f0d8d0"])
    for x in range(4, W - 4, 4):
        p.put(x, H - 6, "#c39a9a")
    return boxed(p, W, H)


def slider_beam():
    """The beam of a balance. Notches every 10 px from x = 8 to x = 108: one
    pixel of travel per percent."""
    p = Px(117, 18)
    for i in range(11):
        long = i % 5 == 0
        p.rect(8 + i * 10, 14, 1, 4 if long else 2, INK)
    p.rect(3, 7, 111, 4, BRASS[2]), p.rect(3, 7, 111, 1, BRASS[4]), p.rect(3, 10, 111, 1, BRASS[1])
    for i in range(11):
        p.rect(8 + i * 10, 8, 1, 3, BRASS[0])
    for x in (1, 112):
        p.rect(x, 5, 4, 8, BRASS[2]), p.rect(x, 5, 4, 1, BRASS[4]), p.rect(x, 12, 4, 1, BRASS[1]), p.rect(x + 3, 6, 1, 7, BRASS[1])
    p.outline(LINE)
    for x in range(8, 109, 10):
        p.put(x, 13, INK)
    return p


def slider_weight():
    """The weight that slides on it. Frames: normal, hovered, held."""
    out = []
    for f in range(3):
        p = Px(17, 20)
        r = ([SLATE[0], SLATE[1], SLATE[2], SLATE[3]], [SLATE[0], SLATE[2], SLATE[3], "#b0b0bc"], [SLATE[0], SLATE[1], SLATE[2], SLATE[3]])[f]
        y = 1 if f == 2 else 0
        p.poly([(4, 3 + y), (13, 3 + y), (15, 9 + y), (15, 16 + y), (2, 16 + y), (2, 9 + y)], r[1])
        p.rect(4, 3 + y, 9, 1, r[3]), p.rect(3, 5 + y, 1, 9, r[2]), p.rect(2, 9 + y, 1, 6, r[2])
        p.rect(13, 6 + y, 2, 10, r[0]), p.rect(2, 15 + y, 13, 1, r[0])
        p.rect(6, 1 + y, 5, 2, BRASS[2]), p.rect(6, 1 + y, 5, 1, BRASS[4])
        p.rect(8, 6 + y, 1, 8, RED[3] if f != 2 else SHEET[3])          # reads the value on this line
        p.outline(LINE)
        out.append(p)
    return sheet(out)


# --------------------------------------------------

def everything():
    yield "nameplate_back", nameplate_back()
    yield "small_tag", small_tag()
    yield "checkbox", checkbox()
    yield from docket_files()
    yield "docket_sheet", docket_sheet()
    yield "docket_row", docket_row()
    yield "docket_empty", docket_empty()
    yield "docket_closed", docket_closed()
    yield "lock", lock()
    yield "ink_admitted", ink(["ADMITTED"], 11)
    yield "ink_filed", ink(["FILED"], 12)
    yield "ink_booked", ink(["BOOKED"], 13)
    yield "ink_denied", ink(["DENIED"], 14)
    yield "ink_full", ink(["FULL"], 15)
    yield "ink_lost", ink(["NO SUCH", "CASE"], 16)
    yield "ink_session", ink(["IN SESSION"], 17)
    yield "lineup", lineup()
    yield "mugshot", mugshot()
    yield "lineup_note", lineup_note()
    yield "marker_ring", marker_ring()
    yield "handbook", handbook()
    yield "handbook_turn", handbook_turn()
    yield "handbook_tab_trial", handbook_tab(OCHRE)
    yield "handbook_tab_judge", handbook_tab(BLUE)
    yield "handbook_tab_prosecutor", handbook_tab(RED)
    yield "handbook_tab_defendant", handbook_tab(GREEN)
    yield "handbook_doodles", doodles()
    yield "settings_sheet", settings_sheet()
    yield "settings_slip", settings_slip()
    yield "slider_beam", slider_beam()
    yield "slider_weight", slider_weight()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, art in everything():
        art.image().save(os.path.join(OUT, name + ".png"))
        print(f"{name}.png  {art.w}x{art.h}")
