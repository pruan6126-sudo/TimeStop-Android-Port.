# Mobile touch-control layout (prototype)

This document defines the first playable touch layout for the neutral mechanics prototype. It is a prototype specification, not a recovered original scene and not a claim that the original game is already running on Android.

## 1. Canvas and safe area

- Use a Screen Space - Overlay Canvas with a Canvas Scaler set to Scale With Screen Size.
- Reference resolution: 1920 × 1080, Match: 0.5.
- Put gameplay controls under a SafeArea root. Anchor the root to the device safe area so controls avoid camera cutouts, rounded corners, and system gesture regions.
- Configure the EventSystem with the Unity Input System UI Input Module.
- Test both landscape orientations. The layout below assumes landscape.

## 2. Control regions

| Control | Anchor / region | Prototype action |
|---|---|---|
| Move joystick | Bottom-left, about 8% from left and 10% from bottom; 190–230 px visual diameter at reference scale | Virtual Gamepad left stick |
| Look surface | Full screen behind buttons, excluding joystick and action-button hit areas | Drag delta drives camera yaw/pitch |
| Jump | Bottom-right, above bottom safe-area edge; 105–125 px | Virtual Gamepad buttonSouth |
| Interact | Right side, slightly above Jump; 90–110 px | Virtual Gamepad buttonWest |
| Pause | Top-right, inside safe area; 70–85 px | Virtual Gamepad start |
| Focus mode | Dedicated button; `<Gamepad>/rightShoulder` | Enables/disables the focus gesture surface |
| Focus zoom | Two-finger pinch on focus gesture region | Pinch delta drives focus camera distance |

These are newly chosen prototype mappings. They are not asserted to be the original game's bindings.

## 3. Unity Input System setup

Set Active Input Handling to Input System Package (New) or Both under Project Settings → Player → Other Settings, then restart Unity if prompted. Use the included `Assets/Input/PrototypeControls.inputactions` asset for the standalone prototype. Do not edit or replace the recovered game's generated InputActions.cs based on assumptions.

The included Gameplay action map contains:

- Move — Value / Vector2, binding <Gamepad>/leftStick.
- Jump — Button, binding <Gamepad>/buttonSouth.
- Interact — Button, binding <Gamepad>/buttonWest.
- Pause — Button, binding <Gamepad>/start.
- Look — Value / Vector2, binding <Pointer>/delta for desktop testing; on Android, use the TouchLookSurface event path described below.

Add Unity UI's OnScreenStick component to the joystick and set its Control Path to <Gamepad>/leftStick.

Add an OnScreenButton component to each action button:
- Jump: <Gamepad>/buttonSouth
- Interact: <Gamepad>/buttonWest
- Pause: <Gamepad>/start

The prototype motor/router/focus controller read InputActionReference objects directly, so a PlayerInput component is not required. The actions are enabled by the components that consume them. If you add PlayerInput for another reason, ensure its binding mask does not exclude Gamepad controls; On-Screen Controls emulate Gamepad controls even on a touchscreen.

## 4. Camera look and focus zoom

- Add TouchLookSurface to a transparent, raycastable UI image covering the look region.
- Connect its OnDelta event to TouchLookReceiver.ApplyDelta.
- Assign the player yaw transform and camera pitch pivot in TouchLookReceiver.
- Add TouchPinchZoom to the focus gesture region and connect OnPinchDelta to TouchPinchZoomReceiver.ApplyPinchDelta.
- Assign the focus pivot/camera transform in TouchPinchZoomReceiver.
- Avoid overlapping raycast targets that prevent the joystick or buttons from receiving pointer events. Use Canvas sorting and sibling order deliberately.

## 5. Initial tuning

Start with the script defaults, then tune on the actual device:
- Look sensitivity: 0.12 degrees per pixel.
- Pinch zoom: 180 pixels per distance unit.
- Focus camera distance: 1.1 to 4.0 units.

These are prototype starting values, not recovered original values. The original neutral source uses its own mouse sensitivity and focus-distance settings; touch tuning must be tested independently.

## 6. Acceptance checks

- Joystick returns to zero when released or when the touch is interrupted.
- Dragging in the look region rotates the camera without moving the joystick.
- Holding Jump produces one press and release, not repeated synthetic taps.
- Interact and Pause trigger only their own actions.
- Interact raycasts from the center of the player camera and invokes only an enabled neutral `PrototypeInteractable` target.
- Pause remains usable when gameplay time is paused; avoid relying on scaled-time animations for the pause UI.
- Pinch zoom works with two fingers and does not steal joystick/button touches.
- Controls remain inside safe areas at common 16:9 and taller phone aspect ratios.
- Test simultaneous movement + look + jump, and verify behavior under reduced frame rate.

## 7. Current limitations

- The prototype scripts have been committed, but they have not yet been compiled or run in Unity.
- This repository still does not contain a recovered editable Unity project, a reconstructed scene, or an Android APK.
- The current work defines reusable touch components and setup instructions. Integration into a Unity scene, action asset creation, device testing, and Android build configuration remain future steps.
