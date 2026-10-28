"""Build CourtPixel.ttf from the user's alphabet image (glyphs.json) + hand-drawn punctuation.

Rows are listed from the cap-height line down; row 7+ is below the baseline.
One art pixel = 100 font units, 1000 units/em, so font_size 20 = 2 screen px per pixel.
"""
import json, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

PX = 100
CAP = 7                     # rows above the baseline
src = json.load(open("glyphs.json"))
G = {}                      # char -> (rows, top_row_offset)
for ch, rows in src.items():
    G[ch] = (rows, -1 if ch.isdigit() else 0)   # digits band sits one row lower in the image

def g(ch, *rows, top=0, adv=None):
    G[ch] = (list(rows), top, adv) if adv else (list(rows), top)

g(".", "#", top=6)
g(",", ".#", "#.", top=6)
g(":", "#", ".", ".", "#", top=3)
g(";", ".#", "..", "..", ".#", "#.", top=3)
g("!", "#", "#", "#", "#", "#", ".", "#")
g("?", ".##.", "#..#", "...#", "..#.", "..#.", "....", "..#.")
g("'", "#", "#")
g('"', "#.#", "#.#")
g("`", "#.", ".#")
g("-", "###", top=4)
g("_", "#####", top=7)
g("(", ".#", "#.", "#.", "#.", "#.", "#.", ".#")
g(")", "#.", ".#", ".#", ".#", ".#", ".#", "#.")
g("[", "##", "#.", "#.", "#.", "#.", "#.", "##")
g("]", "##", ".#", ".#", ".#", ".#", ".#", "##")
g("{", "..#", ".#.", ".#.", "#..", ".#.", ".#.", "..#")
g("}", "#..", ".#.", ".#.", "..#", ".#.", ".#.", "#..")
g("/", "...#", "...#", "..#.", "..#.", ".#..", ".#..", "#...")
g("\\", "#...", "#...", ".#..", ".#..", "..#.", "..#.", "...#")
g("|", "#", "#", "#", "#", "#", "#", "#", "#", "#")
g("%", "##...", "##..#", "...#.", "..#..", ".#...", "#..##", "...##")
g("+", "..#..", "..#..", "#####", "..#..", "..#..", top=2)
g("=", "####", "....", "####", top=3)
g("*", "#.#", ".#.", "#.#", top=1)
g("#", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", top=1)
g("&", ".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#")
g("<", "..#", ".#.", "#..", ".#.", "..#", top=2)
g(">", "#..", ".#.", "..#", ".#.", "#..", top=2)
g("^", ".#.", "#.#")
g("~", ".#.#", "#.#.", top=3)
g("@", ".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###.")
g("$", "..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#..")
# unicode the game's UI uses
g("\u2014", "#######", top=4)                       # em dash
g("\u2013", "#####", top=4)                         # en dash
g("\u2192", "...#..", "....#.", "######", "....#.", "...#..", top=2)   # arrow right
g("\u2190", "..#...", ".#....", "######", ".#....", "..#...", top=2)   # arrow left
g("\u2713", "......#", ".....#.", "#...#..", ".#.#...", "..#....", top=2)  # check mark
g("\u2022", "##", "##", top=3)                     # bullet
g("\u00b7", "#", top=4)
g("\u2026", "#.#.#", top=6)                         # ellipsis
g("\u00d7", "#.#", ".#.", "#.#", top=3)
g("\u2039", ".#", "#.", ".#", top=3)              # single angle quotes
g("\u203a", "#.", ".#", "#.", top=3)
g("\u2018", ".#", "#.", "##")                     # curly quotes
g("\u2019", "##", ".#", "#.")
g("\u201c", ".#..#", "#..#.", "##.##")
g("\u201d", "##.##", ".#..#", "#..#.")
g("\u2500", "######", top=4, adv=6)                 # box line: no gap so lines join

order = [".notdef", "space"] + sorted(G, key=ord)
names = {ch: ("uni%04X" % ord(ch)) for ch in G}

fb = FontBuilder(1000, isTTF=True)
fb.setupGlyphOrder([".notdef", "space"] + [names[c] for c in sorted(G, key=ord)])
fb.setupCharacterMap({32: "space", **{ord(c): names[c] for c in G}})

glyphs, metrics = {}, {}
def build(rows, top):
    pen = TTGlyphPen(None)
    for r, line in enumerate(rows):
        y1 = (CAP - top - r) * PX       # top edge of this row
        x = 0
        while x < len(line):
            if line[x] == "#":
                s = x
                while x < len(line) and line[x] == "#": x += 1
                # clockwise rectangle (TrueType outer contour)
                pen.moveTo((s*PX, y1)); pen.lineTo((x*PX, y1))
                pen.lineTo((x*PX, y1-PX)); pen.lineTo((s*PX, y1-PX)); pen.closePath()
            else:
                x += 1
    return pen.glyph()

def empty():
    return TTGlyphPen(None).glyph()

nd = TTGlyphPen(None)
for (a, b, c, d) in [(0, 700, 400, 600), (0, 100, 400, 0), (0, 600, 100, 100), (300, 600, 400, 100)]:
    nd.moveTo((a, b)); nd.lineTo((c, b)); nd.lineTo((c, d)); nd.lineTo((a, d)); nd.closePath()
glyphs[".notdef"] = nd.glyph(); metrics[".notdef"] = (500, 0)
glyphs["space"] = empty(); metrics["space"] = (400, 0)
for ch, spec in G.items():
    rows, top = spec[0], spec[1]
    # trim empty columns left/right so spacing is consistent
    w = max(len(r) for r in rows)
    rows = [r.ljust(w, ".") for r in rows]
    cols = [i for i in range(w) if any(r[i] == "#" for r in rows)]
    lo, hi = cols[0], cols[-1] + 1
    rows = [r[lo:hi] for r in rows]
    # drop blank rows at top/bottom, adjusting the offset
    while rows and "#" not in rows[0]: rows.pop(0); top += 1
    while rows and "#" not in rows[-1]: rows.pop()
    adv = (spec[2] if len(spec) > 2 else (hi - lo) + 1) * PX
    glyphs[names[ch]] = build(rows, top)
    metrics[names[ch]] = (adv, 0)

fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=900, descent=-200)
fb.setupNameTable({"familyName": "Court Pixel", "styleName": "Regular"})
fb.setupOS2(sTypoAscender=900, sTypoDescender=-200, sTypoLineGap=0,
            usWinAscent=900, usWinDescent=200, sCapHeight=700, sxHeight=500)
fb.setupPost()
fb.save(sys.argv[1])
print("glyphs:", len(G) + 1)
