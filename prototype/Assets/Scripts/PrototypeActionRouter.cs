using UnityEngine;
using UnityEngine.Events;
using UnityEngine.InputSystem;

namespace TimeStop.AndroidPrototype
{
    /// <summary>
    /// Routes prototype Interact and Pause actions to UnityEvents and a simple pause panel.
    /// Keep this component active while the pause panel is shown.
    /// </summary>
    public sealed class PrototypeActionRouter : MonoBehaviour
    {
        [Header("Input")]
        [SerializeField] private InputActionReference _interactAction;
        [SerializeField] private InputActionReference _pauseAction;

        [Header("UI")]
        [SerializeField] private GameObject _pausePanel;
        [SerializeField] private UnityEvent _onInteract = new UnityEvent();
        [SerializeField] private UnityEvent _onPauseOpened = new UnityEvent();
        [SerializeField] private UnityEvent _onPauseClosed = new UnityEvent();

        private bool _paused;
        private float _timeScaleBeforePause = 1f;
        private bool _interactEnabledHere;
        private bool _pauseEnabledHere;

        private void Awake()
        {
            if (_pausePanel != null)
                _pausePanel.SetActive(false);
        }

        private void OnEnable()
        {
            InputAction interact = _interactAction != null ? _interactAction.action : null;
            InputAction pause = _pauseAction != null ? _pauseAction.action : null;

            if (interact != null)
            {
                interact.performed += OnInteract;
                if (!interact.enabled)
                {
                    interact.Enable();
                    _interactEnabledHere = true;
                }
            }

            if (pause != null)
            {
                pause.performed += OnPause;
                if (!pause.enabled)
                {
                    pause.Enable();
                    _pauseEnabledHere = true;
                }
            }
        }

        private void OnDisable()
        {
            InputAction interact = _interactAction != null ? _interactAction.action : null;
            InputAction pause = _pauseAction != null ? _pauseAction.action : null;

            if (interact != null)
                interact.performed -= OnInteract;
            if (pause != null)
                pause.performed -= OnPause;

            if (_interactEnabledHere && interact != null && interact.enabled)
                interact.Disable();
            if (_pauseEnabledHere && pause != null && pause.enabled)
                pause.Disable();

            _interactEnabledHere = false;
            _pauseEnabledHere = false;
            if (_paused)
                SetPaused(false);
        }

        private void OnInteract(InputAction.CallbackContext context)
        {
            if (_paused)
                return;

            _onInteract.Invoke();
        }

        private void OnPause(InputAction.CallbackContext context)
        {
            TogglePause();
        }

        /// <summary>Public hook for a Resume button in the pause panel.</summary>
        public void Resume()
        {
            SetPaused(false);
        }

        /// <summary>Public hook for a UI pause/resume button.</summary>
        public void TogglePause()
        {
            SetPaused(!_paused);
        }

        private void SetPaused(bool paused)
        {
            if (_paused == paused)
                return;

            if (paused)
            {
                _timeScaleBeforePause = Time.timeScale;
                _paused = true;
                Time.timeScale = 0f;
            }
            else
            {
                _paused = false;
                Time.timeScale = _timeScaleBeforePause;
            }

            if (_pausePanel != null && _pausePanel.activeSelf != paused)
                _pausePanel.SetActive(paused);

            if (paused)
                _onPauseOpened.Invoke();
            else
                _onPauseClosed.Invoke();
        }
    }
}
