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

            Vector2 delta = eventData.delta;
            _onDelta.Invoke(delta);
        }

        public void OnPointerUp(PointerEventData eventData)
        {
            if (eventData.pointerId != _activePointerId)
                return;

            _activePointerId = int.MinValue;
        }

        private void OnDisable()
        {
            _activePointerId = int.MinValue;
            _pendingDelta = Vector2.zero;
        }
    }
}