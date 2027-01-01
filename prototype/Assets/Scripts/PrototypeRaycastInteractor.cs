using UnityEngine;
using UnityEngine.Events;
using System;

namespace TimeStop.AndroidPrototype
{
    /// <summary>
    /// Casts from the center of the assigned camera and invokes the first
    /// PrototypeInteractable found on the hit object or its parents.
    /// Wire PrototypeActionRouter.OnInteract to TryInteract in the Inspector.
    /// </summary>
    public sealed class PrototypeRaycastInteractor : MonoBehaviour
    {
        [Serializable]
        public sealed class InteractEvent : UnityEvent<GameObject> { }

        [SerializeField] private Camera _viewCamera;
        [SerializeField, Min(0.1f)] private float _maxDistance = 3f;
        [SerializeField] private LayerMask _layers = Physics.DefaultRaycastLayers;
        [SerializeField] private InteractEvent _onSuccessfulInteract = new InteractEvent();

        public void TryInteract()
        {
            if (_viewCamera == null)
                return;

            Ray ray = _viewCamera.ViewportPointToRay(new Vector3(0.5f, 0.5f, 0f));
            if (!Physics.Raycast(ray, out RaycastHit hit, _maxDistance, _layers, QueryTriggerInteraction.Ignore))
                return;

            PrototypeInteractable target = hit.collider.GetComponentInParent<PrototypeInteractable>();
            if (target == null || !target.IsInteractable)
                return;

            target.Interact();
            _onSuccessfulInteract.Invoke(target.gameObject);
        }

        private void OnValidate()
        {
            _maxDistance = Mathf.Max(0.1f, _maxDistance);
        }
    }
}
