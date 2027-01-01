# Android touch input mapping

## Verified input-action findings

The decompiled `InputActions` source embeds the original Input System action asset. Its actual bindings show:

| Action | Existing bindings | Finding |
|---|---|---|
| `Player.Move` | `<Gamepad>/leftStick`, D-pad, keyboard, joystick, XR axis | No direct touchscreen joystick binding. |
| `Player.Look` | `<Gamepad>/rightStick`, `<Pointer>/delta` in Keyboard&Mouse and Touch groups, joystick hat | Pointer delta is already associated with the Touch control scheme. |
| `Player.MouseDelta` | `<Pointer>/delta` | Pass-through pointer delta. |
| `Player.Jump` | `<Keyboard>/space` | No gamepad or touch binding in the original action definition. |
| `Player.Interact` | `<Keyboard>/e` | No gamepad or touch binding in the original action definition. |
| `Player.Pause` | `<Keyboard>/escape` | No gamepad or touch binding in the original action definition. |
| `Player.Throw` | `<Keyboard>/q` | No gamepad or touch binding in the original action definition. |
| `Player.RMB` | `<Mouse>/rightButton` | Binding groups include Keyboard&Mouse, Gamepad, Touch, Joystick and XR, but the path remains a mouse button. |

The declared Touch control scheme lists `<Touchscreen>` as its device. This does not automatically make virtual Gamepad controls available when the PlayerInput component is restricted to the Touch scheme.

## Important integration caveat

The recovered code shows two input-related paths:

- `InputProvider` lazily creates a new `InputActions` wrapper and enables its asset.
- `PlayerSystems` also contains serialized `PlayerInput` components for world and focused input.

The available metadata does not yet prove whether the PlayerInput components use the same action asset instance, how their control schemes are selected, or whether their binding masks constrain the wrapper's actions.

Therefore, adding virtual Gamepad bindings to the InputProvider asset alone is not yet proven to drive every original input consumer. The existing `MobileInputBindings.cs` remains an integration scaffold and must not be considered validated.

## Candidate Android approaches

1. **Native Touch scheme:** use touchscreen pointer delta for camera look and implement a dedicated touch joystick/button bridge that writes into the actual actions used by the gameplay systems.
2. **Virtual Gamepad scheme:** use Unity Input System `OnScreenStick` and `OnScreenButton`, but only after confirming that the relevant PlayerInput and InputProvider actions accept the virtual Gamepad device and do not filter it out under the Touch scheme.

The next implementation decision depends on tracing the PlayerInput action asset, control-scheme selection, and Zenject binding for InputProvider.

## Scene evidence and limitations

The metadata scan found:

- `Player` with a `CharacterController`.
- `Player / Main Camera` with Camera and AudioListener.
- `Player / GameLogic`.
- `UI / PauseCanvas`.
- A separate `Poses / Shop / Main Camera`, which should not be confused with the player camera.

The automated component-reference resolver did not resolve the complete component list for the relevant objects. The scene hierarchy report is partial evidence, not a complete recovered scene.

## Status

The bindings above were read from the decompiled action asset. No mobile input implementation has yet been compiled in Unity, connected to the recovered scene, or tested on Android. No APK is produced by this step.

## Dependency-injection findings (inspection run 10)

The decompiled installers provide these verified details:

- `ProjectInstaller.InstallBindings()` registers `InputProvider` with `BindInterfacesAndSelfTo<InputProvider>().AsSingle().NonLazy()`. It is a project-scope singleton and is instantiated eagerly by Zenject.
- `MainInstaller.InstallBindings()` registers `PlayerSystems` from the scene hierarchy as a singleton. It does not register or construct the two `PlayerInput` components explicitly; those are serialized fields on the scene's `PlayerSystems` component.
- `InputProvider` creates its own `InputActions` wrapper on first access and enables it.
- `FocusedMovement` receives `InputProvider` by Zenject field injection and reads `InputActions.Focused.Scroll` directly.
- `PlayerSystems.WorldInput` exposes the serialized world `PlayerInput`, and its pause/world-input methods call `DeactivateInput()` and `ActivateInput()` on that component.

This confirms that the project-level provider is available for injection, but it does **not** prove that the serialized `PlayerInput` components share the provider's `InputActionAsset`. Nor does it reveal their serialized action-asset references or control-scheme settings. The current mobile binding scaffold must therefore not assume that modifying `InputProvider.InputActions` also changes the actions read by the PlayerInput components or their Unity Events.

### Next verification target

Inspect the serialized scene/prefab data for both `PlayerInput` components: action asset reference, default control scheme, notification behavior, and Unity Event action hookups. Then choose a bridge that targets the exact action instances consumed by movement, look, jump, and interaction. Avoid implementing virtual-gamepad bindings until the binding-mask/control-scheme behavior is known.
