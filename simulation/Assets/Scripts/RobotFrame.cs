using UnityEngine;

/// <summary>Converts the robot's base frame to Unity's.
/// Robot (kinematics.py, Inventor): right-handed, X forward, Y left, Z up.
/// Unity: left-handed, Z forward, X right, Y up.</summary>
public static class RobotFrame
{
    /// <summary>A robot point or direction in Unity axes. The unit stays the same.</summary>
    public static Vector3 ToUnity(Vector3 v) => new Vector3(-v.y, v.z, v.x);

    /// <summary>Unity rotation for a right-handed turn of `deg` about a robot axis.
    /// The sign flips because changing handedness mirrors every rotation.</summary>
    public static Quaternion Turn(Vector3 robotAxis, float deg) => Quaternion.AngleAxis(-deg, ToUnity(robotAxis));
}
