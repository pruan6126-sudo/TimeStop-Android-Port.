# Touch input helpers — standalone prototype

This folder contains small Unity UI input components for a neutral Android control test. They are source scaffolding only: they have not been compiled in Unity or tested on a device.

## Files

- `TouchLookSurface.cs`: captures one pointer that begins on the look region and emits per-drag pixel deltas.
- `TouchLookReceiver.cs`: converts those deltas into yaw on a player/root transform and pitch on a camera pivot.
- `TouchPinchZoom.cs`: captures two pointers and emits the change in distance between them.
- `TouchPinchZoomReceiver.cs`: converts pinch pixels into a clamped camera distance.
- `SafeAreaFitter.cs`: resizes a UI root to the current Android safe area, including orientation/size changes.
- `PrototypeFocusModeController.cs`: toggles the dedicated pinch-zoom gesture surface with a test-only Focus action.
- `PrototypeRaycastInteractor.cs`: performs a center-screen camera raycast when the Interact action is routed to it.
- `PrototypeInteractable.cs`: base class for neutral scene objects that respond to raycast interaction.
- `PrototypeToggleInteractable.cs`: ready-to-use example that toggles a separate target object when activated.
- `PrototypePlayerMotor.cs`: standalone CharacterController movement, gravity, and jump driven by test Input Actions references.
- `PrototypeActionRouter.cs`: routes pause input and controls the pause panel/time scale.
- `PrototypeSceneEventBinder.cs`: connects look, pinch and neutral interaction events.
- `PrototypePauseResumeButton.cs`: connects the pause panel Resume button.

## Touch layout specification

See [Mobile touch-control layout](docs/touch-control-layout.md) for the landscape Canvas layout, safe-area guidance, test-only Input System mappings, and acceptance checklist.

## Unity setup

1. Open the `prototype` folder as a Unity project using Unity 2022.1.23f1. Let Unity resolve the packages listed in `Packages/manifest.json`.
2. In Project Settings → Player → Other Settings, set Active Input Handling to **Input System Package (New)** or **Both**, then restart the Editor if prompted.
3. Run **Tools → Android Prototype → Generate Input Action References**.
4. Run **Tools → Android Prototype → Build Neutral Test Scene**. This creates `Assets/Scenes/AndroidTouchPrototype.unity`, assembles a ground/player/camera, virtual joystick and buttons, camera-look and focus-pinch surfaces, a neutral interactable prop, and a pause/resume panel. It also adds the scene to Build Settings.
5. Run **Tools → Android Prototype → Configure Android Player** to apply landscape, ARM64, IL2CPP and minimum Android API 23 settings.
6. Press Play in the Editor to inspect the scene and test keyboard fallback (WASD, Space, E, Escape and F). The generated look surface accepts mouse input for Editor testing.

The generated scene is a standalone neutral control sandbox, not a recovered original game scene or connection to the original game's runtime.

<!-- Legacy manual assembly notes below -->

1. Open the `prototype` folder as a Unity project using Unity 2022.1.23f1. Let Unity resolve the packages listed in `Packages/manifest.json`.
2. In Project Settings → Player → Other Settings, set Active Input Handling to **Input System Package (New)** or **Both**, then restart the Editor if prompted.
3. Create a Canvas with a Graphic Raycaster and an EventSystem using InputSystemUIInputModule. Add a full-screen SafeArea child with `SafeAreaFitter` and place controls under it.
4. Add a transparent UI Image over the right-side look region. Keep Raycast Target enabled and attach `TouchLookSurface`. For mouse testing in the Editor, disable `Require Touch On Device`; leave it enabled for the intended touch-only surface on Android.
5. Add a separate transparent Image for focus-mode zoom and attach `TouchPinchZoom`. Add `PrototypeFocusModeController` to an always-active scene object, assign its Focus action and the pinch-surface GameObject, then connect the Focus UI button to the same virtual Gamepad right-shoulder path. The controller enables/disables the pinch surface when focus mode is toggled.
6. Create a camera rig with a yaw root and a pitch pivot. Attach `TouchLookReceiver` to a scene object, assign both transforms, then connect the look surface's `OnDelta` event to `TouchLookReceiver.ApplyDelta`.
7. For focus zoom, assign the camera transform to `TouchPinchZoomReceiver` and connect `OnPinchDelta` to `ApplyPinchDelta`.
8. Keep visible buttons and the joystick above the gesture surfaces in the Canvas hierarchy so they receive their own pointer events.
9. Add `PrototypeRaycastInteractor` to an always-active scene object and assign the player camera. Connect `PrototypeActionRouter`'s `On Interact` event to `PrototypeRaycastInteractor.TryInteract`. Derive simple neutral test props from `PrototypeInteractable` and configure their `On Interacted` UnityEvent in the Inspector.

## Movement and joystick

For the first isolated test, use Unity's `OnScreenStick` with control path `<Gamepad>/leftStick`. Open this `prototype` folder directly in Unity Hub. The project shell pins Unity 2022.1.23f1 and declares Input System 1.4.4 plus UGUI 1.0.0. Unity will generate its local Library and package lock on first open. Use the included `Assets/Input/PrototypeControls.inputactions` asset: its `Gameplay` map contains Move, Jump, Interact, Pause, and Focus actions, with Gamepad and Keyboard&Mouse schemes. The keyboard fallback uses WASD, Space, E, Escape, and F for Editor testing. The motor/router/focus scripts consume InputActionReference objects directly; no PlayerInput component is required.

Add `PrototypePlayerMotor` to the player object with a `CharacterController`. Assign the `Move` (Vector2) and `Jump` (Button) actions from `PrototypeControls` through the two Input Action Reference fields. Set Movement Reference to the player yaw root so forward/sideways movement follows camera heading. The script uses prototype tuning defaults (5 m/s speed, 22 m/s² acceleration, gravity 20 m/s², 1.4 m jump height); these are not recovered original-game values. Do not attach this motor to the original game until its movement hierarchy and runtime wiring are reconstructed and validated.

Add `PrototypeActionRouter` to a persistent scene object. Assign the `Interact` and `Pause` Button actions from `PrototypeControls` and optionally a pause-panel GameObject. Connect `On Interact` to the neutral interaction behavior you want to test. The pause action toggles the panel and sets `Time.timeScale` to 0/1; keep the router outside the pause panel so it remains active while paused. This is a standalone test helper, not a recovered original pause implementation.

## Input Action reference assets

After Unity imports the project, run **Tools → Android Prototype → Generate Input Action References**. The utility creates persistent assets under `Assets/Input/References` for `Move`, `Jump`, `Interact`, `Pause`, and `Focus`. Assign these assets to the corresponding `InputActionReference` fields on the motor, router, and focus controller. Existing reference assets are preserved when the menu is run again.

The scene builder consumes these reusable references to assemble a neutral test scene. Neither utility builds an APK.

## Android build baseline

An Editor utility is included at `Assets/Editor/AndroidPlayerConfigurator.cs`. After opening the project in Unity 2022.1.23f1, run **Tools → Android Prototype → Configure Android Player** to apply the prototype's baseline: landscape orientation, ARM64, IL2CPP, and minimum Android API 23. This changes Player Settings only; it does not install the Android toolchain or create an APK.

In Unity Hub, install **Android Build Support**, including **Android SDK & NDK Tools** and **OpenJDK**. Before attempting a build, confirm Unity recognizes the Android module, the generated scene compiles, and the scene is included in Build Settings. An APK has not been built or tested yet.

## Neutral interaction setup

For a test object, attach `PrototypeToggleInteractable` to a GameObject with a Collider and assign a separate target object (for example, a door visual or lamp). Each valid raycast interaction toggles that target. You can also derive your own component from `PrototypeInteractable` and configure its inherited `On Interacted` event in the Inspector. The raycaster ignores trigger colliders and only interacts with objects on the selected layer mask.

## Tuning

- `TouchLookReceiver` starts at 0.12 degrees per pixel. This is a prototype default, not a measured device setting. Adjust it on the phone.
- Pitch is clamped to -30° through 80° by default.
- `TouchPinchZoomReceiver` starts at 180 pixels per world unit and clamps distance to 1.1–4 units. These are test defaults; validate the camera rig and adjust.
- If spreading fingers should move the camera out rather than in, toggle `Spreading Moves Camera Out`.

## Validation checklist

- [ ] Drag on the look surface emits delta; taps elsewhere do not.
- [ ] A second finger does not steal an active look pointer.
- [ ] Releasing/canceling a pointer does not leave a stuck input.
- [ ] Camera yaw and pitch respond in the expected directions and remain clamped.
- [ ] Pinch emits positive delta when spreading and negative delta when pinching.
- [ ] Pinch changes camera distance in the intended direction and remains clamped.
- [ ] Pinch input is disabled outside focus mode.
- [ ] Buttons and joystick do not get blocked by transparent gesture surfaces.
- [ ] Test at multiple aspect ratios and with Android safe areas.
- [ ] Compile in the target Unity version and test on a physical Android device.

The Editor utility can generate a neutral playable control sandbox, but the generated scene still needs to be opened, compiled and tested in Unity. No APK or connection to the original game's runtime is claimed.
