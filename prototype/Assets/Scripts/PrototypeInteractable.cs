using UnityEngine;
using UnityEngine.Events;

namespace TimeStop.AndroidPrototype
{
    /// <summary>
    /// Base class for neutral prototype objects that can be activated by
    /// PrototypeRaycastInteractor. Extend this class for individual test props.
    /// </summary>
    public abstract class PrototypeInteractable : MonoBehaviour
    {
        [SerializeField] private bool _isInteractable = true;
        [SerializeField] private UnityEvent _onInteracted = new UnityEvent();

        public bool IsInteractable => _isInteractable;

        public virtual void Interact()
        {
            if (_isInteractable)
                _onInteracted.Invoke();
        }
    }
}
