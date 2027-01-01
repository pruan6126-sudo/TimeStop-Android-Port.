#if UNITY_EDITOR
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace TimeStop.AndroidPrototype.Editor
{
    /// <summary>
    /// Applies a conservative Android baseline to this standalone prototype.
    /// Run from Tools > Android Prototype > Configure Android Player.
    /// This does not create a scene, install Android modules, or build an APK.
    /// </summary>
    public static class AndroidPlayerConfigurator
    {
        private const string ApplicationId = "com.timestop.androidprototype";

        [MenuItem("Tools/Android Prototype/Configure Android Player")]
        public static void ConfigureAndroidPlayer()
        {
            PlayerSettings.productName = "TimeStop Android Prototype";
            PlayerSettings.companyName = "Android Prototype";
            PlayerSettings.SetApplicationIdentifier(BuildTargetGroup.Android, ApplicationId);
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
            PlayerSettings.allowedAutorotateToLandscapeLeft = true;
            PlayerSettings.allowedAutorotateToLandscapeRight = true;
            PlayerSettings.allowedAutorotateToPortrait = false;
            PlayerSettings.allowedAutorotateToPortraitUpsideDown = false;

            PlayerSettings.Android.minSdkVersion = AndroidSdkVersions.AndroidApiLevel23;
            PlayerSettings.Android.targetSdkVersion = AndroidSdkVersions.AndroidApiLevelAuto;
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            PlayerSettings.SetScriptingBackend(BuildTargetGroup.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.SetApiCompatibilityLevel(
                BuildTargetGroup.Android,
                ApiCompatibilityLevel.NET_Standard_2_1);

            EditorUserBuildSettings.androidBuildSystem = AndroidBuildSystem.Gradle;
            AssetDatabase.SaveAssets();

            Debug.Log(
                "Android Player baseline applied. ARM64/IL2CPP, landscape, min API 23. " +
                "Install Android Build Support + SDK/NDK + OpenJDK in Unity Hub. " +
                "A scene is still required before an APK can be built.");
            if (!Application.isBatchMode) EditorUtility.DisplayDialog(
                "Android settings configured",
                "Baseline Android Player settings were applied. This is not an APK build. " +
                "Install Android Build Support (SDK, NDK and OpenJDK) and add a tested scene before building.",
                "OK");
        }
    }
}
#endif
