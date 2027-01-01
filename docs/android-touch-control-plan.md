# Android touch-control adaptation plan

Status: analysis/design only. This document does not claim an Android build or APK exists.

## Confirmed scene/input structure

- The neutral scene hierarchy contains a `Player` GameObject (path ID 2705) with a `CharacterController`, and its child `Main Camera` (path ID 2704).
- A separate `Focus` GameObject contains another `UnityEngine.InputSystem.PlayerInput` (component path ID 10024).
- The `Player` GameObject contains the primary `PlayerInput` (component path ID 10039).
- `PlayerSystems` (component path ID 10128) references the primary PlayerInput in its `_worldInput` field. Its `_focusedInput` serialized field is null in the inspected instance. This does not mean the separate Focus PlayerInput is absent.
- Both PlayerInput components serialize the same input-actions asset GUID, but their event/callback wiring differs.

## Input behavior confirmed from neutral gameplay code

| Existing action | Current binding/behavior | Android adaptation |
|---|---|---|
| `Player.Move` | Gamepad left stick and keyboard movement | Virtual left joystick; bind to the existing Gamepad left-stick path or feed a normalized Vector2 directly. |
| `Player.Look` | Pointer delta and Gamepad right stick | Right-side drag region; use pointer delta or a virtual right stick. |
| `Player.Jump` | Keyboard Space; JumpHandler reacts to action start | Add a dedicated on-screen jump action/binding. |
| `Player.Interact` | Keyboard E; Raycaster callback | On-screen contextual interact button; show only when an interactable target is available. |
| `Player.LMB` | Mouse left button; callbacks include raycast/art-camera handlers | Tap action in the appropriate interaction context. |
| `Player.RMB` | Mouse right button; callbacks include focus/mouse-look behavior | Hold/press action on a configurable right-side button; preserve started/canceled semantics. |
| `Player.Pause` | Keyboard Escape | On-screen pause button. |
| `Player.Throw` | Keyboard Q | On-screen contextual action button, only where the neutral gameplay flow requires it. |
| `Focused.Scroll` | Mouse wheel; FocusedMovement reads float scroll | Vertical swipe or two-button zoom control while focus mode is active. |
| Time toggle | StopTime.ToggleTime checks performed, pause state, and watch ownership | Dedicated on-screen time control, gated by the same state checks. |
| Watch animation | Watch.PlayAnimation uses started/canceled to begin/stop the animation | Press-and-hold control; preserve both press and release events. |

## Important implementation constraints

1. Do not assume a Touch control scheme will accept virtual Gamepad controls. Unity Input System binding masks can filter those controls. Verify the active PlayerInput control scheme before choosing the virtual joystick implementation.
2. Prefer explicit touch bindings/actions for jump, interact, pause, throw, and contextual taps because the inspected bindings are keyboard/mouse-only.
3. Preserve action phases. Several callbacks distinguish `started`, `performed`, and `canceled`; a simple one-shot click can break hold behavior.
4. Keep movement, look, and interaction controls separate so a drag intended for camera look does not also activate a tap action.
5. Test portrait/landscape layout, safe areas, multi-touch, pause transitions, focus-mode transitions, and low-frame-rate input.
6. Do not implement or restore explicit/sexual gameplay content. This plan covers neutral movement, camera, UI, and time-control mechanics only.

## Recommended first Android control layout

- Bottom-left: floating movement joystick.
- Right half: camera-look drag surface.
- Lower-right cluster: jump, contextual interact, and primary tap/hold action.
- Upper-right: pause and time-control buttons.
- Focus mode: replace or repurpose the contextual cluster with zoom and focus interaction controls.

## Validation checklist before implementation

- Confirm the runtime PlayerInput control scheme and binding mask.
- Confirm which callbacks are attached to each PlayerInput instance without inspecting unrelated explicit-content systems.
- Confirm whether the Focus PlayerInput is activated/deactivated by neutral focus-mode code.
- Build a small input-only Android test scene before attempting a full game adaptation.

## Serialized callback wiring observed

The two PlayerInput instances are not interchangeable:

- Focus PlayerInput (component 10024): serialized callbacks include `FocusedRaycaster.InteractWithCurrent`, `FocusedMovement.OnRMB`, `CursorGraphic.OnRMB`, and `PauseManager.OnPauseButton`.
- Player PlayerInput (component 10039): serialized callbacks include `JumpHandler.OnJump`, `ArtCamera.OnLMB`, `Raycaster.InteractWithCurrent`, `StopTime.ToggleTime`, `Watch.PlayAnimation`, and `ScreenEffects.ToggleTimeStopEffects`.

These callback names were read from serialized PlayerInput data. They identify event wiring, but do not by themselves establish every runtime condition or prove that each callback should be exposed as a permanent visible button. The Android UI should call the same neutral gameplay actions only in their valid context.
