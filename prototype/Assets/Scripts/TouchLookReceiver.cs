using UnityEngine;

namespace TimeStop.AndroidPrototype
{
    /// <summary>
    /// Minimal receiver for TouchLookSurface.OnDelta.
    /// Assign a yaw root (player body) and a pitch pivot (camera pivot).
    /// </summary>
    public sealed class TouchLookReceiver : MonoBehaviour
    {
        [SerializeField] private Transform _yawRoot;
        [SerializeField] private Transform _pitchPivot;
        [SerializeField, Min(0.001f)] private float _degreesPerPixel = 0.12f;
        [SerializeField] private float _minPitch = -30f;
        [SerializeField] private float _maxPitch = 80f;
        [SerializeField] private bool _invertY;

        private float _yaw;
        private float _pitch;

        private void Awake()
        {
            if (_yawRoot != null)
                _yaw = _yawRoot.localEulerAngles.y;

            if (_pitchPivot != null)
                _pitch = NormalizeAngle(_pitchPivot.localEulerAngles.x);

            _pitch = Mathf.Clamp(_pitch, _minPitch, _maxPitch);
        }

        /// <summary>Wire this method to TouchLookSurface.OnDelta in the Inspector.</summary>
        public void ApplyDelta(Vector2 screenDelta)
        {
            if (_yawRoot == null || _pitchPivot == null)
                return;

            _yaw += screenDelta.x * _degreesPerPixel;
            float verticalSign = _invertY ? 1f : -1f;
            _pitch = Mathf.Clamp(
                _pitch + screenDelta.y * _degreesPerPixel * verticalSign,
                _minPitch,
                _maxPitch);

            _yawRoot.localRotation = Quaternion.Euler(0f, _yaw, 0f);
            _pitchPivot.localRotation = Quaternion.Euler(_pitch, 0f, 0f);
        }

        private static float NormalizeAngle(float angle)
        {
            if (angle > 180f)
                angle -= 360f;
            return angle;
        }
    }
}