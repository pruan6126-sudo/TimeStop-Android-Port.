using UnityEngine;
using UnityEngine.UI;

namespace TimeStop.AndroidPrototype
{
    /// <summary>Connects a standard UI Button to the persistent prototype pause router.</summary>
    [RequireComponent(typeof(Button))]
    public sealed class PrototypePauseResumeButton : MonoBehaviour
    {
        [SerializeField] private PrototypeActionRouter _router;
        private Button _button;

        private void Awake()
        {
            _button = GetComponent<Button>();
        }

        private void OnEnable()
        {
            if (_button == null)
                _button = GetComponent<Button>();
            _button.onClick.AddListener(Resume);
        }

        private void OnDisable()
        {
            if (_button != null)
                _button.onClick.RemoveListener(Resume);
        }

        public void Resume()
        {
            if (_router != null)
                _router.Resume();
        }
    }
}
