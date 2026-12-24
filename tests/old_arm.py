"""The arm before the slim redesign, fixed here for tests that need its exact numbers.

Several regression tests replay a pose or a rounding case that only exists with this
geometry, these limits or these ratios. `config/arm.toml` follows the real arm instead.
"""

import numpy as np

from robotic_arm.kinematics import Arm

OLD_ARM = Arm(
    shoulder_height=0.16,
    upper_arm=0.11,
    forearm=0.10,
    tool=0.10,
    side_offset=0.071,
    q_min=np.radians([-150, -175, -175, -175, -175, -175]),
    q_max=np.radians([150, 175, 175, 175, 175, 175]),
    min_height=-0.001,
)
OLD_RATIO = np.array([10.0, 60, 30, 10, 30, 5])
