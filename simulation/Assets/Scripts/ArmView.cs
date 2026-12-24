using System;
using System.Collections;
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
    [Tooltip("Pivots of the two gripper fingers (set by SimSetup)")]
    public Transform fingerA, fingerB;

    const float PollS = 0.03f;   // s between requests; the controller itself moves the arm in small time steps
    string status = "Connecting...";

    /// <summary>The part of the /state answer used here.</summary>
    [Serializable]
    class State
    {
        public float[] angles_deg;
        public float grip_deg;
        public string message;
    }

    /// <summary>Puts the arm at six joint angles, degrees, software convention.</summary>
    public void SetAngles(float[] deg)
    {
        if (deg == null || deg.Length != joints.Length)
            throw new ArgumentException($"need {joints.Length} joint angles, got {deg?.Length ?? 0}");
        for (int i = 0; i < joints.Length; i++)
            joints[i].localRotation = RobotFrame.Turn(axes[i], deg[i]);
    }

    /// <summary>Opens the gripper by `deg` per finger, 0 = closed. The fingers are geared together, so they mirror.</summary>
    public void SetGrip(float deg)
    {
        fingerA.localRotation = RobotFrame.Turn(Vector3.forward, deg);   // robot +Z: finger A swings to the left (+Y)
        fingerB.localRotation = RobotFrame.Turn(Vector3.forward, -deg);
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
