extends Node3D

const MOVE_SPEED := 5.5
const JUMP_SPEED := 5.0
const LOOK_SENSITIVITY := 0.0028
const INTERACT_DISTANCE := 3.5

var _player: CharacterBody3D
var _camera: Camera3D
var _world: Node3D
var _time_demo: Node3D
var _time_demo_base_y := 1.0
var _ui: CanvasLayer
var _joystick := Vector2.ZERO
var _look_touch := -1
var _move_touch := -1
var _touch_positions: Dictionary = {}
var _look_delta := Vector2.ZERO
var _focus := false
var _time_stopped := false
var _paused := false
var _pause_panel: PanelContainer
var _status_label: Label
var _move_center := Vector2.ZERO
var _move_radius := 58.0
var _joystick_knob: Panel
var _joystick_base: Panel

func _ready() -> void:
    _register_desktop_actions()
    _build_world()
    _build_player()
    _build_ui()
    _player.process_mode = Node.PROCESS_MODE_ALWAYS
    _ui.process_mode = Node.PROCESS_MODE_ALWAYS

func _register_desktop_actions() -> void:
    _register_key("move_forward", KEY_W)
    _register_key("move_back", KEY_S)
    _register_key("move_left", KEY_A)
    _register_key("move_right", KEY_D)

func _register_key(action_name: String, keycode: Key) -> void:
    if not InputMap.has_action(action_name):
        InputMap.add_action(action_name)
    var key_event := InputEventKey.new()
    key_event.physical_keycode = keycode
    InputMap.action_add_event(action_name, key_event)

func _build_world() -> void:
    _world = Node3D.new()
    _world.name = "WorldSimulation"
    add_child(_world)

    var environment := WorldEnvironment.new()
    var env := Environment.new()
    env.background_mode = Environment.BG_SKY
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color(0.55, 0.58, 0.68)
    env.ambient_light_energy = 0.7
    environment.environment = env
    add_child(environment)

    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-48, -28, 0)
    sun.light_energy = 1.2
    add_child(sun)

    var floor_body := StaticBody3D.new()
    floor_body.name = "Floor"
    var floor_mesh := MeshInstance3D.new()
    var plane := BoxMesh.new()
    plane.size = Vector3(40, 0.3, 40)
    floor_mesh.mesh = plane
    floor_mesh.position.y = -0.15
    floor_mesh.material_override = _material(Color(0.16, 0.18, 0.22))
    floor_body.add_child(floor_mesh)
    var floor_shape := CollisionShape3D.new()
    var box_shape := BoxShape3D.new()
    box_shape.size = plane.size
    floor_shape.shape = box_shape
    floor_shape.position.y = -0.15
    floor_body.add_child(floor_shape)
    _world.add_child(floor_body)

    _make_interactable(Vector3(0, 0.65, -4), "Neutral test object")
    _make_interactable(Vector3(3, 0.65, -7), "Second test object")
    _make_time_demo()


func _make_time_demo() -> void:
    _time_demo = Node3D.new()
    _time_demo.name = "TimeStopVisualTest"
    _time_demo.position = Vector3(-2.2, _time_demo_base_y, -5.5)
    _world.add_child(_time_demo)

    var orb := MeshInstance3D.new()
    var sphere := SphereMesh.new()
    sphere.radius = 0.42
    sphere.height = 0.84
    orb.mesh = sphere
    var glow := StandardMaterial3D.new()
    glow.albedo_color = Color(0.2, 0.82, 0.95)
    glow.emission_enabled = true
    glow.emission = Color(0.08, 0.45, 0.7)
    glow.roughness = 0.28
    orb.material_override = glow
    _time_demo.add_child(orb)

    var ring := MeshInstance3D.new()
    var torus := TorusMesh.new()
    torus.inner_radius = 0.52
    torus.outer_radius = 0.59
    ring.mesh = torus
    ring.rotation_degrees.x = 65
    ring.material_override = _material(Color(0.75, 0.48, 0.95))
    _time_demo.add_child(ring)

func _process(delta: float) -> void:
    if _time_demo != null and not _time_stopped:
        _time_demo.rotate_y(delta * 1.4)
        _time_demo.position.y = _time_demo_base_y + sin(Time.get_ticks_msec() * 0.0018) * 0.16

func _material(color: Color) -> StandardMaterial3D:
    var mat := StandardMaterial3D.new()
    mat.albedo_color = color
    mat.roughness = 0.85
    return mat

func _make_interactable(at: Vector3, label_text: String) -> void:
    var body := StaticBody3D.new()
    body.name = "Interactable_" + label_text.replace(" ", "")
    body.set_meta("display_name", label_text)
    body.add_to_group("prototype_interactable")
    body.position = at
    var mesh := MeshInstance3D.new()
    var shape_mesh := BoxMesh.new()
    shape_mesh.size = Vector3(1.1, 1.3, 1.1)
    mesh.mesh = shape_mesh
    mesh.material_override = _material(Color(0.48, 0.24, 0.68))
    body.add_child(mesh)
    var collision := CollisionShape3D.new()
    var shape := BoxShape3D.new()
    shape.size = shape_mesh.size
    collision.shape = shape
    body.add_child(collision)
    _world.add_child(body)

func _build_player() -> void:
    _player = CharacterBody3D.new()
    _player.name = "Player"
    _player.position = Vector3(0, 1.2, 3)
    _player.floor_snap_length = 0.25
    var capsule := CollisionShape3D.new()
    var capsule_shape := CapsuleShape3D.new()
    capsule_shape.radius = 0.35
    capsule_shape.height = 1.7
    capsule.shape = capsule_shape
    _player.add_child(capsule)
    _camera = Camera3D.new()
    _camera.position = Vector3(0, 0.55, 0)
    _camera.current = true
    _player.add_child(_camera)
    add_child(_player)

func _build_ui() -> void:
    _ui = CanvasLayer.new()
    add_child(_ui)
    var root := Control.new()
    root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    root.mouse_filter = Control.MOUSE_FILTER_IGNORE
    _ui.add_child(root)

    _status_label = Label.new()
    _status_label.position = Vector2(18, 16)
    _status_label.add_theme_font_size_override("font_size", 18)
    _status_label.text = "TOQUE ESQUERDO: mover  |  DIREITO: olhar"
    root.add_child(_status_label)

    var view_size := get_viewport().get_visible_rect().size
    _move_center = Vector2(112, view_size.y - 112)
    _joystick_base = Panel.new()
    _joystick_base.position = _move_center - Vector2(82, 82)
    _joystick_base.size = Vector2(164, 164)
    var base_style := StyleBoxFlat.new()
    base_style.bg_color = Color(0.12, 0.14, 0.19, 0.48)
    base_style.corner_radius_top_left = 82
    base_style.corner_radius_top_right = 82
    base_style.corner_radius_bottom_left = 82
    base_style.corner_radius_bottom_right = 82
    base_style.border_color = Color(0.8, 0.82, 0.9, 0.45)
    base_style.set_border_width_all(2)
    _joystick_base.add_theme_stylebox_override("panel", base_style)
    root.add_child(_joystick_base)

    _joystick_knob = Panel.new()
    _joystick_knob.size = Vector2(72, 72)
    var knob_style := StyleBoxFlat.new()
    knob_style.bg_color = Color(0.72, 0.55, 0.9, 0.78)
    knob_style.corner_radius_top_left = 36
    knob_style.corner_radius_top_right = 36
    knob_style.corner_radius_bottom_left = 36
    knob_style.corner_radius_bottom_right = 36
    _joystick_knob.add_theme_stylebox_override("panel", knob_style)
    root.add_child(_joystick_knob)
    _update_joystick_visual()

    _add_button(root, "PULAR", Vector2(-190, -330), Vector2(-16, -276), _jump)
    _add_button(root, "INTERAGIR", Vector2(-190, -266), Vector2(-16, -212), _try_interact)
    _add_button(root, "FOCO", Vector2(-190, -202), Vector2(-16, -148), _toggle_focus)
    _add_button(root, "TEMPO", Vector2(-190, -138), Vector2(-16, -84), _toggle_time)
    _add_button(root, "PAUSA", Vector2(-190, -74), Vector2(-16, -20), _toggle_pause)

    _pause_panel = PanelContainer.new()
    _pause_panel.set_anchors_preset(Control.PRESET_CENTER)
    _pause_panel.position = Vector2(-130, -75)
    _pause_panel.size = Vector2(260, 150)
    _pause_panel.visible = false
    root.add_child(_pause_panel)
    var pause_box := VBoxContainer.new()
    _pause_panel.add_child(pause_box)
    var pause_title := Label.new()
    pause_title.text = "JOGO PAUSADO"
    pause_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    pause_box.add_child(pause_title)
    var resume := Button.new()
    resume.text = "CONTINUAR"
    resume.pressed.connect(_toggle_pause)
    pause_box.add_child(resume)

func _add_button(parent: Control, caption: String, top_left: Vector2, bottom_right: Vector2, callback: Callable) -> void:
    var button := Button.new()
    button.text = caption
    button.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
    button.offset_left = top_left.x
    button.offset_top = top_left.y
    button.offset_right = bottom_right.x
    button.offset_bottom = bottom_right.y
    button.custom_minimum_size = Vector2(150, 52)
    button.add_theme_font_size_override("font_size", 16)
    button.pressed.connect(callback)
    parent.add_child(button)

func _input(event: InputEvent) -> void:
    var view_size := get_viewport().get_visible_rect().size
    if event is InputEventScreenTouch:
        if event.pressed:
            _touch_positions[event.index] = event.position
            if event.position.distance_to(_move_center) < 105.0 and _move_touch == -1:
                _move_touch = event.index
                _joystick = Vector2.ZERO
                _update_joystick_visual()
            elif event.position.x >= view_size.x * 0.46 and event.position.y < view_size.y * 0.70 and _look_touch == -1:
                _look_touch = event.index
        else:
            _touch_positions.erase(event.index)
            if event.index == _move_touch:
                _move_touch = -1
                _joystick = Vector2.ZERO
                _update_joystick_visual()
            if event.index == _look_touch:
                _look_touch = -1
    elif event is InputEventScreenDrag:
        _touch_positions[event.index] = event.position
        if event.index == _move_touch:
            var offset: Vector2 = event.position - _move_center
            _joystick = offset.limit_length(_move_radius) / _move_radius
            _update_joystick_visual()
        elif event.index == _look_touch:
            _look_delta += event.relative
    elif event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
        _look_delta += event.relative

func _update_joystick_visual() -> void:
    if _joystick_knob != null:
        _joystick_knob.position = _move_center + _joystick * _move_radius - _joystick_knob.size * 0.5

func _physics_process(delta: float) -> void:
    if _paused:
        return
    var input_vector := _joystick
    input_vector.x += Input.get_action_strength("move_right") - Input.get_action_strength("move_left")
    input_vector.y += Input.get_action_strength("move_back") - Input.get_action_strength("move_forward")
    input_vector = input_vector.limit_length(1.0)

    var yaw_delta := -_look_delta.x * LOOK_SENSITIVITY
    var pitch_delta := -_look_delta.y * LOOK_SENSITIVITY
    _look_delta = Vector2.ZERO
    _player.rotate_y(yaw_delta)
    _camera.rotation.x = clampf(_camera.rotation.x + pitch_delta, deg_to_rad(-30), deg_to_rad(80))

    var direction := (_player.global_transform.basis * Vector3(input_vector.x, 0, input_vector.y)).normalized()
    if direction.length() > 0.01:
        _player.velocity.x = direction.x * MOVE_SPEED
        _player.velocity.z = direction.z * MOVE_SPEED
    else:
        _player.velocity.x = move_toward(_player.velocity.x, 0.0, MOVE_SPEED * 5.0 * delta)
        _player.velocity.z = move_toward(_player.velocity.z, 0.0, MOVE_SPEED * 5.0 * delta)

    if not _player.is_on_floor():
        _player.velocity.y -= 10.0 * delta
    elif _player.velocity.y < 0.0:
        _player.velocity.y = 0.0
    _player.move_and_slide()

func _jump() -> void:
    if not _paused and _player.is_on_floor():
        _player.velocity.y = JUMP_SPEED

func _try_interact() -> void:
    if _paused:
        return
    var query := PhysicsRayQueryParameters3D.create(
        _camera.global_position,
        _camera.global_position - _camera.global_transform.basis.z * INTERACT_DISTANCE
    )
    query.exclude = [_player.get_rid()]
    var hit := get_world_3d().direct_space_state.intersect_ray(query)
    if hit.is_empty():
        _set_status("Nada para interagir.")
        return
    var target := hit.get("collider") as Node3D
    if target != null and target.is_in_group("prototype_interactable"):
        var old_name := str(target.get_meta("display_name", "Objeto"))
        target.visible = not target.visible
        _set_status(old_name + ": alternado.")
    else:
        _set_status("Esse objeto não pode ser usado.")

func _toggle_focus() -> void:
    _focus = not _focus
    _camera.fov = 45.0 if _focus else 75.0
    _set_status("Foco ativado." if _focus else "Foco desativado.")

func _toggle_time() -> void:
    if _paused:
        return
    _time_stopped = not _time_stopped
    _world.process_mode = Node.PROCESS_MODE_DISABLED if _time_stopped else Node.PROCESS_MODE_INHERIT
    _set_status("Tempo parado." if _time_stopped else "Tempo retomado.")

func _toggle_pause() -> void:
    _paused = not _paused
    _pause_panel.visible = _paused
    _set_status("Pausado." if _paused else "Em jogo.")

func _set_status(message: String) -> void:
    _status_label.text = message
