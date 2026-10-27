extends Node

signal message_received(data: Dictionary)
signal connected_to_server
signal voice_received(sender_id: String, data: PackedByteArray)

var socket := WebSocketPeer.new()
var _state := WebSocketPeer.STATE_CLOSED

const DEFAULT_URL := "ws://127.0.0.1:8000/ws"

func _get_server_url() -> String:
	# an explicit URL set in Settings wins everywhere
	var ac := get_node_or_null("/root/AppConfig")
	if ac and str(ac.server_url).strip_edges() != "":
		return str(ac.server_url).strip_edges()
	if OS.has_feature("editor"):
		return DEFAULT_URL
	var cfg_path := OS.get_executable_path().get_base_dir().path_join("server.cfg")
	if FileAccess.file_exists(cfg_path):
		var f := FileAccess.open(cfg_path, FileAccess.READ)
		if f:
			var url := f.get_line().strip_edges()
			f.close()
			if not url.is_empty():
				return url
	return DEFAULT_URL

func _ready() -> void:
	socket.connect_to_url(_get_server_url())

func _process(_delta: float) -> void:
	socket.poll()
	var s := socket.get_ready_state()

	if s == WebSocketPeer.STATE_OPEN and _state != WebSocketPeer.STATE_OPEN:
		connected_to_server.emit()

	_state = s

	if s == WebSocketPeer.STATE_OPEN:
		while socket.get_available_packet_count() > 0:
			var packet := socket.get_packet()
			# binary frames are voice: 36-byte sender id + mu-law audio
			if not socket.was_string_packet():
				if packet.size() > 36:
					voice_received.emit(packet.slice(0, 36).get_string_from_ascii(), packet.slice(36))
				continue
			var data = JSON.parse_string(packet.get_string_from_utf8())
			if data != null:
				message_received.emit(data)

func is_open() -> bool:
	return socket.get_ready_state() == WebSocketPeer.STATE_OPEN

func send(msg_type: String, payload: Dictionary = {}) -> void:
	if socket.get_ready_state() == WebSocketPeer.STATE_OPEN:
		socket.send_text(JSON.stringify({"type": msg_type, "payload": payload}))

func send_voice(data: PackedByteArray) -> void:
	if socket.get_ready_state() == WebSocketPeer.STATE_OPEN:
		socket.send(data, WebSocketPeer.WRITE_MODE_BINARY)

func reconnect() -> void:
	socket.close()
	_state = WebSocketPeer.STATE_CLOSED
	socket = WebSocketPeer.new()
	socket.connect_to_url(_get_server_url())
