Court Pixel font
================

Builds courtroomsim/assets/fonts/CourtPixel.ttf, the game's only font.

glyphs.json   Letters and digits, traced from your alphabet image (one string
              per pixel row, '#' = ink).
make_font.py  Adds punctuation and the few symbols the UI uses (arrows, check
              mark, quotes, dashes), then writes the .ttf.

To change a glyph, edit its rows here and run (needs `pip install fonttools`):

    python make_font.py ../../courtroomsim/assets/fonts/CourtPixel.ttf

One font pixel is 1/10 of the font size, so use font sizes that are multiples
of 10 (20 = 2 screen pixels per font pixel, 30 = 3, ...). Other sizes still work
but the pixels come out uneven. Characters the font lacks fall back to a
system font.
