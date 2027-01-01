# Touch input helpers — standalone prototype

This folder contains two small Unity UI input components for a neutral Android control test. They are source scaffolding only: they have not been compiled in Unity or tested on a device.

## Files

- `TouchLookSurface.cs`: captures one pointer that begins on the look region and emits per-drag pixel deltas. Other fingers are ignored until the active pointer is released.
- `TouchPinchZoom.cs`: captures two pointers and emits the change in distance between them. Positive values mean spreading fingers; negative values mean pinching inward.

## Unity setup

1. Use a clean Unity 2022.1.23f1 project and install/enable the Input System package.
2. Create a Canvas with a Graphic Raycaster and an EventSystem using InputSystemUIInputModule.
3. Add a transparent UI Image over the right-side look region. Keep Raycast Target enabled and attach `TouchLookSurface`.
4. Add another transparent Image for focus-mode zoom and attach `TouchPinchZoom`. Enable this region only while focus mode is active.
5. Ensure visible buttons and the joystick are above these surfaces in the Canvas hierarchy so they receive their own pointer events.
6. In the Inspector, wire `TouchLookSurface.OnDelta` to a prototype camera-look receiver and `TouchPinchZoom.OnPinchDelta` to a focus-zoom receiver. Do not wire either directly to the original game until the exact runtime InputAction instance and phase requirements are confirmed.

## Important integration notes

- `TouchLookSurface` emits screen-space pixel deltas. A receiver must scale them for the device and frame rate; do not assume desktop mouse sensitivity will feel right.
- `ConsumeDelta()` is available if a receiver prefers polling. It returns the accumulated delta and clears the buffer.
- `TouchPinchZoom` emits distance change in screen pixels, not a normalized zoom amount. The receiver should convert the value to the target zoom convention and clamp the final camera distance.
- Add a separate floating `OnScreenStick` for movement only after confirming the test action asset accepts virtual Gamepad input.
- Use an explicit test-only Input Action asset for Jump, Interact, and Pause. The prototype bindings in the design document are not original game bindings.
- Keep the pause UI independent of gameplay `Update()` so it remains usable while `Time.timeScale` is zero.

## Validation checklist

- [ ] Drag on the look surface emits delta; taps elsewhere do not.
- [ ] A second finger does not steal an active look pointer.
- [ ] Releasing/canceling a pointer does not leave a stuck input.
- [ ] Pinch emits positive delta when spreading and negative delta when pinching.
- [ ] Pinch input is disabled outside focus mode.
- [ ] Buttons and joystick do not get blocked by the transparent gesture surfaces.
- [ ] Test at multiple aspect ratios and with Android safe areas.
- [ ] Compile in the target Unity version and test on a physical Android device.

No APK, recovered scene, or connection to the original game's runtime is claimed by these files.
