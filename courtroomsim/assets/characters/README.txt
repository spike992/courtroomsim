Character art
=============

preset_0.png ... preset_3.png are the character presets. preset_0 is your own
sprite; 1-3 are still placeholders. Overwrite a file with new art using the same
name and the game picks it up everywhere (character screen, lobby seat cards,
courtroom panels).

witness.png is the generic witness standing in the witness box. Draw it as a
bust (head and shoulders); it stands behind the box rail.

- Draw on any canvas size. The empty transparent margin is trimmed
  automatically, so the drawn character fills its slot.
- Use a transparent background and save as PNG (JPEG blurs pixel art).
- Pixel art is drawn with nearest-neighbour filtering, so it stays crisp.

To rename a preset or add more, edit PRESETS in res://scripts/Characters.gd
(and MAX_PRESETS in server/lobby_handlers.py if you change the count).
