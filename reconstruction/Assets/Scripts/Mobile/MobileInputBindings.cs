using UnityEngine;
using UnityEngine.InputSystem;
using Zenject;

/// <summary>
/// Adds virtual-gamepad bindings to the recovered player actions.
/// Pair these paths with Input System OnScreenStick / OnScreenButton UI components.
/// This is an integration helper, not a complete mobile scene or APK.
/// </summary>
public sealed class MobileInputBindings : MonoBehaviour
{
    private InputProvider _input;

    [Inject]
    private void Construct(InputProvider input)
    {
        _input = input;
    }

    private void Start()
    {
        if (_input == null)
        {
            Debug.LogError("MobileInputBindings: InputProvider was not injected.");
            enabled = false;
            return;
        }

        var actions = _input.InputActions;
        var playerMap = actions.Player.Get();
        bool wasEnabled = playerMap.enabled;

        // Input System action maps should be changed while disabled.
        playerMap.Disable();

        BindIfMissing(actions.Player.Jump, "<Gamepad>/buttonSouth");
        BindIfMissing(actions.Player.Interact, "<Gamepad>/buttonWest");
        BindIfMissing(actions.Player.Pause, "<Gamepad>/start");
        BindIfMissing(actions.Player.Throw, "<Gamepad>/rightShoulder");

        // The original actions use mouse buttons. These bindings let the
        // corresponding on-screen buttons act through a virtual gamepad.
        BindIfMissing(actions.Player.LMB, "<Gamepad>/leftTrigger");
        BindIfMissing(actions.Player.RMB, "<Gamepad>/rightTrigger");
        BindIfMissing(actions.Player.RMBHold, "<Gamepad>/rightTrigger");

        if (wasEnabled)
            playerMap.Enable();
    }

    private static void BindIfMissing(InputAction action, string controlPath)
    {
        foreach (var binding in action.bindings)
        {
            if (binding.path == controlPath)
                return;
        }

        action.AddBinding(controlPath);
    }
}
