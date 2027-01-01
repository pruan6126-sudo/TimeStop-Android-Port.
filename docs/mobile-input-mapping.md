# Android touch input mapping

## Evidence from the recovered input actions

The decompiled `InputActions` asset already binds:

- `Player.Move` to `<Gamepad>/leftStick`.
- `Player.Look` to `<Gamepad>/rightStick` and `<Pointer>/delta` (the latter includes the Touch binding group).
- `Player.Jump` only to the Space key.
- `Player.Interact` only to E.
- `Player.Pause` only to Escape.
- `Player.Throw` only to Q.
- `Player.LMB` and `Player.RMB` to mouse buttons. The RMB binding advertises multiple control-scheme groups, but its actual path is still the mouse right button.

This means the cleanest first compatibility layer is to reuse the existing gamepad actions through Unity Input System's virtual on-screen gamepad controls.

## Runtime binding helper

`reconstruction/Assets/Scripts/Mobile/MobileInputBindings.cs` adds missing gamepad bindings to the recovered player actions at runtime. It does not replace movement, camera, jump, interaction, or time logic. It only maps virtual gamepad controls to the existing action names.

| On-screen control | Virtual gamepad path | Existing action |
|---|---|---|
| Left virtual stick | `<Gamepad>/leftStick` | Move |
| Right virtual stick | `<Gamepad>/rightStick` | Look |
| Jump button | `<Gamepad>/buttonSouth` | Jump |
| Interact button | `<Gamepad>/buttonWest` | Interact |
| Pause button | `<Gamepad>/start` | Pause |
| Throw button | `<Gamepad>/rightShoulder` | Throw |
| Primary click button | `<Gamepad>/leftTrigger` | LMB |
| Secondary / hold button | `<Gamepad>/rightTrigger` | RMB and RMBHold |

## Unity scene setup (once a recoverable project exists)

1. Ensure the Unity Input System package and its On-Screen Controls are available.
2. Add `MobileInputBindings` to an object in the player scene that is covered by the existing Zenject scene/container setup. It requires the existing `InputProvider` binding.
3. Add two `OnScreenStick` components to the mobile HUD. Set their control paths to `<Gamepad>/leftStick` and `<Gamepad>/rightStick`.
4. Add `OnScreenButton` components for the paths in the table above.
5. Keep the HUD out of the central camera area and test multi-touch: movement and camera look must work simultaneously.
6. Check safe areas, aspect ratios, touch cancellation, and whether UI buttons block camera-look drags.

Do not add these components to the original scene until the recovered scene and Zenject bindings have been validated.

## Scene evidence and limitations

The metadata scan found a `Player` GameObject with a `CharacterController`, and a `Main Camera` under `Player`. It also found another `Main Camera` under `Poses / Shop`, which is likely a separate scene/context and must not be confused with the player camera. A `GameLogic` object is a child of `Player`.

The automated component-reference resolver did not resolve the component list for the relevant objects. Therefore, the report does **not** prove that these objects have only the listed components, nor does it establish all serialized references.

## Status

This is a source-level compatibility scaffold and a documented mapping. It has not been compiled in Unity, attached to a recovered scene, or tested on Android. No APK is produced by this step.
