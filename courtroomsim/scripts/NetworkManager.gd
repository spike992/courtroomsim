extends Node

signal message_received(data: Dictionary)
signal connected_to_server

var socket := WebSocketPeer.new()
var _state := WebSocketPeer.STATE_CLOSED

func _ready() -> void:
	socket.connect_to_url("ws://127.0.0.1:8000/ws")

func _process(_delta: float) -> void:
	socket.poll()
	var s := socket.get_ready_state()

	if s == WebSocketPeer.STATE_OPEN and _state != WebSocketPeer.STATE_OPEN:
		connected_to_server.emit()

	_state = s

	if s == WebSocketPeer.STATE_OPEN:
		while socket.get_available_packet_count() > 0:
			var text := socket.get_packet().get_string_from_utf8()
			var data = JSON.parse_string(text)
			if data != null:
				message_received.emit(data)

func send(msg_type: String, payload: Dictionary = {}) -> void:
	if socket.get_ready_state() == WebSocketPeer.STATE_OPEN:
		socket.send_text(JSON.stringify({"type": msg_type, "payload": payload}))
