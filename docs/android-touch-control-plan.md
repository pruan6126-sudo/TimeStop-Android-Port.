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
| `Focused.Scroll` | Mouse wheel; FocusedMovement reads float scroll | Pinch gesture converted to signed zoom input while focus mode is active. |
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

## Serialized callback wiring observed

The two PlayerInput instances are not interchangeable:

- Focus PlayerInput (component 10024): serialized callbacks include `FocusedRaycaster.InteractWithCurrent`, `FocusedMovement.OnRMB`, `CursorGraphic.OnRMB`, and `PauseManager.OnPauseButton`.
- Player PlayerInput (component 10039): serialized callbacks include `JumpHandler.OnJump`, `ArtCamera.OnLMB`, `Raycaster.InteractWithCurrent`, `StopTime.ToggleTime`, `Watch.PlayAnimation`, and `ScreenEffects.ToggleTimeStopEffects`.

These callback names were read from serialized PlayerInput data. They identify event wiring, but do not by themselves establish every runtime condition or prove that each callback should be exposed as a permanent visible button. The Android UI should call the same neutral gameplay actions only in their valid context.

## Neutral gameplay implementation details confirmed from decompiled scripts

- `Movement.Update()` reads `Player.Move` as a `Vector2`, converts it to a local horizontal direction, transforms it by the player's transform, and sends the resulting horizontal plus vertical velocity through `CharacterController.Move`. Ground and air use separate friction, acceleration, and maximum-velocity fields. The Android joystick should therefore provide a normalized 2D vector to the existing action rather than directly translating the Player transform.
- `MouseLook.Update()` reads `Player.Look` as a `Vector2`. Rotation accumulates X/Y deltas, multiplies each by `_sensitivity * 0.01`, clamps the angles, and optionally smooths the result. A touch-look surface should provide per-frame pointer/touch delta, not absolute screen coordinates. Sensitivity and smoothing need device testing because the original values were authored for pointer input.
- `JumpHandler.OnJump()` reacts to the action's `started` phase. The jump only begins when `CharacterController.isGrounded` is true and follows the serialized animation curve, height, and duration. A mobile jump button should emit a press/start event; it should not continuously invoke Jump while held.
- `PauseManager.OnPauseButton()` toggles pause on `performed`. Pause sets `Time.timeScale = 0`; unpause restores it to 1. Mobile pause UI must remain operable while the game is paused and should not depend on a gameplay Update loop.
- `StopTime.ToggleTime()` toggles the time manager on `performed`, only if the game is not paused and the current save reports that the player has the watch.
- `Watch.PlayAnimation()` has distinct `started` and `canceled` behavior: it begins the watch animation/audio on press and stops the animation on release. This callback is separate from the performed-phase time toggle, so preserve the phases separately.
- `FocusedMovement` changes camera distance using the sign of the scroll value and clamps movement between its configured minimum and maximum distances. A mobile pinch gesture can be converted to a signed zoom delta, but should only be active while focus mode is active.

## Serialized tuning values extracted in workflow run 22

The following values were decoded from the neutral component data in scene `level1`. They are the serialized values, not recommended mobile defaults.

| Component | Field order from source | Serialized value |
|---|---|---:|
| Movement | `_friction` | 20 |
| Movement | `_acceleration` | 140 |
| Movement | `_maxVelocity` | 80 |
| Movement | `_airFriction` | 4 |
| Movement | `_airAcceleration` | 50 |
| Movement | `_airMaxVelocity` | 30 |
| MouseLook | `_sensitivity` | 7 |
| MouseLook | `_smoothing` | 3 |
| MouseLook | `_minX` / `_maxX` | -360 / 360 |
| MouseLook | `_minY` / `_maxY` | -30 / 90 |
| Gravity | `_gravity` | (0, -10, 0) |
| Gravity | `_stickingForce` | 0.1 |
| FocusedMovement | `_minDistance` / `_maxDistance` | 1.1 / 4 |
| FocusedMovement | `_minAngle` / `_maxAngle` | 15 / 50 |
| FocusedMovement | `_speed` | 6 |

The JumpHandler data includes a serialized animation curve and additional values; its exact `_jumpHeight` and `_jumpDuration` offsets have not yet been independently mapped, so they are intentionally not guessed. The MouseLook serialized mode and smoothing flag also need field-offset confirmation before being documented as exact settings.

## Implementation implications

1. Use a virtual joystick that writes into the existing `Player.Move` action, or a dedicated touch Vector2 action that the movement script reads. Do not move the character directly from the UI.
2. Feed touch-drag deltas into `Player.Look`; keep the look surface separate from tap/hold buttons to avoid accidental interactions.
3. Implement jump as a single start/press event, pause as a performed/toggle event, and watch animation as a press/release pair.
4. Keep the time toggle gated by the existing watch-ownership and pause checks.
5. For focus zoom, convert pinch-distance change to a signed value and apply it only while focus mode is active.
6. Tune mobile sensitivity from the extracted baseline rather than inventing unrelated movement or camera constants. Keep the original serialized values available as a reference.
