Character preset art
====================

preset_0.png ... preset_3.png are PLACEHOLDERS. Overwrite them with the real art
using the same file names and the game picks them up everywhere (character
screen, lobby seat cards, courtroom panels).

- Any size works; the game keeps the aspect ratio. The placeholders are 32x48.
- Pixel art is shown with nearest-neighbour filtering, so it stays crisp.
- Use a transparent background.

To rename a preset or add more, edit PRESETS in res://scripts/Characters.gd
(and MAX_PRESETS in server/lobby_handlers.py if you change the count).
