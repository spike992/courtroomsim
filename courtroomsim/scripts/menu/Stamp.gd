class_name Stamp
## The rubber stamp: falls, hits, leaves. Everything about the impact happens on
## one frame: sound, shake, dust and whatever `on_hit` does (show the ink).

## `centre` = where the middle of the rubber lands, art px in `parent`.
static func slam(parent: Node, centre: Vector2, on_hit := Callable()) -> void:
	var tool := ArtSprite.new("stamp", 2)
	var foot := tool.frame_size().y
	var spot := centre - Vector2(tool.frame_size().x / 2.0, foot - 6)
	var shade := tool.as_shadow()
	shade.z_index = 5
	tool.z_index = 6
	parent.add_child(shade)
	parent.add_child(tool)
	var fall := func(h: float):               # h = height above the paper
		tool.at = spot - Vector2(0, h)
		shade.at = spot + Vector2(2 + h * 0.25, 2)
	fall.call(MenuFeel.STAMP_HEIGHT)
	var tw := parent.create_tween()
	tw.tween_method(fall, MenuFeel.STAMP_HEIGHT, 0.0, MenuFeel.IMPACT_AT).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		tool.frame = 1
		Desk.play("stamp")
		Desk.shake(MenuFeel.STAMP_SHAKE)
		DustPuff.spawn(parent, spot + Vector2(tool.frame_size().x / 2.0, foot - 1), 4)
		if on_hit.is_valid():
			on_hit.call())
	tw.tween_interval(MenuFeel.STAMP_HOLD)
	tw.tween_callback(func(): tool.frame = 0)
	tw.tween_method(fall, 2.0, MenuFeel.STAMP_EXIT, MenuFeel.STAMP_LIFT).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.parallel().tween_property(shade, "modulate:a", 0.0, MenuFeel.STAMP_LIFT * 0.4)
	tw.tween_callback(tool.queue_free)
	tw.tween_callback(shade.queue_free)
