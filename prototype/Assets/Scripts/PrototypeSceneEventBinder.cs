using UnityEngine;
using UnityEngine.InputSystem;

namespace TimeStop.AndroidPrototype
{
    /// <summary>
    /// Connects the neutral scene's touch gesture events and Interact action.
    /// Kept separate from the Editor builder so the saved scene works at runtime.
    /// </summary>
    public sealed class PrototypeSceneEventBinder : MonoBehaviour
    {
        [SerializeField] private TouchLookSurface _lookSurface;
        [SerializeField] private TouchLookReceiver _lookReceiver;
        [SerializeField] private TouchPinchZoom _pinchSurface;
        [SerializeField] private TouchPinchZoomReceiver _zoomReceiver;
        [SerializeField] private InputActionReference _interactAction;
        [SerializeField] private PrototypeRaycastInteractor _raycaster;

        private bool _enabledInteractHere;

        private void OnEnable()
        {
            if (_lookSurface != null && _lookReceiver != null)
                _lookSurface.OnDelta.AddListener(_lookReceiver.ApplyDelta);

            if (_pinchSurface != null && _zoomReceiver != null)
                _pinchSurface.OnPinchDelta.AddListener(_zoomReceiver.ApplyPinchDelta);

            InputAction action = _interactAction != null ? _interactAction.action : null;
            if (action != null)
            {
                action.performed += OnInteract;
                if (!action.enabled)
                {
                    action.Enable();
                    _enabledInteractHere = true;
                }
            }
        }

        private void OnDisable()
        {
            if (_lookSurface != null && _lookReceiver != null)
                _lookSurface.OnDelta.RemoveListener(_lookReceiver.ApplyDelta);

            if (_pinchSurface != null && _zoomReceiver != null)
                _pinchSurface.OnPinchDelta.RemoveListener(_zoomReceiver.ApplyPinchDelta);

            InputAction action = _interactAction != null ? _interactAction.action : null;
            if (action != null)
                action.performed -= OnInteract;
            if (_enabledInteractHere && action != null && action.enabled)
                action.Disable();
            _enabledInteractHere = false;
        }

        private void OnInteract(InputAction.CallbackContext context)
        {
            if (Time.timeScale > 0f && _raycaster != null)
                _raycaster.TryInteract();
        }
    }
}
