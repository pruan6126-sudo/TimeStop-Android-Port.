using UnityEngine;
using UnityEngine.InputSystem;

namespace TimeStop.AndroidPrototype
{
    /// <summary>
    /// Standalone CharacterController motor for the neutral mobile prototype.
    /// Feed it a Vector2 Move action and a Button Jump action from a test Input Actions asset.
    /// </summary>
    [RequireComponent(typeof(CharacterController))]
    public sealed class PrototypePlayerMotor : MonoBehaviour
    {
        [Header("Input")]
        [SerializeField] private InputActionReference _moveAction;
        [SerializeField] private InputActionReference _jumpAction;

        [Header("Movement")]
        [SerializeField] private Transform _movementReference;
        [SerializeField, Min(0f)] private float _moveSpeed = 5f;
        [SerializeField, Min(0f)] private float _acceleration = 22f;
        [SerializeField, Min(0f)] private float _gravity = 20f;
        [SerializeField, Min(0f)] private float _jumpHeight = 1.4f;

        [Header("Grounding")]
        [SerializeField, Min(0f)] private float _groundStickVelocity = 2f;

        private CharacterController _controller;
        private Vector3 _horizontalVelocity;
        private float _verticalVelocity;
        private bool _moveEnabledHere;
        private bool _jumpEnabledHere;

        private void Awake()
        {
            _controller = GetComponent<CharacterController>();
        }

        private void OnEnable()
        {
            InputAction move = _moveAction != null ? _moveAction.action : null;
            InputAction jump = _jumpAction != null ? _jumpAction.action : null;

            if (move != null && !move.enabled)
            {
                move.Enable();
                _moveEnabledHere = true;
            }

            if (jump != null)
            {
                jump.performed += OnJumpPerformed;
                if (!jump.enabled)
                {
                    jump.Enable();
                    _jumpEnabledHere = true;
                }
            }
        }

        private void OnDisable()
        {
            InputAction move = _moveAction != null ? _moveAction.action : null;
            InputAction jump = _jumpAction != null ? _jumpAction.action : null;

            if (jump != null)
                jump.performed -= OnJumpPerformed;

            if (_moveEnabledHere && move != null && move.enabled)
                move.Disable();
            if (_jumpEnabledHere && jump != null && jump.enabled)
                jump.Disable();

            _moveEnabledHere = false;
            _jumpEnabledHere = false;
            _horizontalVelocity = Vector3.zero;
        }

        private void Update()
        {
            if (_controller == null || !_controller.enabled)
                return;

            Vector2 input = Vector2.zero;
            if (_moveAction != null && _moveAction.action != null && _moveAction.action.enabled)
                input = Vector2.ClampMagnitude(_moveAction.action.ReadValue<Vector2>(), 1f);

            Transform reference = _movementReference != null ? _movementReference : transform;
            Vector3 forward = Vector3.ProjectOnPlane(reference.forward, Vector3.up).normalized;
            Vector3 right = Vector3.ProjectOnPlane(reference.right, Vector3.up).normalized;
            Vector3 desiredVelocity = (right * input.x + forward * input.y) * _moveSpeed;

            _horizontalVelocity = Vector3.MoveTowards(
                _horizontalVelocity,
                desiredVelocity,
                _acceleration * Time.deltaTime);

            if (_controller.isGrounded && _verticalVelocity < 0f)
                _verticalVelocity = -_groundStickVelocity;
            else
                _verticalVelocity -= _gravity * Time.deltaTime;

            Vector3 velocity = _horizontalVelocity + Vector3.up * _verticalVelocity;
            _controller.Move(velocity * Time.deltaTime);
        }

        private void OnJumpPerformed(InputAction.CallbackContext context)
        {
            if (Time.timeScale <= 0f || _controller == null || !_controller.enabled || !_controller.isGrounded)
                return;

            _verticalVelocity = Mathf.Sqrt(2f * _gravity * _jumpHeight);
        }

        private void OnValidate()
        {
            _moveSpeed = Mathf.Max(0f, _moveSpeed);
            _acceleration = Mathf.Max(0f, _acceleration);
            _gravity = Mathf.Max(0f, _gravity);
            _jumpHeight = Mathf.Max(0f, _jumpHeight);
            _groundStickVelocity = Mathf.Max(0f, _groundStickVelocity);
        }
    }
}
