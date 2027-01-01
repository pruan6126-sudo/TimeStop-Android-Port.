using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Events;

namespace TimeStop.AndroidPrototype
{
    /// <summary>
    /// Toggles the prototype focus-mode gesture surface.
    /// The focus button is a test-only mapping, not a recovered original binding.
    /// </summary>
    public sealed class PrototypeFocusModeController : MonoBehaviour
    {
        [Header("Input")]
        [SerializeField] private InputActionReference _focusAction;

        [Header("Focus mode")]
        [SerializeField] private GameObject _focusGestureSurface;
        [SerializeField] private UnityEvent _onFocusEntered = new UnityEvent();
        [SerializeField] private UnityEvent _onFocusExited = new UnityEvent();

        private bool _focused;
        private bool _enabledActionHere;

        private void Awake()
        {
            SetFocus(false, false);
        }

        private void OnEnable()
        {
            InputAction action = _focusAction != null ? _focusAction.action : null;
            if (action == null)
                return;

            action.performed += OnFocusPerformed;
            if (!action.enabled)
            {
                action.Enable();
                _enabledActionHere = true;
            }
        }

        private void OnDisable()
        {
            InputAction action = _focusAction != null ? _focusAction.action : null;
            if (action != null)
                action.performed -= OnFocusPerformed;

            if (_enabledActionHere && action != null && action.enabled)
                action.Disable();

            _enabledActionHere = false;
            SetFocus(false, true);
        }

        private void OnFocusPerformed(InputAction.CallbackContext context)
        {
            if (Time.timeScale <= 0f)
                return;

            SetFocus(!_focused, true);
        }

        private void SetFocus(bool focused, bool invokeEvents)
        {
            if (_focused == focused && _focusGestureSurface != null &&
                _focusGestureSurface.activeSelf == focused)
                return;

            _focused = focused;
            if (_focusGestureSurface != null && _focusGestureSurface.activeSelf != focused)
                _focusGestureSurface.SetActive(focused);

            if (!invokeEvents)
                return;

            if (focused)
                _onFocusEntered.Invoke();
            else
                _onFocusExited.Invoke();
        }
    }
}
