using UnityEngine;

/// Put on a rotating object. "Freeze" stops it for freezeSeconds, tints it, then cooldownSeconds before it can be frozen again.
[RequireComponent(typeof(Renderer))]
public class FreezeTarget : MonoBehaviour
{
    public Vector3 degreesPerSecond = new Vector3(0f, 90f, 0f);
    public float freezeSeconds = 3f;
    public float cooldownSeconds = 1f;
    public Color frozenColor = new Color(0.4f, 0.85f, 1f);

    Material mat;
    Color normalColor;
    float frozenUntil = -1f, readyAt;
    bool frozen;

    void Start()
    {
        mat = GetComponent<Renderer>().material;   // per-object copy, so other cubes don't change
        normalColor = mat.color;
        GestureBus.Instance.OnGesture += HandleGesture;
    }

    void OnDestroy()
    {
        if (GestureBus.Instance != null) GestureBus.Instance.OnGesture -= HandleGesture;
    }

    void HandleGesture(string name, float confidence, string source)
    {
        if (name != "Freeze" || Time.time < readyAt) return;
        frozen = true;
        frozenUntil = Time.time + freezeSeconds;
        readyAt = frozenUntil + cooldownSeconds;
        mat.color = frozenColor;
    }

    void Update()
    {
        if (frozen && Time.time >= frozenUntil)
        {
            frozen = false;
            mat.color = normalColor;
        }
        if (!frozen) transform.Rotate(degreesPerSecond * Time.deltaTime);
    }
}
