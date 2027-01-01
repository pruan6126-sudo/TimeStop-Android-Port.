using UnityEngine;

namespace TimeStop.AndroidPrototype
{
    /// <summary>
    /// Minimal receiver for TouchPinchZoom.OnPinchDelta.
    /// The camera should be a child of a focus pivot and use a negative local Z.
    /// </summary>
    public sealed class TouchPinchZoomReceiver : MonoBehaviour
    {
        [SerializeField] private Transform _cameraTransform;
        [SerializeField, Min(0.01f)] private float _minDistance = 1.1f;
        [SerializeField, Min(0.01f)] private float _maxDistance = 4f;
        [SerializeField, Min(0.0001f)] private float _pixelsPerUnit = 180f;
        [SerializeField] private bool _spreadingMovesCameraOut = false;

        private float _distance;
        private Vector3 _initialLocalPosition;

        private void Awake()
        {
            if (_cameraTransform == null)
                return;

            _initialLocalPosition = _cameraTransform.localPosition;
            _distance = Mathf.Clamp(
                Mathf.Abs(_initialLocalPosition.z),
                _minDistance,
                _maxDistance);
            ApplyDistance();
        }

        /// <summary>Wire this method to TouchPinchZoom.OnPinchDelta in the Inspector.</summary>
        public void ApplyPinchDelta(float pixelDelta)
        {
            if (_cameraTransform == null)
                return;

            float direction = _spreadingMovesCameraOut ? 1f : -1f;
            _distance = Mathf.Clamp(
                _distance + pixelDelta / _pixelsPerUnit * direction,
                _minDistance,
                _maxDistance);
            ApplyDistance();
        }

        private void ApplyDistance()
        {
            Vector3 position = _initialLocalPosition;
            position.z = -_distance;
            _cameraTransform.localPosition = position;
        }
    }
}