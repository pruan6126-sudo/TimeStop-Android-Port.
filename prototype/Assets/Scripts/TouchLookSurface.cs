using UnityEngine;
using UnityEngine.Events;
using UnityEngine.EventSystems;

namespace TimeStop.AndroidPrototype
{
    /// <summary>
    /// Captures one pointer drag and exposes accumulated screen-space delta.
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
        private Vector2 _pendingDelta;

        public Vector2Event OnDelta => _onDelta;

        public void OnPointerDown(PointerEventData eventData)
        {
            if (_activePointerId != int.MinValue)
                return;

            if (_requireTouchOnDevice && eventData.pointerId < 0)
                return;

            _activePointerId = eventData.pointerId;
            _pendingDelta = Vector2.zero;
        }

        public void OnDrag(PointerEventData eventData)
        {
            if (eventData.pointerId != _activePointerId)
                return;

            Vector2 delta = eventData.delta;
            _pendingDelta += delta;
            _onDelta.Invoke(delta);
        }

        public void OnPointerUp(PointerEventData eventData)
        {
            if (eventData.pointerId != _activePointerId)
                return;

            _activePointerId = int.MinValue;
        }

        /// <summary>Returns and clears the accumulated delta since last read.</summary>
        public Vector2 ConsumeDelta()
        {
            Vector2 result = _pendingDelta;
            _pendingDelta = Vector2.zero;
            return result;
        }

        private void OnDisable()
        {
            _activePointerId = int.MinValue;
            _pendingDelta = Vector2.zero;
        }
    }
}