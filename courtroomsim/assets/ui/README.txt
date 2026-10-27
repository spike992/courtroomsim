UI art
======

All of these are generated placeholders. Replace any file with your own art
under the same name.

Pixel scale: art is drawn 3x (one art pixel = 3 screen pixels at 1152x648).
The courtroom is 384x216 art pixels, saved at that size and scaled up by the game.

../courtroom_bg.png   Courtroom background, 384x216. The game puts the judge in
                      the middle over the bench, the defense table bottom-left,
                      the prosecution table bottom-right and the witness box to
                      the right of the bench. Keep those spots if you redraw it.
                      The chat panel covers the top-left corner.

clipboard_board.png   The clipboard behind the case file. 9-slice: the outer 12
                      pixels on each side stay fixed, the middle stretches.
clipboard_paper.png   The paper on the clipboard. 9-slice with 6 px edges.
clipboard_clip.png    The metal clamp at the top of the clipboard.
paperclip.png         The paper clip on the paper's top-left edge.
voice_bubble.png      Speech bubble shown on a character while they talk (voice chat).
gavel.png             Icon on the judge's mute button over the other two players.

If you redraw a 9-slice image with different edge sizes, change the
patch_margin_* values on the Board / Paper nodes in scenes/GameScreen.tscn.
