using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

/// <summary>Keeps the whole scene in view in any window size, beside the formula sidebar.
/// Drag = turn, wheel = zoom, R = back to the full view.</summary>
[RequireComponent(typeof(Camera))]
public class ViewCamera : MonoBehaviour
{
    [Tooltip("Base box and display (set by SimSetup); the arm is followed live")]
    public Bounds[] still;
    public ArmView arm;
    public FormulaPanel panel;

    const float StartYaw = 215f, StartPitch = 24f, ArmRadius = 0.07f, FollowS = 0.4f;   // m around the arm's centre line; s to follow a moving arm
    float yaw = StartYaw, pitch = StartPitch, zoom = 1f;
    Vector3 fit;   // camera position in its own axes
    bool placed;

    void LateUpdate()
    {
        var mouse = Mouse.current;
        var cam = GetComponent<Camera>();
        if (mouse != null && cam.pixelRect.Contains(mouse.position.ReadValue()))
        {
            if (mouse.leftButton.isPressed || mouse.rightButton.isPressed)
            {
                var move = mouse.delta.ReadValue() * (180f / Screen.height);   // a full window height turns 180 deg
                placed = false;   // turning must not lag behind the mouse
                yaw += move.x;
                pitch = Mathf.Clamp(pitch - move.y, 3f, 88f);   // never under the floor
            }
            float wheel = mouse.scroll.ReadValue().y;
            if (wheel != 0f) zoom = Mathf.Clamp(zoom * (wheel > 0f ? 0.9f : 1.1f), 0.2f, 2f);
        }
        if (Keyboard.current != null && Keyboard.current.rKey.wasPressedThisFrame) { yaw = StartYaw; pitch = StartPitch; zoom = 1f; placed = false; }
        Fit(cam, (float)Screen.width / Screen.height, panel.WidthPx / Screen.width);
    }

    /// <summary>Everything that has to be in the picture now, world coordinates.</summary>
    public IEnumerable<Vector3> Points()
    {
        foreach (var b in still) foreach (var p in Corners(b)) yield return p;
        foreach (var t in new[] { arm.joints[1], arm.joints[2], arm.joints[3], arm.joints[4], arm.joints[5], arm.grip })
            foreach (var p in Corners(new Bounds(t.position, Vector3.one * (2f * ArmRadius)))) yield return p;
    }

    static IEnumerable<Vector3> Corners(Bounds b)
    {
        for (int i = 0; i < 8; i++)
            yield return b.center + Vector3.Scale(b.extents, new Vector3((i & 1) * 2 - 1, (i & 2) - 1, (i & 4) / 2 - 1));
    }

    /// <summary>Places the camera as close as it can be with all `Points` in the picture, centred.
    /// A point (x, y, z) in camera axes is visible if |x - X| &lt;= (z - Z) tan(half angle). The largest x - z tan and the
    /// smallest x + z tan are the two edges, so X lies halfway and Z follows from their distance; the same for Y.</summary>
    /// <param name="windowAspect">width / height of the whole window</param>
    /// <param name="sidebar">part of the width the sidebar takes, 0..1</param>
    public void Fit(Camera cam, float windowAspect, float sidebar)
    {
        cam.rect = new Rect(sidebar, 0f, 1f - sidebar, 1f);
        // 0.92: a little air around the scene
        float tanV = 0.92f * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad), tanH = tanV * windowAspect * (1f - sidebar);
        var rot = Quaternion.Euler(pitch, yaw, 0f);
        var toCam = Quaternion.Inverse(rot);
        Vector2 lo = Vector2.negativeInfinity, hi = Vector2.positiveInfinity;
        float near = float.PositiveInfinity, far = float.NegativeInfinity;
        foreach (var point in Points())
        {
            var c = toCam * point;
            lo = Vector2.Max(lo, new Vector2(c.x - c.z * tanH, c.y - c.z * tanV));
            hi = Vector2.Min(hi, new Vector2(c.x + c.z * tanH, c.y + c.z * tanV));
            near = Mathf.Min(near, c.z);
            far = Mathf.Max(far, c.z);
        }
        var target = new Vector3((lo.x + hi.x) / 2f, (lo.y + hi.y) / 2f,
            Mathf.Min((hi.x - lo.x) / (2f * tanH), (hi.y - lo.y) / (2f * tanV)));
        fit = placed ? Vector3.Lerp(fit, target, 1f - Mathf.Exp(-Time.deltaTime / FollowS)) : target;
        placed = true;
        float toMiddle = (near + far) / 2f - fit.z;
        transform.SetPositionAndRotation(rot * (fit + Vector3.forward * (toMiddle * (1f - zoom))), rot);
    }

    /// <summary>The next Fit jumps to its place instead of gliding (pictures, tests).</summary>
    public void Snap() => placed = false;
}
