#if UNITY_EDITOR
using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace TimeStop.AndroidPrototype.Editor
{
    /// <summary>
    /// End-to-end CI entry point: generates references and a neutral test scene,
    /// applies Android settings, then builds an APK. It does not recover the
    /// original Windows game's scenes or content.
    /// </summary>
    public static class PrototypeCiBuild
    {
        public static void BuildAndroid()
        {
            try
            {
                Debug.Log("CI: generating InputActionReference assets.");
                PrototypeActionReferenceGenerator.Generate();

                Debug.Log("CI: generating the neutral Android touch test scene.");
                PrototypeSceneBuilder.Build();

                Debug.Log("CI: applying Android Player settings.");
                AndroidPlayerConfigurator.ConfigureAndroidPlayer();

                string[] scenes = Array.FindAll(
                    Array.ConvertAll(EditorBuildSettings.scenes, scene => scene.enabled ? scene.path : null),
                    path => !string.IsNullOrEmpty(path));

                if (scenes.Length == 0)
                    throw new InvalidOperationException("No enabled scenes were generated for the Android build.");

                string outputPath = Path.GetFullPath(Path.Combine(Application.dataPath, "../build/Android/TimeStopAndroidPrototype.apk"));
                Directory.CreateDirectory(Path.GetDirectoryName(outputPath));

                BuildPlayerOptions options = new BuildPlayerOptions
                {
                    scenes = scenes,
                    locationPathName = outputPath,
                    target = BuildTarget.Android,
                    options = BuildOptions.None
                };

                Debug.Log("CI: starting Android APK build.");
                BuildReport report = BuildPipeline.BuildPlayer(options);
                BuildResult result = report.summary.result;
                Debug.Log("CI: Android build result = " + result + "; output = " + outputPath);
                EditorApplication.Exit(result == BuildResult.Succeeded ? 0 : 1);
            }
            catch (Exception exception)
            {
                Debug.LogException(exception);
                EditorApplication.Exit(1);
            }
        }
    }
}
#endif
