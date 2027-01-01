# Android touch prototype — phase 1

Status: implementation specification for a neutral input test scene. This is not an APK and does not reconstruct the original game or its explicit-content systems.

## Goal

Validate touch movement, camera-look, button press/release phases, pause UI behavior, and focus zoom in a small standalone Unity scene before connecting any controls to neutral gameplay systems.

## Project assumptions

- Unity 2022.1.23f1, matching the inspected Windows build.
- Input System package is already used by the original project.
- The test scene contains only a floor, capsule/player placeholder, camera, Canvas, EventSystem, and the controls listed below.
- Use a separate Android test scene/project; do not overwrite the original Windows build or serialized game assets.

## Control layout

| Region | UI element | Input output | Notes |
|---|---|---|---|
| Bottom-left | Floating OnScreenStick | `<Gamepad>/leftStick` | Use as the movement Vector2 source. |
| Right half | Dedicated touch-look surface | Pointer/touch delta Vector2 | Ignore touches that begin on buttons or joystick. |
| Lower-right | Jump button | Gamepad button binding added to Jump | Press edge only; JumpHandler uses `started`. |
| Lower-right | Contextual interact | Gamepad button binding added to Interact | Show only when a valid neutral interact target exists. |
| Upper-right | Pause | Gamepad button binding added to Pause | Must remain active while `Time.timeScale == 0`. |
| Upper-right | Time control | Separate neutral UI event | Keep gated by pause and watch-ownership state if later integrated; do not assume a specific original binding until callback/action pairing is verified. |
| Focus mode | Pinch gesture | Signed zoom delta | Enable only while focus mode is active. |

## Input System configuration

1. Add the Input System UI support and ensure the scene has an EventSystem with InputSystemUIInputModule.
2. Add an OnScreenStick for the left stick. Its control path is `<Gamepad>/leftStick`.
3. Add Gamepad bindings to the test action asset for Jump, Interact, and Pause. Use distinct buttons and record the exact bindings in the test report.
4. Do not assume the original PlayerInput's Touch control scheme will accept virtual Gamepad controls. For the test scene, explicitly select/allow the Gamepad scheme when using OnScreenStick. If the production scene must retain a Touch-only binding mask, replace virtual Gamepad input with dedicated Touchscreen actions or a direct input bridge.
5. Keep the look surface separate from all buttons. Track the finger ID that began the look gesture and only feed its delta to the look action.
6. For hold actions, forward both press and release. Do not simulate a hold using repeated one-shot clicks.

## Suggested test action bindings

These are new test-scene bindings, not claims about the original game's bindings:

- Move: `<Gamepad>/leftStick` (Vector2)
- Jump: `<Gamepad>/buttonSouth` (Button)
- Interact: `<Gamepad>/buttonWest` (Button)
- Pause: `<Gamepad>/start` (Button)

The camera-look surface should use touch delta rather than a virtual stick initially, because the original `Player.Look` action already consumes a delta-like Vector2.

## Test scene acceptance criteria

- Joystick outputs a normalized Vector2 and returns to zero on release/cancel.
- Camera look responds only to a drag that starts in the look region.
- Dragging the camera does not trigger jump/interact.
- Jump fires once per press and cannot fire while airborne if the neutral jump handler disallows it.
- Pause can be toggled on and off while the game is paused.
- Two-finger pinch changes focus zoom only while focus mode is active.
- UI remains usable across 16:9 and tall phone aspect ratios, including Android safe areas.
- Test runs with multi-touch enabled and at reduced frame rate without stuck inputs.

## Known source-derived tuning baseline

- Ground movement acceleration: 140; ground max velocity: 80; ground friction: 20.
- Air acceleration: 50; air max velocity: 30; air friction: 4.
- Camera sensitivity: 7; smoothing: 3; vertical clamp: -30 to 90 degrees.
- Gravity: (0, -10, 0); sticking force: 0.1.
- Focus distance: 1.1 to 4; focus angle: 15 to 50; zoom speed: 6.

Treat these as serialized desktop values. Do not assume they will feel correct on a touchscreen; tune only after the test scene runs on a phone.

## Not yet confirmed

- Exact serialized jump height, duration, and animation-curve mapping.
- Exact action-to-callback pairing for every PlayerInput event, including the time/watch controls.
- Runtime switching/activation behavior for the separate Focus PlayerInput.
- Whether the original game has a valid Android-compatible build pipeline or project source. The supplied archive is a compiled Windows player build, not an editable Unity project.

## Next implementation milestone

Create the standalone Unity test scene and validate the controls above. Only after the test scene passes should the neutral control bridge be integrated with any permitted neutral gameplay code. No APK is claimed until an Android build is actually produced and installed.
