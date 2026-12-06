using TMPro;
using UnityEngine;

/// Shows connection state and the last gesture with confidence and source. Source is always shown (project rule).
[RequireComponent(typeof(TMP_Text))]
public class GestureHUD : MonoBehaviour
{
    TMP_Text text;
    string state = "disconnected";
    string last = "none yet";

    void Start()
    {
        text = GetComponent<TMP_Text>();
        var bus = GestureBus.Instance;
        state = bus.State;
        bus.OnStatus += HandleStatus;
        bus.OnGesture += HandleGesture;
        Refresh();
    }

    void OnDestroy()
    {
        if (GestureBus.Instance == null) return;
        GestureBus.Instance.OnStatus -= HandleStatus;
        GestureBus.Instance.OnGesture -= HandleGesture;
    }

    void HandleStatus(string s) { state = s; Refresh(); }

    void HandleGesture(string name, float confidence, string source)
    {
        last = $"{name} {confidence:0.00} {source}";
        Refresh();
    }

    void Refresh() => text.text = $"Service: {state}\nLast: {last}";
}
