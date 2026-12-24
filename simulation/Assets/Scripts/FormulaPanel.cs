using System;
using System.Collections;
using System.Text;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Networking;

/// <summary>F key: the formulas with the numbers of the current pose, and arrows on the joint axes.
/// All numbers come from robotic_arm.analysis (GET /analysis), so the formulas live in one place.</summary>
public class FormulaPanel : MonoBehaviour
{
    public string url = "http://127.0.0.1:8000/analysis";
    [Tooltip("Axis arrows, shown together with the panel (set by SimSetup)")]
    public GameObject[] arrows;
    public bool visible = true;

    const float PollS = 0.1f;
    static readonly string[] Rows = { "vx", "vy", "vz", "wx", "wy", "wz" };
    string text = "waiting for the controller...";
    GUIStyle style;

    /// <summary>The /analysis answer.</summary>
    [Serializable]
    class Analysis
    {
        public float[] angles_deg, jacobian, torque_nm, available_nm;
        public float det, payload_kg;
        public string singular;
    }

    void Update()
    {
        if (Keyboard.current != null && Keyboard.current.fKey.wasPressedThisFrame) visible = !visible;
        foreach (var arrow in arrows) if (arrow.activeSelf != visible) arrow.SetActive(visible);
    }

    IEnumerator Start()
    {
        var wait = new WaitForSecondsRealtime(PollS);
        while (true)
        {
            if (visible)
                using (var request = UnityWebRequest.Get(url))
                {
                    request.timeout = 2;
                    yield return request.SendWebRequest();
                    // Old numbers next to a new pose would be wrong, so an error replaces them.
                    text = request.result == UnityWebRequest.Result.Success
                        ? Describe(request.downloadHandler.text) : "no numbers: " + request.error;
                }
            yield return wait;
        }
    }

    /// <summary>The panel text (rich text) for one /analysis answer.</summary>
    public static string Describe(string json)
    {
        Analysis a;
        try { a = JsonUtility.FromJson<Analysis>(json); }
        catch (ArgumentException e) { return "bad answer: " + e.Message; }
        if (a?.jacobian?.Length != 36 || a.torque_nm?.Length != 6 || a.available_nm?.Length != 6)
            return "bad answer: incomplete";
        var s = new StringBuilder("<b>Jacobian   [v; w] = J * dq/dt</b>\ncolumn i = [ a_i x (p - p_i) ; a_i ]\n\n         J1      J2      J3      J4      J5      J6\n");
        for (int r = 0; r < 6; r++)
        {
            s.Append(Rows[r]).Append("  ");
            for (int c = 0; c < 6; c++) s.Append($"{a.jacobian[6 * r + c],8:0.000}");
            s.Append(r < 3 ? "  m/rad\n" : "\n");
        }
        s.Append("\n<b>Singularity</b>   |det J| = L2 L3 |sin q3| |r_w| |sin q5|\n");
        s.Append($"|det J| = {Mathf.Abs(a.det) * 1000f:0.000} e-3   ");
        s.Append(string.IsNullOrEmpty(a.singular) ? "<color=#80ff80>ok</color>\n" : $"<color=#ff8060>NEAR: {a.singular}</color>\n");
        s.Append($"\n<b>Holding torque</b>   tau = sum( J_k^T m_k g ),  {a.payload_kg:0.0} kg payload\navailable = motor * ratio * efficiency (motor and efficiency assumed)\n\n      needs   available   SF\n");
        for (int j = 0; j < 6; j++)
        {
            float need = Mathf.Abs(a.torque_nm[j]), sf = a.available_nm[j] / Mathf.Max(need, 1e-6f);
            string color = sf < 1f ? "#ff6060" : sf < 2f ? "#ffc040" : "#80ff80";   // slips / under the target of 2 / ok
            s.Append($"J{j + 1} {a.torque_nm[j],8:0.00} {a.available_nm[j],9:0.00}   <color={color}>{(sf > 99f ? ">99" : sf.ToString("0.0"))}</color>\n");
        }
        return s.ToString();
    }

    /// <summary>Width of the sidebar in pixels, 0 when hidden; ViewCamera draws beside it.</summary>
    public float WidthPx => visible ? DesignWidth * Scale : 0f;

    // Laid out for a 900 px high window and scaled to the real one; never wider than 38 % of it.
    const float DesignWidth = 580f, DesignHeight = 900f;
    static float Scale => Mathf.Min(Screen.height / DesignHeight, 0.38f * Screen.width / DesignWidth);

    void OnGUI()
    {
        GUI.matrix = Matrix4x4.Scale(new Vector3(Scale, Scale, 1f));
        float height = Screen.height / Scale;
        // Columns only line up in a fixed-width font.
        style ??= new GUIStyle(GUI.skin.label)
        {
            font = Font.CreateDynamicFontFromOSFont(new[] { "Consolas", "DejaVu Sans Mono", "Courier New" }, 14),
            alignment = TextAnchor.UpperLeft, richText = true, normal = { textColor = Color.white },
        };
        if (visible)
        {
            GUI.DrawTexture(new Rect(0, 0, DesignWidth, height), Texture2D.whiteTexture, ScaleMode.StretchToFill, false, 0f,
                new Color(0.10f, 0.08f, 0.14f), 0f, 0f);
            GUI.Label(new Rect(16, 14, DesignWidth - 24, height - 28), text, style);
        }
        GUI.Label(new Rect((visible ? DesignWidth : 0f) + 14, height - 30, 700, 24),
            "F: formulas   drag: turn   wheel: zoom   R: full view", style);
    }
}
