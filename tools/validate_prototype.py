#!/usr/bin/env python3
"""Static validation for the standalone Android touch prototype.

This does not compile Unity C# or replace an Editor/device test.
"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "prototype/Assets/Input/PrototypeControls.inputactions"
MANIFEST = ROOT / "prototype/Packages/manifest.json"
PROJECT_VERSION = ROOT / "prototype/ProjectSettings/ProjectVersion.txt"
SCRIPTS = ROOT / "prototype/Assets/Scripts"
EDITOR_SCRIPTS = ROOT / "prototype/Assets/Editor"

REQUIRED_ACTIONS = {
    "Move": ("Value", "Vector2", "<Gamepad>/leftStick"),
    "Jump": ("Button", "Button", "<Gamepad>/buttonSouth"),
    "Interact": ("Button", "Button", "<Gamepad>/buttonWest"),
    "Pause": ("Button", "Button", "<Gamepad>/start"),
    "Focus": ("Button", "Button", "<Gamepad>/rightShoulder"),
}
REQUIRED_SCRIPTS = {
    "PrototypePlayerMotor.cs": "class PrototypePlayerMotor",
    "PrototypeActionRouter.cs": "class PrototypeActionRouter",
    "TouchLookSurface.cs": "class TouchLookSurface",
    "TouchLookReceiver.cs": "class TouchLookReceiver",
    "TouchPinchZoom.cs": "class TouchPinchZoom",
    "TouchPinchZoomReceiver.cs": "class TouchPinchZoomReceiver",
    "SafeAreaFitter.cs": "class SafeAreaFitter",
    "PrototypeFocusModeController.cs": "class PrototypeFocusModeController",
    "PrototypeRaycastInteractor.cs": "class PrototypeRaycastInteractor",
    "PrototypeInteractable.cs": "class PrototypeInteractable",
    "PrototypeToggleInteractable.cs": "class PrototypeToggleInteractable",
    "PrototypeSceneEventBinder.cs": "class PrototypeSceneEventBinder",
    "PrototypePauseResumeButton.cs": "class PrototypePauseResumeButton",
}


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    if not MANIFEST.is_file() or not PROJECT_VERSION.is_file():
        fail("Unity project shell is missing Packages/manifest.json or ProjectSettings/ProjectVersion.txt")
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"Unity package manifest is invalid: {exc}")
    dependencies = manifest.get("dependencies", {})
    if dependencies.get("com.unity.inputsystem") != "1.4.4":
        fail("Unity project must pin Input System 1.4.4")
    if dependencies.get("com.unity.ugui") != "1.0.0":
        fail("Unity project must pin UGUI 1.0.0")
    if "2022.1.23f1" not in PROJECT_VERSION.read_text(encoding="utf-8"):
        fail("Unity project version must be 2022.1.23f1")

    if not ASSET.is_file():
        fail(f"missing Input Actions asset: {ASSET.relative_to(ROOT)}")
    try:
        asset = json.loads(ASSET.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"Input Actions JSON is invalid: {exc}")

    maps = {item.get("name"): item for item in asset.get("maps", [])}
    gameplay = maps.get("Gameplay")
    if gameplay is None:
        fail("Input Actions asset has no Gameplay map")
    actions = {item.get("name"): item for item in gameplay.get("actions", [])}
    bindings = gameplay.get("bindings", [])
    for name, (expected_type, expected_control, expected_path) in REQUIRED_ACTIONS.items():
        action = actions.get(name)
        if action is None:
            fail(f"missing Gameplay action: {name}")
        if action.get("type") != expected_type:
            fail(f"{name} has type {action.get('type')}, expected {expected_type}")
        if action.get("expectedControlType") != expected_control:
            fail(f"{name} has wrong expectedControlType")
        if not any(b.get("action") == name and b.get("path") == expected_path for b in bindings):
            fail(f"{name} is missing binding {expected_path}")

    for filename, marker in REQUIRED_SCRIPTS.items():
        path = SCRIPTS / filename
        if not path.is_file():
            fail(f"missing C# script: {path.relative_to(ROOT)}")
        source = path.read_text(encoding="utf-8")
        if marker not in source:
            fail(f"{filename} does not declare {marker}")

    desktop_bindings = {
        ("Move", "<Keyboard>/w"),
        ("Move", "<Keyboard>/s"),
        ("Move", "<Keyboard>/a"),
        ("Move", "<Keyboard>/d"),
        ("Jump", "<Keyboard>/space"),
        ("Interact", "<Keyboard>/e"),
        ("Pause", "<Keyboard>/escape"),
        ("Focus", "<Keyboard>/f"),
    }
    available = {(b.get("action"), b.get("path")) for b in bindings}
    missing_desktop = desktop_bindings - available
    if missing_desktop:
        fail(f"missing desktop test bindings: {sorted(missing_desktop)}")
    schemes = {item.get("name") for item in asset.get("controlSchemes", [])}
    if not {"Gamepad", "Keyboard&Mouse"}.issubset(schemes):
        fail("expected Gamepad and Keyboard&Mouse control schemes")

    android_config = EDITOR_SCRIPTS / "AndroidPlayerConfigurator.cs"
    if not android_config.is_file():
        fail("missing Android Player configurator menu script")
    action_reference_generator = EDITOR_SCRIPTS / "PrototypeActionReferenceGenerator.cs"
    if not action_reference_generator.is_file():
        fail("missing Input Action reference generator menu script")
    reference_source = action_reference_generator.read_text(encoding="utf-8")
    for marker in ("Generate Input Action References", "InputActionReference.Create(action)", "Assets/Input/References"):
        if marker not in reference_source:
            fail(f"Input Action reference generator is missing {marker}")

    scene_builder = EDITOR_SCRIPTS / "PrototypeSceneBuilder.cs"
    if not scene_builder.is_file():
        fail("missing neutral scene builder Editor utility")
    builder_source = scene_builder.read_text(encoding="utf-8")
    for marker in ("Build Neutral Test Scene", "AndroidTouchPrototype.unity", "OnScreenStick", "TouchLookSurface", "TouchPinchZoom", "EditorBuildSettings.scenes"):
        if marker not in builder_source:
            fail(f"scene builder is missing {marker}")

    ci_builder = EDITOR_SCRIPTS / "PrototypeCiBuild.cs"
    if not ci_builder.is_file():
        fail("missing remote Android CI build entry point")
    ci_source = ci_builder.read_text(encoding="utf-8")
    for marker in ("BuildAndroid()", "PrototypeActionReferenceGenerator.Generate()", "PrototypeSceneBuilder.Build()", "AndroidPlayerConfigurator.ConfigureAndroidPlayer()", "BuildPipeline.BuildPlayer", "EditorApplication.Exit"):
        if marker not in ci_source:
            fail(f"remote CI builder is missing {marker}")
    workflow = ROOT / ".github/workflows/build-android-prototype.yml"
    if not workflow.is_file():
        fail("missing remote Android build workflow")
    workflow_source = workflow.read_text(encoding="utf-8")
    for marker in ("game-ci/unity-builder@v4", "2022.1.23f1", "targetPlatform: Android", "UNITY_LICENSE", "UNITY_EMAIL", "UNITY_PASSWORD", "PrototypeCiBuild.BuildAndroid", "upload-artifact@v4"):
        if marker not in workflow_source:
            fail(f"remote Android workflow is missing {marker}")
    if 'Assign(router, "_interactAction", interact)' in builder_source:
        fail("generated scene must not subscribe twice to the Interact action")
    if 'Path.GetFullPath(Path.Combine(Application.dataPath, "../build/Android/TimeStopAndroidPrototype.apk"))' not in ci_source:
        fail("CI builder must place the APK inside the prototype project build directory")

    android_source = android_config.read_text(encoding="utf-8")
    for marker in ("Configure Android Player", "AndroidArchitecture.ARM64", "ScriptingImplementation.IL2CPP", "UIOrientation.LandscapeLeft"):
        if marker not in android_source:
            fail(f"Android Player configurator is missing {marker}")

    motor_source = (SCRIPTS / "PrototypePlayerMotor.cs").read_text(encoding="utf-8")
    router_source = (SCRIPTS / "PrototypeActionRouter.cs").read_text(encoding="utf-8")
    look_source = (SCRIPTS / "TouchLookSurface.cs").read_text(encoding="utf-8")
    pinch_source = (SCRIPTS / "TouchPinchZoom.cs").read_text(encoding="utf-8")
    focus_source = (SCRIPTS / "PrototypeFocusModeController.cs").read_text(encoding="utf-8")
    interactor_source = (SCRIPTS / "PrototypeRaycastInteractor.cs").read_text(encoding="utf-8")
    interactable_source = (SCRIPTS / "PrototypeInteractable.cs").read_text(encoding="utf-8")
    toggle_source = (SCRIPTS / "PrototypeToggleInteractable.cs").read_text(encoding="utf-8")
    binder_source = (SCRIPTS / "PrototypeSceneEventBinder.cs").read_text(encoding="utf-8")
    resume_source = (SCRIPTS / "PrototypePauseResumeButton.cs").read_text(encoding="utf-8")
    if "Time.timeScale <= 0f" not in motor_source:
        fail("jump handler must ignore input while timeScale is zero")
    if "if (_paused)" not in router_source or "_pausePanel.SetActive(false)" not in router_source:
        fail("pause router must block interaction while paused and hide its panel on startup")
    if "_pendingDelta" in look_source or "ConsumeDelta" in look_source:
        fail("look surface should emit event deltas without retaining unused accumulated input")
    if "_focusGestureSurface.SetActive(focused)" not in focus_source:
        fail("focus controller must enable/disable the pinch gesture surface")
    if "ViewportPointToRay" not in interactor_source or "GetComponentInParent<PrototypeInteractable>" not in interactor_source:
        fail("raycast interactor must target the camera center and resolve parent interactables")
    if "public virtual void Interact()" not in interactable_source:
        fail("interactable base must expose a virtual interaction method")
    if "_targetObject.SetActive(!_targetObject.activeSelf)" not in toggle_source:
        fail("sample toggle interactable must toggle its target object")
    if "OnDelta.AddListener" not in binder_source or "OnPinchDelta.AddListener" not in binder_source or "TryInteract()" not in binder_source:
        fail("scene event binder must connect look, pinch and neutral interaction")
    if "_router.Resume()" not in resume_source:
        fail("pause resume button must call the pause router")
    for label, source in (("look", look_source), ("pinch", pinch_source)):
        if "OnApplicationFocus(bool hasFocus)" not in source or "OnApplicationPause(bool paused)" not in source:
            fail(f"{label} gesture input must clear pointer state after app focus loss or pause")
        if "ResetPointer" not in source and "ResetPointers" not in source:
            fail(f"{label} gesture input must provide a pointer reset path")

    print("Prototype static validation passed.")
    print("Verified: Unity project shell/package pins, Gameplay action map, mobile and desktop bindings, 2 control schemes, and 13 required C# source files.")
    print("Also checked: pause safeguards, neutral raycast interaction, focus mode, Android touch reset, and Android Player baseline configurator, neutral scene builder, and runtime event wiring.")
    print("Note: Unity compilation and Android device behavior still require Editor/device testing.")


if __name__ == "__main__":
    main()
