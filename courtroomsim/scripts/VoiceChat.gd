extends Node
## Push-to-talk voice chat (prototype quality).
##
## Hold V (or the Talk button) to speak. The mic is downsampled to 8 kHz mono,
## mu-law encoded to 8 bits (8 kB/s while talking) and sent as a binary
## websocket frame every 60 ms. The server relays it to the rest of the room.
## Only active while the room has voice chat switched on in the lobby.

const RATE := 8000
const FRAME := 480                # samples per packet (60 ms)
const PREBUFFER := 960            # queue 120 ms before a speaker starts playing, to ride out jitter
const MAX_QUEUE := RATE           # drop audio that falls more than 1 s behind
const SPEAKING_HOLD_MS := 250     # talking indicator lingers this long after the last packet
const ACTION := "push_to_talk"

var enabled := false              # room has voice chat on
var muted := false                # silenced by the judge's gavel
var talking := false              # we're sending right now
var button_held := false          # on-screen Talk button

class Speaker:
	var player: AudioStreamPlayer
	var playback: AudioStreamGeneratorPlayback
	var queue := PackedVector2Array()
	var primed := false
	var skips := 0
	var last_ms := -100000

var _speakers := {}               # sender client_id -> Speaker
var _mic: AudioStreamPlayer
var _capture: AudioEffectCapture
var _step := 0.0                  # output samples per input sample
var _phase := 0.0
var _acc := 0.0
var _acc_n := 0
var _out := PackedFloat32Array()  # 8 kHz samples waiting to be sent
var _decode := PackedFloat32Array()

func _ready() -> void:
	_build_decode_table()
	_ensure_action()
	_step = float(RATE) / AudioServer.get_mix_rate()

	# a muted bus that only feeds the capture effect, so you never hear yourself
	var idx := AudioServer.get_bus_index("Mic")
	if idx < 0:
		AudioServer.add_bus()
		idx = AudioServer.bus_count - 1
		AudioServer.set_bus_name(idx, "Mic")
	AudioServer.set_bus_mute(idx, true)
	_capture = AudioEffectCapture.new()
	_capture.buffer_length = 0.5
	AudioServer.add_bus_effect(idx, _capture)

	_mic = AudioStreamPlayer.new()
	_mic.stream = AudioStreamMicrophone.new()
	_mic.bus = "Mic"
	add_child(_mic)

	NetworkManager.message_received.connect(_on_message)
	NetworkManager.voice_received.connect(_on_voice)

## True while this player's voice is coming through (or ours is going out).
func is_speaking(player_id: String) -> bool:
	if player_id == GameState.client_id:
		return talking
	var sp: Speaker = _speakers.get(player_id)
	return sp != null and Time.get_ticks_msec() - sp.last_ms < SPEAKING_HOLD_MS

func _set_enabled(on: bool) -> void:
	if on == enabled:
		return
	enabled = on
	talking = false
	_out.clear()
	if on:
		_mic.play()
	else:
		_mic.stop()
		for sp in _speakers.values():
			sp.player.queue_free()
		_speakers.clear()

func _on_message(msg: Dictionary) -> void:
	if msg.get("type", "") != "PLAYER_LIST_UPDATE":
		return
	var p: Dictionary = msg.get("payload", {})
	_set_enabled(bool(p.get("settings", {}).get("voice_chat_enabled", false)))
	muted = false
	var ids := {}
	for pl in p.get("players", []):
		ids[pl.get("id", "")] = true
		if pl.get("id", "") == GameState.client_id:
			muted = bool(pl.get("muted", false))
	# drop players who left
	for id in _speakers.keys():
		if not ids.has(id):
			_speakers[id].player.queue_free()
			_speakers.erase(id)

func _process(_delta: float) -> void:
	if not enabled:
		return
	if GameState.room_code == "":
		_set_enabled(false)   # left the room
		return

	var want := (_ptt_key_held() or button_held) and not muted
	if want and not talking:
		_capture.clear_buffer()
		_out.clear()
	talking = want

	var frames := _capture.get_frames_available()
	if frames > 0:
		var buf := _capture.get_buffer(frames)
		if talking:
			_downsample(buf)
	while _out.size() >= FRAME:
		NetworkManager.send_voice(_encode(_out.slice(0, FRAME)))
		_out = _out.slice(FRAME)

	_feed_speakers()

func _ptt_key_held() -> bool:
	if not Input.is_action_pressed(ACTION):
		return false
	# V typed into a text box is just a letter
	var focus := get_viewport().gui_get_focus_owner()
	return not (focus is TextEdit or focus is LineEdit)

# --------------------------------------------------
# SEND: mix rate -> 8 kHz mono -> mu-law bytes
# --------------------------------------------------

func _downsample(buf: PackedVector2Array) -> void:
	for f in buf:
		_acc += (f.x + f.y) * 0.5
		_acc_n += 1
		_phase += _step
		if _phase >= 1.0:
			_phase -= 1.0
			_out.append(_acc / _acc_n)
			_acc = 0.0
			_acc_n = 0

func _encode(samples: PackedFloat32Array) -> PackedByteArray:
	var out := PackedByteArray()
	out.resize(samples.size())
	for i in samples.size():
		out[i] = mulaw_encode(samples[i])
	return out

## G.711 mu-law, 16-bit linear -> 8 bits.
static func mulaw_encode(s: float) -> int:
	var x := clampi(int(s * 32767.0), -32635, 32635)
	var sgn := 0
	if x < 0:
		x = -x
		sgn = 0x80
	x += 132
	var exponent := 7
	var mask := 0x4000
	while exponent > 0 and (x & mask) == 0:
		exponent -= 1
		mask >>= 1
	var mantissa := (x >> (exponent + 3)) & 0x0F
	return ~(sgn | (exponent << 4) | mantissa) & 0xFF

func _build_decode_table() -> void:
	_decode.resize(256)
	for i in 256:
		var u := ~i & 0xFF
		var mag := ((((u & 0x0F) << 3) + 132) << ((u >> 4) & 7)) - 132
		_decode[i] = (-mag if u & 0x80 else mag) / 32768.0

func mulaw_decode(b: int) -> float:
	return _decode[b]

# --------------------------------------------------
# RECEIVE: one generator per speaker, short jitter buffer
# --------------------------------------------------

func _on_voice(sender_id: String, data: PackedByteArray) -> void:
	if not enabled:
		return
	var sp: Speaker = _speakers.get(sender_id)
	if sp == null:
		sp = _add_speaker(sender_id)
	var chunk := PackedVector2Array()
	chunk.resize(data.size())
	for i in data.size():
		var v := _decode[data[i]]
		chunk[i] = Vector2(v, v)
	sp.queue = sp.queue + chunk
	if sp.queue.size() > MAX_QUEUE:
		sp.queue = sp.queue.slice(sp.queue.size() - MAX_QUEUE)
	sp.last_ms = Time.get_ticks_msec()

func _add_speaker(sender_id: String) -> Speaker:
	var gen := AudioStreamGenerator.new()
	gen.mix_rate = RATE
	gen.buffer_length = 0.5
	var sp := Speaker.new()
	sp.player = AudioStreamPlayer.new()
	sp.player.stream = gen
	add_child(sp.player)
	sp.player.play()
	sp.playback = sp.player.get_stream_playback()
	_speakers[sender_id] = sp
	return sp

func _feed_speakers() -> void:
	var now := Time.get_ticks_msec()
	for sp: Speaker in _speakers.values():
		# the generator ran dry: buffer up again before resuming
		var skips := sp.playback.get_skips()
		if skips != sp.skips:
			sp.skips = skips
			if sp.queue.is_empty():
				sp.primed = false
		if not sp.primed:
			if sp.queue.is_empty():
				continue
			# short bursts that never reach the prebuffer still get played
			if sp.queue.size() < PREBUFFER and now - sp.last_ms < 200:
				continue
			sp.primed = true
		var n := mini(sp.playback.get_frames_available(), sp.queue.size())
		if n > 0:
			sp.playback.push_buffer(sp.queue.slice(0, n))
			sp.queue = sp.queue.slice(n)

func _ensure_action() -> void:
	if InputMap.has_action(ACTION):
		return
	InputMap.add_action(ACTION)
	var ev := InputEventKey.new()
	ev.physical_keycode = KEY_V
	InputMap.action_add_event(ACTION, ev)
