using UnityEngine;
using UnityEngine.Events;
using UnityEngine.EventSystems;

namespace TimeStop.AndroidPrototype
{
    /// <summary>
    /// Captures one pointer drag and emits per-drag screen-space delta.
    /// Attach to a transparent UI Image with Raycast Target enabled.
    /// Keep this surface separate from buttons and the movement joystick.
    /// </summary>
    public sealed class TouchLookSurface : MonoBehaviour,
        IPointerDownHandler, IDragHandler, IPointerUpHandler
    {
        [System.Serializable]
        public sealed class Vector2Event : UnityEvent<Vector2> { }

        [SerializeField] private bool _requireTouchOnDevice = true;
        [SerializeField] private Vector2Event _onDelta = new Vector2Event();

        private int _activePointerId = int.MinValue;

        public Vector2Event OnDelta => _onDelta;

        public void OnPointerDown(PointerEventData eventData)
        {
            if (_activePointerId != int.MinValue)
                return;

            if (_requireTouchOnDevice && eventData.pointerId < 0)
                return;

            _activePointerId = eventData.pointerId;
        }

        public void OnDrag(PointerEventData eventData)
        {
            if (eventData.pointerId != _activePointerId)
                return;

            _onDelta.Invoke(eventData.delta);
        }

        public void OnPointerUp(PointerEventData eventData)
        {
            if (eventData.pointerId == _activePointerId)
                ResetPointer();
        }

        private void OnDisable()
        {
            ResetPointer();
        }

        private void OnApplicationFocus(bool hasFocus)
        {
            if (!hasFocus)
                ResetPointer();
        }

        private void OnApplicationPause(bool paused)
        {
            if (paused)
                ResetPointer();
        }

        private void ResetPointer()
        {
            _activePointerId = int.MinValue;
        }
    }
}