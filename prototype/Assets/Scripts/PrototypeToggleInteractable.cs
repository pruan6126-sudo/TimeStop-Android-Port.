using UnityEngine;

namespace TimeStop.AndroidPrototype
{
    /// <summary>
    /// Simple neutral test prop: each successful raycast interaction toggles
    /// the assigned target GameObject. Assign a separate visual/door object.
    /// </summary>
    public sealed class PrototypeToggleInteractable : PrototypeInteractable
    {
        [SerializeField] private GameObject _targetObject;

        public override void Interact()
        {
            if (!IsInteractable)
                return;

            base.Interact();
            if (_targetObject != null)
                _targetObject.SetActive(!_targetObject.activeSelf);
        }
    }
}
