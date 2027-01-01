using System;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.EventSystems;

namespace TimeStop.AndroidPrototype
{
    /// <summary>
    /// Emits signed pinch-distance changes. Positive means fingers spread;
    /// negative means fingers move together. Attach to a dedicated focus-mode
    /// UI surface, not the normal camera-look area.
    /// </summary>
    public sealed class TouchPinchZoom : MonoBehaviour,
        IPointerDownHandler, IDragHandler, IPointerUpHandler
    {
        [Serializable]
        public sealed class FloatEvent : UnityEvent<float> { }

        [SerializeField] private FloatEvent _onPinchDelta = new FloatEvent();

        private int _firstId = int.MinValue;
        private int _secondId = int.MinValue;
        private Vector2 _firstPosition;
        private Vector2 _secondPosition;
        private float _previousDistance;

        public FloatEvent OnPinchDelta => _onPinchDelta;

        public void OnPointerDown(PointerEventData eventData)
        {
            if (_firstId == eventData.pointerId || _secondId == eventData.pointerId)
                return;

            if (_firstId == int.MinValue)
            {
                _firstId = eventData.pointerId;
                _firstPosition = eventData.position;
            }
            else if (_secondId == int.MinValue)
            {
                _secondId = eventData.pointerId;
                _secondPosition = eventData.position;
                _previousDistance = Vector2.Distance(_firstPosition, _secondPosition);
            }
        }

        public void OnDrag(PointerEventData eventData)
        {
            if (eventData.pointerId == _firstId)
                _firstPosition = eventData.position;
            else if (eventData.pointerId == _secondId)
                _secondPosition = eventData.position;
            else
                return;

            if (_firstId == int.MinValue || _secondId == int.MinValue)
                return;

            float distance = Vector2.Distance(_firstPosition, _secondPosition);
            float delta = distance - _previousDistance;
            _previousDistance = distance;

            if (Mathf.Abs(delta) > 0.01f)
                _onPinchDelta.Invoke(delta);
        }

        public void OnPointerUp(PointerEventData eventData)
        {
            if (eventData.pointerId == _firstId)
            {
                _firstId = _secondId;
                _firstPosition = _secondPosition;
                _secondId = int.MinValue;
            }
            else if (eventData.pointerId == _secondId)
            {
                _secondId = int.MinValue;
            }
            else
            {
                return;
            }

            if (_firstId == int.MinValue)
                _secondId = int.MinValue;

            _previousDistance = 0f;
        }

        private void OnDisable()
        {
            ResetPointers();
        }

        private void OnApplicationFocus(bool hasFocus)
        {
            if (!hasFocus)
                ResetPointers();
        }

        private void OnApplicationPause(bool paused)
        {
            if (paused)
                ResetPointers();
        }

        private void ResetPointers()
        {
            _firstId = int.MinValue;
            _secondId = int.MinValue;
            _firstPosition = Vector2.zero;
            _secondPosition = Vector2.zero;
            _previousDistance = 0f;
        }
    }
}