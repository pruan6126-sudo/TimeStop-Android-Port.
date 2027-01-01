#if UNITY_EDITOR
using System.IO;
using TimeStop.AndroidPrototype;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.InputSystem.OnScreen;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace TimeStop.AndroidPrototype.Editor
{
    /// <summary>
    /// Creates a neutral, self-contained touch-control test scene.
    /// It does not import or reconstruct any original game scene/content.
    /// </summary>
    public static class PrototypeSceneBuilder
    {
        private const string SceneFolder = "Assets/Scenes";
        private const string ScenePath = SceneFolder + "/AndroidTouchPrototype.unity";
        private const string References = "Assets/Input/References/";

        [MenuItem("Tools/Android Prototype/Build Neutral Test Scene")]
        public static void Build()
        {
            InputActionReference move = Load("Move");
            InputActionReference jump = Load("Jump");
            InputActionReference interact = Load("Interact");
            InputActionReference pause = Load("Pause");
            InputActionReference focus = Load("Focus");
            if (!move || !jump || !interact || !pause || !focus)
            {
                EditorUtility.DisplayDialog("Input references missing",
                    "Run Tools > Android Prototype > Generate Input Action References first, then run this command again.", "OK");
                return;
            }

            if (!AssetDatabase.IsValidFolder(SceneFolder))
                AssetDatabase.CreateFolder("Assets", "Scenes");

            Scene scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            RenderSettings.ambientLight = new Color(0.48f, 0.5f, 0.55f);
            CreateLight();
            CreateGround();

            GameObject player = new GameObject("Player");
            player.transform.position = new Vector3(0f, 1.05f, 0f);
            CharacterController controller = player.AddComponent<CharacterController>();
            controller.height = 1.8f;
            controller.radius = 0.32f;
            controller.center = new Vector3(0f, 0f, 0f);
            PrototypePlayerMotor motor = player.AddComponent<PrototypePlayerMotor>();

            GameObject pitch = new GameObject("Camera Pitch Pivot");
            pitch.transform.SetParent(player.transform, false);
            pitch.transform.localPosition = new Vector3(0f, 0.55f, 0f);
            Camera camera = new GameObject("Main Camera").AddComponent<Camera>();
            camera.tag = "MainCamera";
            camera.transform.SetParent(pitch.transform, false);
            camera.transform.localPosition = Vector3.zero;
            camera.fieldOfView = 75f;
            camera.nearClipPlane = 0.05f;
            camera.gameObject.AddComponent<AudioListener>();

            Assign(motor, "_moveAction", move);
            Assign(motor, "_jumpAction", jump);
            Assign(motor, "_movementReference", player.transform);

            GameObject systems = new GameObject("Prototype Systems");
            PrototypeActionRouter router = systems.AddComponent<PrototypeActionRouter>();
            PrototypeRaycastInteractor raycaster = systems.AddComponent<PrototypeRaycastInteractor>();
            PrototypeFocusModeController focusController = systems.AddComponent<PrototypeFocusModeController>();
            Assign(router, "_interactAction", interact);
            Assign(router, "_pauseAction", pause);
            Assign(raycaster, "_viewCamera", camera);
            Assign(focusController, "_focusAction", focus);

            GameObject prop = GameObject.CreatePrimitive(PrimitiveType.Cube);
            prop.name = "Interactable Test Panel";
            prop.transform.position = new Vector3(0f, 1.15f, 3f);
            prop.transform.localScale = new Vector3(1.2f, 1.4f, 0.18f);
            PrototypeToggleInteractable toggle = prop.AddComponent<PrototypeToggleInteractable>();
            GameObject lamp = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            lamp.name = "Toggle Target";
            lamp.transform.position = new Vector3(1.8f, 1.1f, 3f);
            lamp.transform.localScale = Vector3.one * 0.45f;
            Assign(toggle, "_targetObject", lamp);

            Canvas canvas = CreateCanvas();
            GameObject safe = Rect("Safe Area", canvas.transform);
            safe.AddComponent<SafeAreaFitter>();
            GameObject leftStick = MakeImage("Movement Joystick", safe.transform, new Vector2(190, 190), new Vector2(190, 190), new Vector2(0, 0), new Vector2(0, 0), new Vector2(125, 125), new Color(0.15f, 0.18f, 0.24f, 0.42f));
            OnScreenStick stick = leftStick.AddComponent<OnScreenStick>();
            stick.controlPath = "<Gamepad>/leftStick";
            stick.movementRange = 75f;

            GameObject look = MakeImage("Camera Look Surface", safe.transform, Vector2.zero, Vector2.zero, new Vector2(0.48f, 0f), new Vector2(1f, 1f), Vector2.zero, new Color(1, 1, 1, 0.001f));
            TouchLookSurface lookSurface = look.AddComponent<TouchLookSurface>();
            AssignBool(lookSurface, "_requireTouchOnDevice", false);

            GameObject focusSurface = MakeImage("Focus Pinch Surface", safe.transform, Vector2.zero, Vector2.zero, new Vector2(0.48f, 0f), new Vector2(1f, 1f), Vector2.zero, new Color(0.3f, 0.5f, 0.9f, 0.025f));
            TouchPinchZoom pinch = focusSurface.AddComponent<TouchPinchZoom>();
            focusSurface.SetActive(false);
            Assign(focusController, "_focusGestureSurface", focusSurface);

            GameObject receiverObject = new GameObject("Gesture Receivers");
            TouchLookReceiver lookReceiver = receiverObject.AddComponent<TouchLookReceiver>();
            Assign(lookReceiver, "_yawRoot", player.transform);
            Assign(lookReceiver, "_pitchPivot", pitch.transform);
            TouchPinchZoomReceiver zoomReceiver = receiverObject.AddComponent<TouchPinchZoomReceiver>();
            Assign(zoomReceiver, "_cameraTransform", camera.transform);
            PrototypeSceneEventBinder binder = receiverObject.AddComponent<PrototypeSceneEventBinder>();
            Assign(binder, "_lookSurface", lookSurface);
            Assign(binder, "_lookReceiver", lookReceiver);
            Assign(binder, "_pinchSurface", pinch);
            Assign(binder, "_zoomReceiver", zoomReceiver);
            Assign(binder, "_interactAction", interact);
            Assign(binder, "_raycaster", raycaster);

            MakeButton("JUMP", safe.transform, new Vector2(112, 112), new Vector2(1, 0), new Vector2(-135, 130), "<Gamepad>/buttonSouth", new Color(0.18f, 0.42f, 0.72f, 0.85f));
            MakeButton("USE", safe.transform, new Vector2(92, 92), new Vector2(1, 0), new Vector2(-275, 95), "<Gamepad>/buttonWest", new Color(0.2f, 0.55f, 0.42f, 0.85f));
            MakeButton("FOCUS", safe.transform, new Vector2(86, 86), new Vector2(1, 1), new Vector2(-130, -125), "<Gamepad>/rightShoulder", new Color(0.48f, 0.3f, 0.72f, 0.85f));
            MakeButton("PAUSE", safe.transform, new Vector2(76, 76), new Vector2(1, 1), new Vector2(-65, -55), "<Gamepad>/start", new Color(0.25f, 0.28f, 0.34f, 0.9f));

            GameObject pausePanel = MakeImage("Pause Panel", safe.transform, new Vector2(440, 300), new Vector2(440, 300), new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Color(0.04f, 0.05f, 0.08f, 0.94f));
            AddLabel(pausePanel.transform, "PAUSED", new Vector2(0, 65), 34);
            GameObject resume = MakeImage("Resume Button", pausePanel.transform, new Vector2(230, 74), new Vector2(230, 74), new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0, -35), new Color(0.22f, 0.42f, 0.7f, 1f));
            AddLabel(resume.transform, "RESUME", Vector2.zero, 24);
            PrototypePauseResumeButton resumeHook = resume.AddComponent<PrototypePauseResumeButton>();
            Assign(resumeHook, "_router", router);
            Assign(router, "_pausePanel", pausePanel);

            EventSystem eventSystem = new GameObject("EventSystem", typeof(EventSystem), typeof(InputSystemUIInputModule)).GetComponent<EventSystem>();
            InputSystemUIInputModule uiModule = eventSystem.GetComponent<InputSystemUIInputModule>();
            uiModule.AssignDefaultActions();

            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene, ScenePath);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            EditorUtility.DisplayDialog("Neutral test scene created",
                "Saved Assets/Scenes/AndroidTouchPrototype.unity and added it to Build Settings. This scene is a neutral control sandbox, not a recovered original game scene. Unity compilation and Android device testing are still required.",
                "OK");
        }

        private static InputActionReference Load(string name) =>
            AssetDatabase.LoadAssetAtPath<InputActionReference>(References + name + ".asset");

        private static void Assign(Object target, string property, Object value)
        {
            SerializedObject serialized = new SerializedObject(target);
            serialized.FindProperty(property).objectReferenceValue = value;
            serialized.ApplyModifiedPropertiesWithoutUndo();
        }

        private static void AssignBool(Object target, string property, bool value)
        {
            SerializedObject serialized = new SerializedObject(target);
            serialized.FindProperty(property).boolValue = value;
            serialized.ApplyModifiedPropertiesWithoutUndo();
        }

        private static void CreateLight()
        {
            GameObject lightObject = new GameObject("Directional Light");
            Light light = lightObject.AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.1f;
            lightObject.transform.rotation = Quaternion.Euler(48f, -32f, 0f);
        }

        private static void CreateGround()
        {
            GameObject ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
            ground.name = "Ground";
            ground.transform.position = new Vector3(0f, 0f, 0f);
            ground.transform.localScale = new Vector3(8f, 1f, 8f);
        }

        private static Canvas CreateCanvas()
        {
            GameObject root = new GameObject("Mobile Canvas", typeof(RectTransform), typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster));
            Canvas canvas = root.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            CanvasScaler scaler = root.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920, 1080);
            scaler.matchWidthOrHeight = 0.5f;
            return canvas;
        }

        private static GameObject Rect(string name, Transform parent)
        {
            GameObject go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            RectTransform rt = go.GetComponent<RectTransform>();
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = Vector2.zero;
            rt.offsetMax = Vector2.zero;
            return go;
        }

        private static GameObject MakeImage(string name, Transform parent, Vector2 minSize, Vector2 size,
            Vector2 anchorMin, Vector2 anchorMax, Vector2 anchoredPosition, Color color)
        {
            GameObject go = new GameObject(name, typeof(RectTransform), typeof(Image));
            go.transform.SetParent(parent, false);
            RectTransform rt = go.GetComponent<RectTransform>();
            rt.anchorMin = anchorMin;
            rt.anchorMax = anchorMax;
            rt.sizeDelta = size == Vector2.zero ? minSize : size;
            rt.anchoredPosition = anchoredPosition;
            Image image = go.GetComponent<Image>();
            image.color = color;
            image.raycastTarget = true;
            return go;
        }

        private static void MakeButton(string label, Transform parent, Vector2 size, Vector2 anchor,
            Vector2 position, string controlPath, Color color)
        {
            GameObject go = MakeImage(label + " Button", parent, size, size, anchor, anchor, position, color);
            OnScreenButton button = go.AddComponent<OnScreenButton>();
            button.controlPath = controlPath;
            AddLabel(go.transform, label, Vector2.zero, 20);
        }

        private static void AddLabel(Transform parent, string value, Vector2 position, int fontSize)
        {
            GameObject go = new GameObject("Label", typeof(RectTransform), typeof(Text));
            go.transform.SetParent(parent, false);
            RectTransform rt = go.GetComponent<RectTransform>();
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = Vector2.zero;
            rt.offsetMax = Vector2.zero;
            rt.anchoredPosition = position;
            Text text = go.GetComponent<Text>();
            text.text = value;
            text.alignment = TextAnchor.MiddleCenter;
            text.font = Resources.GetBuiltinResource<Font>("Arial.ttf");
            text.fontSize = fontSize;
            text.color = Color.white;
            text.raycastTarget = false;
        }
    }
}
#endif
