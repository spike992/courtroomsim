"""Draws the art of the lobby and the role reveal into courtroomsim/assets/menu/.

    pip install pillow
    python make_lobby_art.py                 # writes the PNGs
    python make_lobby_art.py some/folder     # writes them somewhere else

Same palette and rules as make_menu_art.py: no randomness, all of it temporary,
see courtroomsim/assets/menu/README.txt.
"""
import math
import os

from make_desk_art import SHADE, WALL, Tape, boxed, enlarge, fold, photo
from make_menu_art import (BLUE, BRASS, FOLDER, GREEN, INK, KRAFT, LINE, OUT, RED, SHEET, SLATE, WOOD,
                           paper, tape)
from px import Px, chance, sheet

NIGHT = "#120b10"


def mix(a, b, k):
    """Colour a moved towards b (k = 0..1): only for whole objects standing in the dark."""
    f = lambda c, i: int(c.lstrip("#")[i:i + 2], 16)
    return "#" + "".join(f"{round(f(a, i) + (f(b, i) - f(a, i)) * k):02x}" for i in (0, 2, 4))


def shaded(p, k, keep=()):
    """The same picture with the lights down."""
    o = Px(p.w, p.h)
    for y in range(p.h):
        for x in range(p.w):
            c = p.d[y][x]
            o.d[y][x] = c if c is None or c in keep or len(c) > 7 else mix(c, NIGHT, k)
    return o


def grain(p, x0, y0, w, h, base, dark, salt):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if p.at(x, y) == base and chance(x // 9, y, salt) > 0.76:
                p.put(x, y, dark)


# --------------------------------------------------
# emblems: scales, magnifying glass, handcuffs
# --------------------------------------------------

EMBLEM = {
    "judge": ["......#......", ".#####.#####.", "..#...#...#..", ".#.#..#..#.#.", ".#.#..#..#.#.", "#...#.#.#...#",
              "#####.#.#####", ".###..#..###.", "......#......", "......#......", "....#####....", "...#######..."],
    "prosecutor": ["...####......", "..#....#.....", ".#..##..#....", ".#.#....#....", ".#.#....#....", ".#......#....",
                   "..#....#.....", "...######....", ".......###...", "........###..", ".........###.", "..........##."],
    "defendant": [".............", "....##.##....", "...#..#..#...", "..##.....##..", ".####...####.", "##..##.##..##",
                  "#....#.#....#", "#....#.#....#", "##..##.##..##", ".####...####.", ".............", "............."],
}


# --------------------------------------------------
# the three seats
# --------------------------------------------------

FLOOR = 80            # the row the character stands on


def chair(p, r):
    """A high-backed chair, 44 wide, seen from the front."""
    x0, y0 = 28, 30
    def wood(x, y, w, h):
        p.rect(x, y, w, h, WOOD[3]), p.rect(x, y, w, 1, WOOD[5]), p.rect(x, y, 1, h, WOOD[4]), p.rect(x + w - 1, y, 1, h, WOOD[1])
    # back: two posts with brass knobs, a curved top rail
    wood(x0 + 3, y0 + 3, 5, 47), wood(x0 + 36, y0 + 3, 5, 47)
    for x in (x0 + 5, x0 + 38):
        p.ellipse(x, y0 + 1, 2.6, 2.6, BRASS[1]), p.ellipse(x - 0.4, y0 + 0.6, 1.7, 1.7, BRASS[3]), p.put(x - 1, y0, BRASS[4])
    for x in range(x0 + 8, x0 + 36):
        up = round(4 * math.cos((x - (x0 + 21.5)) / 14 * 1.5))
        p.rect(x, y0 + 5 - up, 1, 5, WOOD[3]), p.put(x, y0 + 5 - up, WOOD[5]), p.put(x, y0 + 9 - up, WOOD[1])
    # leather with brass studs and buttons
    for x in range(x0 + 8, x0 + 36):
        up = round(4 * math.cos((x - (x0 + 21.5)) / 14 * 1.5))
        p.rect(x, y0 + 10 - up, 1, 24 + up, r[1])
    for y in range(y0 + 11, y0 + 34):
        p.put(x0 + 8, y, r[2]), p.put(x0 + 35, y, r[0])
    for i, y in enumerate(range(y0 + 13, y0 + 33, 6)):
        for x in range(x0 + 13 + (i % 2) * 5, x0 + 34, 10):
            p.put(x, y, r[0]), p.put(x - 1, y - 1, r[2]), p.put(x + 1, y + 1, r[0]), p.put(x - 1, y + 1, r[0]), p.put(x + 1, y - 1, r[2])
    for x in range(x0 + 10, x0 + 35, 4):
        p.put(x, y0 + 33, BRASS[3])
    # arms, cushion, front board, legs
    for x in (x0 - 3, x0 + 37):
        wood(x, y0 + 26, 10, 4), wood(x + 3, y0 + 30, 4, 20)
    p.rect(x0 + 5, y0 + 34, 34, 6, r[2]), p.rect(x0 + 5, y0 + 34, 34, 1, r[3]), p.rect(x0 + 5, y0 + 39, 34, 1, r[0])
    p.rect(x0 + 7, y0 + 40, 30, 4, WOOD[2]), p.rect(x0 + 7, y0 + 40, 30, 1, WOOD[4])
    wood(x0 + 6, y0 + 44, 5, 6), wood(x0 + 33, y0 + 44, 5, 6)


def banner(p, r, emblem):
    """The cloth behind the chair, hung from a brass rod. The role goes on it at y = 5."""
    x0, x1 = 9, 91
    for x in range(x0, x1):
        fold_ = (x - x0) % 14
        tone = r[2] if fold_ in (3, 4, 5) else r[0] if fold_ in (11, 12) else r[1]
        low = 72 - (2 if fold_ in (11, 12) else 0)
        p.rect(x, 5, 1, low - 5, tone)
        p.rect(x, low, 1, 2, BRASS[2] if x % 2 else BRASS[1])                       # fringe
    p.rect(x0, 5, x1 - x0, 1, r[0])
    p.rect(x0 + 1, 6, x1 - x0 - 2, 13, r[0])                                         # a dark strip for the name
    p.rect(x0 + 1, 19, x1 - x0 - 2, 1, BRASS[2])
    for x in (x0 + 1, x1 - 2):
        p.rect(x, 6, 1, 66, BRASS[2])
    p.rect(x0 + 1, 69, x1 - x0 - 2, 1, BRASS[2])
    for x in (12, 75):                                                               # embroidered on both sides
        p.rows(x + 1, 39, EMBLEM[emblem], {"#": r[0]})
        p.rows(x, 38, EMBLEM[emblem], {"#": BRASS[3]})
    p.rect(5, 2, 90, 3, BRASS[2]), p.rect(5, 2, 90, 1, BRASS[4]), p.rect(5, 4, 90, 1, BRASS[1])
    for x in (4, 95):
        p.ellipse(x, 3, 2.8, 2.8, BRASS[1]), p.ellipse(x - 0.4, 2.6, 1.9, 1.9, BRASS[3]), p.put(x - 1, 2, BRASS[4])


def platform(p, h, step):
    """What the chair stands on: a wooden box with room for a nameplate of 84x24."""
    y = FLOOR
    p.rect(3, y, 94, h - y, WOOD[3])
    p.rect(1, y - 1, 98, 1, WOOD[5]), p.rect(1, y, 98, 1, WOOD[4]), p.rect(1, y + 1, 98, 1, WOOD[2])
    p.rect(3, y + 2, 94, 1, WOOD[0])
    grain(p, 3, y + 3, 94, h - y - 4, WOOD[3], WOOD[2], 101)
    p.rect(3, y + 3, 1, h - y - 3, WOOD[4]), p.rect(96, y + 3, 1, h - y - 3, WOOD[1])
    for x in (10, 89):                                                               # holes where the nameplate goes
        for yy in (y + 6, y + 22):
            p.put(x, yy, LINE), p.put(x, yy + 1, WOOD[4])
    if step:                                                                         # the judge sits one step higher
        yy = h - step
        p.rect(0, yy, 100, step, WOOD[2]), p.rect(0, yy, 100, 1, WOOD[5]), p.rect(0, yy + 1, 100, 1, WOOD[4])
        p.rect(0, yy + 2, 100, 1, WOOD[1])
        grain(p, 0, yy + 3, 100, step - 3, WOOD[2], WOOD[1], 102)
    p.rect(0 if step else 3, h - 1, 100 if step else 94, 1, WOOD[0])


def seat(r, emblem, step=0):
    """One seat. Frames: empty (nobody there, lights off), taken, ready (lamp on)."""
    h = 108 + step
    out = []
    for f in range(3):
        p = Px(100, h)
        banner(p, r, emblem)
        chair(p, r)
        if f == 2:                                                                   # light of the lamp above
            for y in range(22, FLOOR - 1):
                for x in range(9, 91):
                    if abs(x - 49.5) < 15 + (y - 22) * 0.42:
                        for ramp in (r, WOOD):
                            c = p.at(x, y)
                            if c in ramp[:-1]:
                                p.put(x, y, ramp[ramp.index(c) + 1])
                                break
        platform(p, h, step)
        p.outline(LINE)
        out.append(shaded(p, 0.55) if f == 0 else p)
    return sheet(out)


def seat_lamp():
    """The sign over a seat, READY in lights. Frames: off, lit."""
    out = []
    for lit in (0, 1):
        p = Px(52, 20)
        for x in (12, 39):
            p.rect(x, 0, 1, 4, BRASS[1])
        if lit:                                                                      # glow
            for y in range(20):
                for x in range(52):
                    d = math.hypot(max(0, 6 - x, x - 45), max(0, 5 - y, y - 15))
                    if d <= 5 and p.at(x, y) is None:
                        p.put(x, y, "#ffdf7a38" if d > 2.5 else "#ffdf7a70")
        p.rect(4, 3, 44, 14, LINE), p.rect(5, 4, 42, 12, BRASS[1]), p.rect(5, 4, 42, 1, BRASS[3])
        p.rect(6, 5, 40, 10, "#ffd75e" if lit else "#211a1c")
        if lit:
            p.rect(7, 6, 38, 2, "#fff0b0"), p.rect(6, 14, 40, 1, "#e8a83c")
        p.text(9, 6, "READY", "#5a1c10" if lit else "#30272a")
        out.append(p)
    return sheet(out)


def seat_plate():
    """Brass nameplate, screwed on when somebody sits down."""
    p = Px(84, 24)
    p.rect(1, 1, 82, 22, BRASS[2])
    p.rect(1, 1, 82, 1, BRASS[4]), p.rect(1, 1, 1, 22, BRASS[3]), p.rect(1, 22, 82, 1, BRASS[1]), p.rect(82, 2, 1, 21, BRASS[1])
    p.rect(3, 3, 78, 18, BRASS[3]), p.rect(3, 3, 78, 1, BRASS[1]), p.rect(3, 3, 1, 18, BRASS[1])
    p.rect(3, 20, 78, 1, BRASS[4])
    for i in range(17):                                                              # polished in a hurry
        p.tint(54 + i, 19 - i, {BRASS[3]: BRASS[4]}), p.tint(55 + i, 19 - i, {BRASS[3]: BRASS[4]})
        p.tint(60 + i, 19 - i, {BRASS[3]: BRASS[4]})
    for x in (2, 81):
        for y in (2, 21):
            p.put(x, y, BRASS[0])
    p.frame(0, 0, 84, 24, LINE)
    for c in ((0, 0), (83, 0), (0, 23), (83, 23)):
        p.put(c[0], c[1], None)
    return p


def seat_tag():
    """A paper card standing on the platform, for "Host" and "You"."""
    p = Px(30, 15)
    p.rect(1, 1, 28, 13, SHEET[2]), p.rect(1, 1, 28, 1, SHEET[3]), p.rect(1, 13, 28, 1, SHEET[1])
    p.put(1, 1, None), p.put(28, 1, None)
    p.outline(LINE)
    return p


# --------------------------------------------------
# the hallway: players without a seat
# --------------------------------------------------

def hall_door():
    """The door to the courtroom. Frames: closed, ajar, open. People stand in the
    opening: 44x64 from 9,10."""
    out = []
    W, H = 62, 76
    for f in range(3):
        p = Px(W, H)
        p.rect(1, 3, 60, 72, WOOD[2])                                                # frame with a little roof
        p.rect(0, 0, 62, 4, WOOD[3]), p.rect(0, 0, 62, 1, WOOD[5]), p.rect(0, 1, 62, 1, WOOD[4]), p.rect(0, 4, 62, 1, WOOD[0])
        p.rect(1, 5, 1, 70, WOOD[4]), p.rect(60, 5, 1, 70, WOOD[1])
        grain(p, 2, 5, 58, 70, WOOD[2], WOOD[1], 111)
        x0, y0, w, h = 9, 10, 44, 64
        p.rect(x0 - 1, y0 - 1, w + 2, h + 2, LINE)
        # the corridor: lamplight, a far wall, a runner on the floor
        p.rect(x0, y0, w, h, "#b98a4c")
        p.rect(x0, y0, w, 6, "#8c6236")
        for y in range(y0 + 6, y0 + h):
            for x in range(x0, x0 + w):
                if math.hypot((x - 31) / 20, (y - 32) / 27) < 1:
                    p.put(x, y, "#e2b66c")
        p.poly([(x0, y0 + h), (x0, y0 + h - 10), (x0 + 8, y0 + h - 18), (x0 + w - 8, y0 + h - 18), (x0 + w, y0 + h - 10), (x0 + w, y0 + h)], WOOD[2])
        p.poly([(x0 + 8, y0 + h), (x0 + 15, y0 + h - 18), (x0 + w - 15, y0 + h - 18), (x0 + w - 8, y0 + h)], RED[1])
        p.rect(x0 + 8, y0 + h - 19, w - 16, 1, WOOD[1])
        leaf = (22, 13, 4)[f]                                                        # width of each door leaf
        for side in (0, 1):
            lx = x0 if side == 0 else x0 + w - leaf
            p.rect(lx, y0, leaf, h, WOOD[3 if f < 2 else 1])
            p.rect(lx, y0, leaf, 1, WOOD[1]), p.rect(lx, y0, 1, h, WOOD[4] if f < 2 else WOOD[2]), p.rect(lx + leaf - 1, y0, 1, h, WOOD[1])
            if f < 2:
                grain(p, lx + 1, y0 + 1, leaf - 2, h - 2, WOOD[3], WOOD[2], 112 + side)
                m = 4 if f == 0 else 3
                for yy, hh in ((y0 + 5, 20), (y0 + 36, 23)):                         # sunk panels
                    p.rect(lx + m, yy, leaf - m * 2, hh, WOOD[2]), p.rect(lx + m, yy, leaf - m * 2, 1, WOOD[0])
                    p.rect(lx + m, yy, 1, hh, WOOD[0]), p.rect(lx + m, yy + hh - 1, leaf - m * 2, 1, WOOD[4])
                kx = lx + leaf - 4 if side == 0 else lx + 2
                p.rect(kx, y0 + 27, 2, 6, BRASS[2]), p.put(kx, y0 + 27, BRASS[4]), p.put(kx + 1, y0 + 32, BRASS[1])
            p.rect(lx + (leaf if side == 0 else -1), y0, 1, h, LINE)
        p.outline(LINE)
        out.append(p)
    return sheet(out)


def hall_board():
    """Chalkboard above the door with who is still out there: three lines."""
    p = Px(62, 38)
    p.rect(1, 1, 60, 36, WOOD[3]), p.rect(1, 1, 60, 1, WOOD[5]), p.rect(1, 1, 1, 36, WOOD[4]), p.rect(1, 36, 60, 1, WOOD[1]), p.rect(60, 2, 1, 35, WOOD[1])
    p.rect(3, 3, 56, 32, SLATE[0]), p.rect(3, 3, 56, 1, LINE), p.rect(3, 3, 1, 32, LINE)
    for y in range(5, 34):
        for x in range(5, 58):
            if chance(x // 6, y, 121) > 0.88:
                p.put(x, y, SLATE[1])
    p.rect(40, 35, 9, 1, SHEET[2])                                                   # chalk on the ledge
    p.outline(LINE)
    return p


# --------------------------------------------------
# signs and papers
# --------------------------------------------------

def room_sign():
    """The name of the room in gold on green leather, hanging from two chains."""
    p = Px(120, 28)
    p.rect(1, 1, 118, 26, WOOD[3]), p.rect(1, 1, 118, 1, WOOD[5]), p.rect(1, 2, 118, 1, WOOD[4]), p.rect(1, 25, 118, 2, WOOD[1])
    p.rect(1, 1, 1, 26, WOOD[4])
    grain(p, 2, 3, 116, 22, WOOD[3], WOOD[2], 131)
    p.rect(3, 3, 114, 22, GREEN[1]), p.rect(3, 3, 114, 1, LINE), p.rect(3, 3, 1, 22, LINE), p.rect(5, 5, 110, 1, GREEN[0])
    p.frame(4, 4, 112, 20, BRASS[1])
    for x in range(6, 114):
        for y in (4, 23):
            if chance(x // 3, y, 132) > 0.75:
                p.put(x, y, GREEN[0])
    for x in (9, 108):
        p.rect(x, 1, 3, 3, BRASS[2]), p.put(x, 1, BRASS[4])
    p.outline(LINE)
    return p


def id_slip():
    """A slip of paper with a printed box for each letter of the room code, and room for two buttons."""
    W, H = 250, 30
    p = Px(W - 2, H - 2)
    for x in range(W - 2):                                                           # torn off along the right edge
        p.rect(x, 0, 1, H - 2, SHEET[2])
    p.rect(0, 0, W - 2, 1, SHEET[3]), p.rect(0, 0, 1, H - 2, SHEET[3]), p.rect(0, H - 3, W - 2, 1, SHEET[1])
    for y in range(H - 2):
        for x in range(W - 3 - (chance(1, y // 2, 141) > 0.5), W - 2):
            p.put(x, y, None)
    p.rect(3, 3, 2, H - 8, BLUE[2]), p.rect(6, 3, 1, H - 8, BLUE[2])
    p.rect(8, 3, 101, 23, BLUE[2])
    for i in range(5):
        p.rect(9 + i * 20, 4, 19, 21, SHEET[3])
    return boxed(p, W, H)


def order_sheet():
    """What the host decides: the case, voice chat and when to start."""
    W, H = 210, 64
    o = Px(W, H)
    o.blit(boxed(paper(W - 6, H - 5, [BLUE[0], BLUE[1], BLUE[3], "#a8c2d2"]), W, H, 5, 4), 0, 0)
    p = paper(W - 5, H - 4)
    p.rect(8, 45, W - 21, 1, SHEET[1])
    p.rect(3, 4, 1, H - 13, SHEET[1])
    fold(p, W - 6, 34, W - 20, 48)
    o.blit(boxed(p, W, H), 0, 0)
    return o


def case_line():
    """The line on the host's sheet that opens the list of cases. The arrow says
    there's more. Frames: normal, hovered, pressed."""
    out = []
    for f in range(3):
        p = Px(190, 16)
        if f:
            p.rect(0, 1, 190, 13, "#f3e6a4" if f == 1 else "#ecd672")
        p.rect(0, 14, 190, 1, BLUE[1] if f else INK)
        tone = BLUE[1] if f else INK
        for i in range(4):
            p.rect(178 + i, 5 + i + (f == 2), 8 - i * 2, 1, tone)
        out.append(p)
    return sheet(out)


def case_row():
    """One case on the list. Frames: normal, hovered, chosen."""
    out = []
    for f in range(3):
        p = Px(178, 18)
        if f:
            tone = ("#f3e6a4", "#ecd672")[f - 1]
            for x in range(1, 176):
                top = 1 + (chance(x // 23, 1, 151) > 0.5)
                p.rect(x, top, 1, 15 + (chance(x // 31, 2, 151) > 0.5) - top, tone)
        for x in range(0, 178, 3):
            p.put(x, 17, SHEET[0]), p.put(x + 1, 17, SHEET[0])
        if f == 2:
            p.rect(0, 1, 2, 15, RED[2]), p.rect(0, 1, 4, 2, RED[2]), p.rect(0, 14, 4, 2, RED[2])
        out.append(p)
    return sheet(out)


# --------------------------------------------------
# the role reveal
# --------------------------------------------------

ENV_W, ENV_H, FLAP_H = 268, 112, 62
MANILA = ["#7e5f3c", "#b08f5c", "#d0b07a", "#e0c690", "#efdcae"]


def envelope_back():
    """The inside of the envelope, behind the letter."""
    p = Px(ENV_W, ENV_H)
    p.rect(1, 1, ENV_W - 2, ENV_H - 2, MANILA[1])
    for y in range(3, ENV_H - 3, 4):                                                 # printed lining
        for x in range(3 + (y // 4 % 2) * 4, ENV_W - 3, 8):
            p.rect(x, y, 2, 1, MANILA[0])
    p.rect(1, 1, ENV_W - 2, 3, MANILA[0])
    p.outline(LINE)
    return p


def envelope_front():
    """The pocket in front of the letter: side and bottom flaps, glued."""
    W, H = ENV_W, ENV_H
    p = Px(W, H)
    dip = lambda x: 1 + round(46 * (1 - abs(x - W / 2 + 0.5) / (W / 2 - 1)))         # the V where the flap tucks in
    for x in range(1, W - 1):
        p.rect(x, dip(x), 1, H - 1 - dip(x), MANILA[3])
        p.put(x, dip(x), MANILA[4])
    for x in range(1, W - 1):                                                        # bottom flap lies over the sides
        y = H - 2 - round(62 * (1 - abs(x - W / 2 + 0.5) / (W / 2 - 1)))
        if y > dip(x) + 3:
            p.put(x, y, MANILA[1]), p.put(x, y + 1, MANILA[4]), p.put(x, y - 1, MANILA[2])
    for y in range(4, H - 3):
        for x in range(3, W - 3):
            if p.at(x, y) == MANILA[3] and chance(x, y, 161) > 0.988:
                p.put(x, y, MANILA[2])
    p.rect(1, H - 3, W - 2, 2, MANILA[1]), p.rect(1, 4, 1, H - 7, MANILA[4]), p.rect(W - 2, 4, 1, H - 6, MANILA[1])
    p.outline(LINE)
    return p


def envelope_flap():
    """The flap, folding from closed to wide open around the envelope's top edge,
    which is row 62. Frames: closed, lifting, edge-on, going up, open."""
    out = []
    W, H = ENV_W, FLAP_H * 2 + 2
    for k in (1.0, 0.55, 0.0, -0.6, -1.0):
        p = Px(W, H)
        long = round(FLAP_H * abs(k))
        if long < 2:
            p.rect(1, FLAP_H - 2, W - 2, 4, MANILA[4]), p.rect(1, FLAP_H + 1, W - 2, 1, MANILA[2])
        for x in range(1, W - 1):
            t = 1 - abs(x - W / 2 + 0.5) / (W / 2 - 1)
            tip = round(min(1.0, t * 1.12) * long)                                   # a blunt tip
            if tip < 1:
                continue
            if k > 0:                                                                # outside, lit
                p.rect(x, FLAP_H, 1, tip, MANILA[3] if k == 1.0 else MANILA[4])
                p.put(x, FLAP_H + tip - 1, MANILA[1]), p.put(x, FLAP_H + tip - 2, MANILA[2])
                p.put(x, FLAP_H, MANILA[4])
            else:                                                                    # inside, with the lining and the glue
                p.rect(x, FLAP_H - tip, 1, tip, MANILA[2])
                p.put(x, FLAP_H - tip, MANILA[4])
                for y in range(FLAP_H - tip + 7, FLAP_H):
                    p.put(x, y, MANILA[0] if y % 4 == 3 and (x + (y // 4 % 2) * 4) % 8 in (3, 4) else MANILA[1])
        p.outline(LINE)
        if k > 0:                                                                    # its shadow on the pocket
            for x in range(4, W):
                for y in range(H - 1, 2, -1):
                    if p.at(x, y) is None and p.at(x - 2, y - 3) is not None and y > FLAP_H + 2 and p.at(x - 2, y - 3) != SHADE:
                        p.put(x, y, SHADE)
        out.append(p)
    return sheet(out)


GOLD_WAX = [BRASS[0], "#9c6c22", "#cf9430", "#ecc05c", "#fbe6a0"]


def wax_seal():
    """The seal on the envelope. Frames: whole, cracked, left half, right half."""
    base = Px(48, 46)
    for c, d in ((GOLD_WAX[1], 0), (GOLD_WAX[2], -1)):
        base.ellipse(24 + d, 23 + d, 19 + d, 18 + d, c)
        for a, r in ((20, 5), (95, 4), (150, 6), (215, 4.5), (290, 5.5), (335, 4)):
            base.ellipse(24 + d + 16 * math.cos(math.radians(a)), 23 + d + 15 * math.sin(math.radians(a)), r + d, r + d, c)
    base.ellipse(24, 23, 14, 13.4, GOLD_WAX[1]), base.ellipse(24.7, 23.7, 13.3, 12.7, GOLD_WAX[2])
    icon = EMBLEM["judge"]
    base.rows(18 + 1, 17 + 1, icon, {"#": GOLD_WAX[3]}), base.rows(18, 17, icon, {"#": GOLD_WAX[0]})
    for a in range(195, 290, 5):
        base.put(round(23 + 17 * math.cos(math.radians(a))), round(22 + 16 * math.sin(math.radians(a))), GOLD_WAX[4] if a < 265 else GOLD_WAX[3])
    crack = lambda y: 24 + (0, 2, 3, 1, -1, -3, -1, 1)[y // 3 % 8]
    out = []
    for f in range(4):
        p = Px(48, 46)
        for y in range(46):
            for x in range(48):
                c = base.at(x, y)
                if c is None or (f == 2 and x > crack(y)) or (f == 3 and x < crack(y)):
                    continue
                p.put(x, y, c)
        p.outline(LINE)
        if f == 1:
            for y in range(4, 43):
                p.put(crack(y), y, LINE), p.tint(crack(y) + 1, y, {GOLD_WAX[2]: GOLD_WAX[4], GOLD_WAX[1]: GOLD_WAX[3]})
            for x0, y0, x1, y1 in ((25, 15, 33, 11), (22, 27, 13, 31), (25, 33, 31, 37)):
                p.line(x0, y0, x1, y1, GOLD_WAX[0])
        out.append(p)
    return sheet(out)


PHOTO = (12, 40, 60, 100)      # where the photo lies on the letter


def letter():
    """The court's letter. Header at 62,9 and 62,20 (typed by the game), rule at
    y = 34, a photo on the left: its picture is 25x43 pixels of 2x2 from 17,45."""
    W, H = 252, 152
    p = paper(W - 2, H - 2)
    for y in range(3, H - 6):                                                        # laid paper: faint lines
        if y % 7 == 0:
            for x in range(3, W - 5):
                if chance(x // 5, y, 171) > 0.4:
                    p.tint(x, y, {SHEET[2]: "#ece6d4"})
    p.rect(8, 33, W - 18, 1, INK), p.rect(8, 35, W - 18, 1, SHEET[1])
    # the court's crest in the corner
    p.ellipse(41, 17, 14, 13, SHEET[1]), p.ellipse(41, 17, 12.6, 11.6, SHEET[2])
    p.rows(35, 11, EMBLEM["judge"], {"#": SHEET[0]})
    fold(p, 0, H // 2 + 8, W - 3, H // 2 + 4)
    x0, y0, w, h = PHOTO
    p.rect(x0 + 3, y0 + 4, w, h, SHADE)
    f = photo(w, h, 5, 9)
    s = Px(25, 43)                                                                   # a plain wall, lit by the flash
    s.rect(0, 0, 25, 43, WALL[2])
    for y in range(43):
        for x in range(25):
            if math.hypot((x - 12) / 11, (y - 18) / 19) < 1:
                s.put(x, y, WALL[3])
            elif chance(x // 5, y // 3, 172) > 0.9:
                s.put(x, y, WALL[1])
    enlarge(f, s, 5, 5, 2)
    p.blit(boxed(f, w + 2, h + 2), x0 - 1, y0 - 1)
    t = Tape(p)
    tape(t, x0 + 19, y0 - 4, 22, 8)
    return boxed(p, W, H)


def role_seal():
    """The court's ribbon and seal on the letter, one colour per role.
    Frames: judge, prosecutor, defendant."""
    out = []
    for r, emblem in ((BLUE, "judge"), (RED, "prosecutor"), (GREEN, "defendant")):
        p = Px(46, 58)
        for x0, lean in ((11, -1), (25, 1)):                                         # two ribbon ends
            for y in range(30, 57):
                x = x0 + round(lean * (y - 30) * 0.18)
                for i in range(10):
                    if y >= 52 and abs(i - 4.5) < (y - 51):
                        continue
                    p.put(x + i, y, r[2] if i in (1, 2) else r[0] if i > 7 else r[1])
        for a in range(0, 360, 15):                                                  # pleated rosette
            x, y = 23 + 18.5 * math.cos(math.radians(a)), 21 + 18.5 * math.sin(math.radians(a))
            p.ellipse(x, y, 3.2, 3.2, r[1] if (a // 15) % 2 else r[2])
        p.ellipse(23, 21, 17.5, 17.5, r[1])
        for a in range(0, 360, 15):
            p.line(round(23 + 11 * math.cos(math.radians(a))), round(21 + 11 * math.sin(math.radians(a))),
                   round(23 + 18 * math.cos(math.radians(a))), round(21 + 18 * math.sin(math.radians(a))), r[0])
        p.ellipse(23.6, 21.8, 13, 13, r[0]), p.ellipse(23, 21, 12.6, 12.6, BRASS[1]), p.ellipse(22.7, 20.7, 11.6, 11.6, BRASS[3])
        p.ellipse(23, 21, 10, 10, BRASS[2])
        p.rows(17 + 1, 15 + 1, EMBLEM[emblem], {"#": BRASS[4]}), p.rows(17, 15, EMBLEM[emblem], {"#": BRASS[0]})
        p.outline(LINE)
        out.append(p)
    return sheet(out)


# --------------------------------------------------

def everything():
    yield "seat_judge", seat(BLUE, "judge", 8)
    yield "seat_prosecutor", seat(RED, "prosecutor")
    yield "seat_defendant", seat(GREEN, "defendant")
    yield "seat_lamp", seat_lamp()
    yield "seat_plate", seat_plate()
    yield "seat_tag", seat_tag()
    yield "hall_door", hall_door()
    yield "hall_board", hall_board()
    yield "room_sign", room_sign()
    yield "id_slip", id_slip()
    yield "order_sheet", order_sheet()
    yield "case_line", case_line()
    yield "case_row", case_row()
    yield "envelope_back", envelope_back()
    yield "envelope_front", envelope_front()
    yield "envelope_flap", envelope_flap()
    yield "wax_seal", wax_seal()
    yield "letter", letter()
    yield "role_seal", role_seal()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, art in everything():
        art.image().save(os.path.join(OUT, name + ".png"))
        print(f"{name}.png  {art.w}x{art.h}")
