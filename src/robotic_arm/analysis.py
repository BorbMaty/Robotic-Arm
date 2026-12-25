"""The formulas behind one pose, as numbers: Jacobian, singularity and holding torque.

Served by `robotic_arm.ui` as GET /analysis for the touchscreen page and the Unity simulation.
"""

import numpy as np

from robotic_arm.kinematics import Arm, jacobian
from robotic_arm.loads import G, capacity, jacobians, masses
from robotic_arm.motion import Drives

# Warn this close to a singular pose. Display limits chosen by eye, not from the hardware.
NEAR_DEG = 10
NEAR_M = 0.02


def singularity(arm: Arm, q) -> str:
    """Which singular poses are near, empty if none.

    From |det J| = L2 L3 |sin q3| |r| |cos q5|: each factor that goes to zero takes one direction of motion away.
    r = horizontal distance, along the arm, from the base axis to the point where J5 and J6 meet.
    """
    near = np.sin(np.radians(NEAR_DEG))
    r_wrist = (
        arm.upper_arm * np.cos(q[1])
        + arm.forearm * np.cos(q[1] + q[2])
        - arm.wrist_rise * np.sin(q[1] + q[2] + q[3])
    )
    found = [
        (abs(np.sin(q[2])) < near, "elbow straight (q3 near 0)"),
        (abs(r_wrist) < NEAR_M, "wrist beside the base axis"),
        (abs(np.cos(q[4])) < near, "J6 parallel to J4 (q5 near 90)"),
    ]
    return ", ".join(text for hit, text in found if hit)


def analyse(arm: Arm, drives: Drives, loads: dict, q) -> dict:
    """Jacobian, singularity and holding torques of one pose, ready for JSON.

    Args:
        arm, drives: geometry and drive train.
        loads: from `load_loads`; expected weights, heaviest payload.
        q: six joint angles, rad.
    Returns:
        angles_deg; jacobian (36 numbers, row by row); det; singular (text, "" if none);
        payload_kg; torque_nm (gravity, signed: + = the motor must lift);
        available_nm (motor x ratio x efficiency).
    """
    jac = jacobian(arm, q)
    payload_kg = max(loads["payload"]["masses_kg"])
    parts = masses(loads, "expected", payload_kg)
    lift = jacobians(arm, q, parts)[1][
        :, 2
    ]  # height gained per rad, per mass and joint
    torque = G * np.array([m.kg for m in parts]) @ lift
    return {
        "angles_deg": np.degrees(q).round(2).tolist(),
        "jacobian": jac.round(4).ravel().tolist(),
        "det": float(np.linalg.det(jac)),
        "singular": singularity(arm, q),
        "payload_kg": payload_kg,
        "torque_nm": torque.round(3).tolist(),
        "available_nm": capacity(loads, drives).round(3).tolist(),
    }
