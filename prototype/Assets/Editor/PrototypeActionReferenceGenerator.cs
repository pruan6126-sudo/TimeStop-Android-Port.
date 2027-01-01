#if UNITY_EDITOR
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.InputSystem;

namespace TimeStop.AndroidPrototype.Editor
{
    /// <summary>
    /// Creates persistent InputActionReference assets for the prototype's five actions.
    /// This avoids manually constructing references in every scene component.
    /// </summary>
    public static class PrototypeActionReferenceGenerator
    {
        private const string ActionsPath = "Assets/Input/PrototypeControls.inputactions";
        private const string OutputFolder = "Assets/Input/References";

        [MenuItem("Tools/Android Prototype/Generate Input Action References")]
        public static void Generate()
        {
            InputActionAsset asset = AssetDatabase.LoadAssetAtPath<InputActionAsset>(ActionsPath);
            if (asset == null)
            {
                if (!Application.isBatchMode) EditorUtility.DisplayDialog(
                    "Input Actions not found",
                    "Open the prototype project and allow Unity to import Assets/Input/PrototypeControls.inputactions.",
                    "OK");
                return;
            }

            InputActionMap gameplay = asset.FindActionMap("Gameplay", true);
            string[] actionNames = { "Move", "Jump", "Interact", "Pause", "Focus" };

            if (!AssetDatabase.IsValidFolder(OutputFolder))
            {
                if (!AssetDatabase.IsValidFolder("Assets/Input"))
                    AssetDatabase.CreateFolder("Assets", "Input");
                AssetDatabase.CreateFolder("Assets/Input", "References");
            }

            int created = 0;
            int existing = 0;
            foreach (string actionName in actionNames)
            {
                InputAction action = gameplay.FindAction(actionName, true);
                string path = OutputFolder + "/" + actionName + ".asset";
                InputActionReference current = AssetDatabase.LoadAssetAtPath<InputActionReference>(path);

                if (current != null)
                {
                    existing++;
                    continue;
                }

                InputActionReference reference = InputActionReference.Create(action);
                if (reference == null)
                    throw new System.InvalidOperationException("Could not create InputActionReference for " + actionName);

                AssetDatabase.CreateAsset(reference, path);
                created++;
            }

            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            if (!Application.isBatchMode) EditorUtility.DisplayDialog(
                "Input references ready",
                "Created " + created + " action reference assets; kept " + existing +
                " existing assets. Assign the matching assets in the prototype components' Inspector fields.",
                "OK");
        }
    }
}
#endif
