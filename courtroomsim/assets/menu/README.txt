Main menu art and sounds
========================

All of these are temporary, generated files, to be replaced before release.
Replace any file with your own under the same name; no code has to change.

Pictures: 1 image pixel = 1 art pixel. The game draws them 3x at 1152x648 and
5x at 1920x1080, without smoothing. Light comes from the top left. Frames of an
animation sit side by side in one PNG and are all the same width.
Keep the size and the frame count, or change the numbers given in brackets.
(The scenes and scripts named here are in scenes/ and scripts/.)

They were made by tools/ui_art/make_menu_art.py and tools/ui_sfx/make_menu_sfx.py.
Running those again OVERWRITES the files here, so don't once real art is in.


THE BENCH                       size      frames
bench.png                       384x56    1   Front of the judge's bench. Repeats sideways.
file_stand.png                  172x196   1   Wooden tray the files lie in.
light_shaft.png                 200x150   1   Light from the window, half transparent.
dust_mote.png                   9x3       3   Dust in the light: small, medium, large (3x3 each).
gavel_block.png                 96x18     2   Sound block: resting, being hit.
gavel.png                       896x104   8   Gavel and gloved hand: resting, finger tap,
                                              raised, raised higher, drawn back, swing,
                                              hit, bounce. [menu/Gavel.gd]
The room behind the bench is ../courtroom_bg.png, darkened by the game.

THE PLAQUE [positions: menu/Plaque.gd]
plaque.png                      174x52    1   Brass plate with the title. Leaves a gap for the "i".
crossed_fingers.png             60x48     2   The "i": still, twitching.
plaque_chain.png                5x8       1   One bit of chain. Repeats downwards.
plaque_glint.png                46x52     1   Streak of light that crosses the plate.

THE CASE FILES [positions, titles, ink: MainMenu.tscn]
file_play.png                   688x66    4   Play. Paper corner: flat, then lifting in 3 steps.
file_character.png              172x66    1   Only the bottom 37 pixels show in the pile;
file_howto.png                  172x66    1   the title is written there by the game.
file_settings.png               172x66    1
file_quit.png                   172x66    1

STAMPING
stamp.png                       124x50    2   Rubber stamp: in the air, pressed down.
ink_character.png               54x28     1   The marks it leaves: SWORN,
ink_howto.png                   44x28     1   READ,
ink_settings.png                54x28     1   RIGGED,
ink_quit.png                    71x37     1   CASE DISMISSED.
dust_puff.png                   792x30    6   Dust from under an impact. Ground line 4 px above
                                              the bottom edge, impact in the middle.

THE NAME
id_card.png                     124x66    1   Court ID. Portrait goes at 8,19 (30x38), the name on
                                              the two lines right of it. [menu/IdCard.gd]
name_form.png                   196x118   1   "Change of name" form. Text is written by the game.
form_button.png                 234x24    3   Button on the form: normal, hovered, pressed.
The paperclip is ../ui/paperclip.png.

CURSOR [click points: LOOKS in menu/CursorHand.gd, in art pixels]
cursor_normal.png               15x17     1   Click point 1,0 (fingertip)
cursor_point.png                13x17     1   Click point 5,0. Over anything clickable.
cursor_press.png                13x17     1   Click point 5,2. While the mouse button is down.
cursor_crossed.png              15x19     1   Click point 9,0. Over Quit.
cursor_text.png                 7x15      1   Click point 3,7 (the middle). Over text fields.


SOUNDS (WAV, mono, 16 bit; volume and pitch: SOUNDS in menu/MenuFeel.gd)
hover_1..4.wav                  0.11-0.14 s   Paper slides out of the pile.
press_1..4.wav                  0.10 s        File pushed down.
stamp_1..4.wav                  0.67-0.70 s   Rubber stamp slams on paper and wood.
deal_1..3.wav                   0.20 s        A file lands in the tray (lands at 0.06 s).
gavel.wav                       3.17 s        Gavel hits, the room rings.
type_1..4.wav                   0.08 s        A letter on the form.
form_open.wav                   0.32 s        Form pulled out.
form_close.wav                  0.23 s        Form put away.
plaque_drop.wav                 1.24 s        The chains catch the plaque.
murmur_loop.wav                 18.0 s        Courtroom murmur, 22050 Hz. Must loop without a gap;
                                              the game loops the whole file.
The impact has to be at the very start of stamp and gavel: no silence before it.
The number of variations is "takes" in MenuFeel.gd.
