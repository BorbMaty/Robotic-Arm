using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Networking;

/// <summary>Shows the arm at the joint angles of the Python controller (`uv run python -m robotic_arm.ui`).
/// It only displays: limits, speed and stop all stay in the controller, the code that will drive the real arm.</summary>
public class ArmView : MonoBehaviour
{
    [Tooltip("State endpoint of robotic_arm.ui")]
    public string url = "http://127.0.0.1:8000/state";
    [Tooltip("Pivots of J1..J6, each the parent of the next (set by SimSetup)")]
    public Transform[] joints;
    [Tooltip("Axis of each joint at the zero pose, robot frame, positive = the software's +q")]
    public Vector3[] axes;
    [Tooltip("Grip point")]
    public Transform grip;
    [Tooltip("Moving parts of the gripper (set by SimSetup from the CAD export)")]
    public Mover[] movers;

    /// <summary>A gripper part. Links and gears turn; a jaw hangs on parallel links, so it only shifts.</summary>
    [Serializable]
    public class Mover
    {
        public string name;
        public Transform pivot;
        public Vector3 axis, arm, rest;   // axis and arm: robot frame, m; arm = from the link's hinge to the jaw, zero for turning parts
        public float ratio;
    }

    const float PollS = 0.03f;   // s between requests; the controller itself moves the arm in small time steps
    string status = "Connecting...", red = "";
    readonly List<Renderer> painted = new();

    /// <summary>The part of the /state answer used here.</summary>
    [Serializable]
    class State
    {
        public float[] angles_deg;
        public float grip_deg;
        public string message, near_a, near_b;
    }

    /// <summary>Puts the arm at six joint angles, degrees, software convention.</summary>
    public void SetAngles(float[] deg)
    {
        if (deg == null || deg.Length != joints.Length)
            throw new ArgumentException($"need {joints.Length} joint angles, got {deg?.Length ?? 0}");
        for (int i = 0; i < joints.Length; i++)
            joints[i].localRotation = RobotFrame.Turn(axes[i], deg[i]);
    }

    /// <summary>Turns the links of the gripper by `deg` from closed; gears and jaws follow.</summary>
    public void SetGrip(float deg)
    {
        foreach (var m in movers)
        {
            var turn = RobotFrame.Turn(m.axis, m.ratio * deg);
            var arm = RobotFrame.ToUnity(m.arm);
            if (m.arm == Vector3.zero) m.pivot.localRotation = turn;
            else m.pivot.localPosition = m.rest + turn * arm - arm;
        }
    }

    /// <summary>Paints two groups of the collision check red, "" for none. Names as in config/collision.toml.</summary>
    public void SetNear(string a, string b)
    {
        if (red == a + b) return;
        red = a + b;
        foreach (var r in painted) r.SetPropertyBlock(null);
        painted.Clear();
        var paint = new MaterialPropertyBlock();
        paint.SetColor("_BaseColor", new Color(0.88f, 0.1f, 0.1f));
        painted.AddRange(new[] { a, b }.SelectMany(Parts));
        foreach (var r in painted) r.SetPropertyBlock(paint);
    }

    /// <summary>Everything visible that moves with one group.</summary>
    IEnumerable<Renderer> Parts(string group)
    {
        if (string.IsNullOrEmpty(group)) return Enumerable.Empty<Renderer>();
        if (group is "Box" or "Display" or "Floor")
            return GameObject.Find(group) is GameObject go ? go.GetComponentsInChildren<Renderer>() : Enumerable.Empty<Renderer>();
        int joint = group == "Forearm" ? 3 : group[1] - '0';   // J0 is the fixed column, right under this object
        var root = joint == 0 ? transform : joints[joint - 1];
        var next = joint < joints.Length ? joints[joint] : null;
        return root.GetComponentsInChildren<Renderer>().Where(r => (next == null || !r.transform.IsChildOf(next)) && r.sharedMaterial.name != "Axis");
    }

    /// <summary>Polls the controller for as long as the scene plays. Without an answer the arm keeps its last pose and
    /// the screen says so: a frozen picture must not look like a standing arm.</summary>
    IEnumerator Start()
    {
        Application.runInBackground = true;   // the touch page in the browser has the focus while you jog
        var wait = new WaitForSecondsRealtime(PollS);
        while (true)
        {
            using (var request = UnityWebRequest.Get(url))
            {
                request.timeout = 2;
                yield return request.SendWebRequest();
                if (request.result == UnityWebRequest.Result.Success) Show(request.downloadHandler.text);
                else status = $"NOT CONNECTED ({request.error}). Start: uv run python -m robotic_arm.ui";
            }
            yield return wait;
        }
    }

    void Show(string json)
    {
        try
        {
            var state = JsonUtility.FromJson<State>(json);
            SetAngles(state.angles_deg);
            SetGrip(state.grip_deg);
            SetNear(state.near_a ?? "", state.near_b ?? "");
            status = string.Join("   ", Array.ConvertAll(state.angles_deg, a => a.ToString("0.0"))) + " deg   " + state.message;
        }
        catch (ArgumentException e) { status = "BAD ANSWER: " + e.Message; }
    }

    void OnGUI()
    {
        float scale = Screen.height / 900f, left = GetComponent<FormulaPanel>().WidthPx / scale;
        GUI.matrix = Matrix4x4.Scale(new Vector3(scale, scale, 1f));
        GUI.Label(new Rect(left + 14, 10, Screen.width / scale - left - 28, 60), status);
    }
}
