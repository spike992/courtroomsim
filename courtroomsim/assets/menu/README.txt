Art and sounds of the desk screens
==================================
Main menu, Play, Character, How to Play, Settings, lobby, role reveal.

All of these are temporary, generated files, to be replaced before release.
Replace any file with your own under the same name; no code has to change.

Pictures: 1 image pixel = 1 art pixel. The game draws them 3x at 1152x648 and
5x at 1920x1080, without smoothing. Light comes from the top left. Frames of an
animation sit side by side in one PNG and are all the same width.
Keep the size and the frame count, or change the numbers given in brackets.
(The scenes and scripts named here are in scenes/ and scripts/.)

They were made by tools/ui_art/make_menu_art.py (main menu, bench, cursor),
tools/ui_art/make_desk_art.py (the four screens behind it),
tools/ui_art/make_lobby_art.py (lobby and role reveal) and
tools/ui_sfx/make_menu_sfx.py.
Running those again OVERWRITES the files here, so don't once real art is in.


THE BENCH, on every screen      size      frames
bench.png                       384x56    1   Front of the judge's bench. Repeats sideways.
file_stand.png                  172x196   1   Wooden tray the files lie in.
light_shaft.png                 200x150   1   Light from the window, half transparent.
dust_mote.png                   9x3       3   Dust in the light: small, medium, large (3x3 each).
gavel_block.png                 96x18     2   Sound block: resting, being hit.
gavel.png                       896x104   8   Gavel and gloved hand: resting, finger tap,
                                              raised, raised higher, drawn back, swing,
                                              hit, bounce. [menu/Gavel.gd]
nameplate_back.png              76x28     1   Back, same place on every screen. The word is
                                              written by the game right of the arrow, from x = 24.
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
The paperclip is ../ui/paperclip.png.

BUTTONS AND BOXES ON PAPER [menu/TagButton.gd, menu/TickBox.gd]
form_button.png                 234x24    3   Big button: normal, hovered, pressed.
small_tag.png                   168x20    3   Small button: normal, hovered, pressed.
checkbox.png                    36x16     2   Empty, ticked.

PLAY: THE COURT DOCKET [layout: Play.tscn and the top of Play.gd]
file_open.png                   172x66    1   Open a Case. Title and note are written by the
file_code.png                   172x66    1   Join by Code.           game on the pale sticker.
file_docket.png                 172x66    1   Public Docket.
docket_sheet.png                196x182   1   The form of the chosen file. Rule at y = 28.
docket_row.png                  516x26    3   One room on the list: normal, hovered, chosen.
lock.png                        9x11      1   The room has a password.
docket_empty.png                64x66     1   No rooms: a spider in a wig.
docket_closed.png               116x66    1   No server: the CLOSED sign.
ink_filed.png                   46x28     1   Stamped when a case is opened, or settings saved.
ink_admitted.png                71x28     1   ... when you join.
ink_denied.png                  55x28     1   ... wrong password.
ink_full.png                    43x28     1   ... room full.
ink_lost.png                    63x37     1   ... no room with that code (NO SUCH CASE).
ink_session.png                 77x28     1   ... the trial has already started (IN SESSION).

CHARACTER: THE LINE-UP [positions: top of CharacterCreate.gd, menu/Suspect.gd]
lineup.png                      220x142   1   Photo of the wall. In the picture 1 pixel is 2x2. Feet
                                              at y = 108, 52 apart, the first in the middle of x = 32.
mugshot.png                     408x180   3   The enlargement. In the picture 1 pixel is 3x3, 41x39 of
                                              them from 6,6. Camera high, one foot lower, two feet
                                              lower. The name goes on the slate at 10,129 (114x28).
marker_ring.png                 208x112   4   Red pencil drawing a circle, a quarter more each time.
lineup_note.png                 204x36    1   Strip of yellow paper for the question.
ink_booked.png                  56x28     1   Stamped on Save.

HOW TO PLAY: THE HANDBOOK [text and positions: HowToPlay.gd]
handbook.png                    236x180   1   Open page 226x170, more pages below. Rule at y = 31.
handbook_turn.png               1180x244  5   A page flipping up and over. The book starts 64 pixels
                                              below the top of the picture.
handbook_tab_trial.png          222x24    3   Tabs on the right edge: normal, hovered, pressed.
handbook_tab_judge.png          222x24    3
handbook_tab_prosecutor.png     222x24    3
handbook_tab_defendant.png      222x24    3
handbook_doodles.png            384x48    8   Drawings in the margin: masks, scales, gavel,
                                              magnifier, cards, witness, clock, door.

SETTINGS: THE FORM [positions: Settings.gd, menu/WeightSlider.gd]
settings_sheet.png              232x148   1   The form. Rule at y = 28.
settings_slip.png               206x46    1   Pink slip below it (Advanced).
slider_beam.png                 117x18    1   Beam of a scale: 0% at x = 8, 100% at x = 108, one pixel
                                              per percent.
slider_weight.png               51x20     3   The weight on it: normal, hovered, held.

LOBBY: THE THREE SEATS [positions: menu/Seat.gd and the top of lobby.gd]
seat_judge.png                  300x116   3   Banner, chair and platform in the colour of the role:
seat_prosecutor.png             300x108   3   empty (lights off), taken, ready (lamp on). The feet
seat_defendant.png              300x108   3   stand at y = 80, the role is written at y = 5-15.
seat_lamp.png                   104x20    2   The READY sign over a seat: off, lit.
seat_plate.png                  84x24     1   Brass nameplate, for a name on one or two lines.
seat_tag.png                    30x15     1   Little card: Host, You.

LOBBY: THE ROOM AND THE HOST'S SHEET [positions: lobby.gd, menu/Hall.gd, menu/CaseList.gd]
hall_door.png                   186x76    3   Door for players without a seat: closed, ajar, open.
                                              They stand in the opening, 44x64 from 9,10.
hall_board.png                  62x38     1   Chalkboard with their names, three lines.
room_sign.png                   120x28    1   Name of the room, inside the gold line (110x18 from 5,5).
id_slip.png                     250x30    1   Slip for the room code: five boxes, 19x21 inside, the
                                              first at 9,4, one every 20. Two buttons right of x = 110.
order_sheet.png                 210x64    1   The host's sheet: case, voice chat, Start; news go below
                                              the rule at y = 45.
case_line.png                   570x16    3   The chosen case, opens the list: normal, hovered, pressed.
case_row.png                    534x18    3   One case on the list: normal, hovered, chosen.
The list itself is docket_sheet.png.

ROLE REVEAL [positions: top of role_reveal.gd; times: REVEAL_* in menu/MenuFeel.gd]
envelope_back.png               268x112   1   Inside of the envelope, behind the letter.
envelope_front.png              268x112   1   The pocket in front of it. The address goes at y = 88-110.
envelope_flap.png               1340x126  5   The flap from closed to wide open. The envelope's top
                                              edge is row 62 of the picture.
wax_seal.png                    192x46    4   Whole, cracked, left half, right half.
letter.png                      252x152   1   The letter: two lines of header right of the crest, photo
                                              at 17,45 (50x86; 1 pixel is 2x2), text from x = 80.
role_seal.png                   138x58    3   Ribbon stamped next to the role: Judge, Prosecutor,
                                              Defendant.

CURSOR [click points: LOOKS in menu/CursorHand.gd, in art pixels]
Drawn with a red cuff and a double dark outline, or it vanishes on paper.
cursor_normal.png               20x22     1   Click point 2,1 (fingertip)
cursor_point.png                15x23     1   Click point 6,1. Over anything clickable.
cursor_press.png                15x21     1   Click point 6,3. While the mouse button is down.
cursor_crossed.png              17x25     1   Click point 10,1. Over Quit.
cursor_text.png                 9x17      1   Click point 4,8 (the middle). Over text fields.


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
page_1..3.wav                   0.26 s        A handbook page turns.
pen_1..2.wav                    0.13-0.14 s   Pen on paper: ticking a box, circling a suspect.
notch_1..3.wav                  0.06 s        A slider passes another 10%.
knock.wav                       1.94 s        Knocking on the door of the closed court.
sit_1..2.wav                    0.62-0.65 s   A player lands on the platform; also the envelope.
plate_1..2.wav                  0.26 s        The nameplate goes on, or falls off.
lamp.wav                        0.54 s        The READY sign flickers on.
steps_1..2.wav                  0.87 s        Somebody leaves their seat or walks into the hall.
door_open.wav                   1.62 s        The door to the hall.
door_close.wav                  1.58 s
seal.wav                        0.80 s        The wax seal cracks.
reveal.wav                      4.15 s        Your role: starts with the hit of the stamp, then rings.
murmur_loop.wav                 18.0 s        Courtroom murmur, 22050 Hz. Must loop without a gap;
                                              the game loops the whole file.
The impact has to be at the very start of stamp, gavel, seal and reveal: no silence
before it.
The number of variations is "takes" in MenuFeel.gd.
