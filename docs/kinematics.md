# The formulas behind the arm

Every formula the software uses to move and check the slim arm, with one worked example. The numbers come from
`config/arm.toml` and `config/loads.toml` (2026-12-24). To see them live: start `uv run python -m robotic_arm.ui`, press Play
in the Unity simulation (`simulation/README.md`), F switches the panel.

Source for the methods: J. J. Craig, *Introduction to Robotics*, 3rd ed.: frames ch. 2-3, inverse kinematics ch. 4,
Jacobian ch. 5.

| Symbol | Meaning | Value |
|---|---|---|
| $h$ | floor to shoulder axis | 180.4 mm |
| $L_2$, $L_3$, $L_t$ | upper arm, forearm, wrist centre to grip point | 90, 200.2, 100 mm |
| $q_1 \dots q_6$ | joint angles, zero = arm straight out along X | rad in formulas |
| $c_{23}$, $s_{23}$ | $\cos(q_2+q_3)$, $\sin(q_2+q_3)$ | |

![Geometry](img/kinematics_geometry.png)

**Example pose** in every section (the start pose of the UI): $q = (0, 60, -90, 0, -60, 0)$ deg, tool straight down.

## 1. Forward kinematics: where is the tool?

Each joint adds one rotation. Lifting is a turn about $-Y$, rolling a turn about $+X$:

$$R = R_z(q_1)\,R_y(-(q_2+q_3))\,R_x(q_4)\,R_y(-q_5)\,R_x(q_6)$$

The wrist centre $p_w$ depends on the first three joints only, because the axes of J4, J5 and J6 meet there:

$$r_w = L_2 c_2 + L_3 c_{23}, \qquad p_w = \begin{bmatrix} r_w \cos q_1 \\ r_w \sin q_1 \\ h + L_2 s_2 + L_3 s_{23} \end{bmatrix}, \qquad p = p_w + L_t\,R\,e_x$$

Example: $r_w = 90 \cdot 0.5 + 200.2 \cdot 0.866 = 218.4$ mm and $z_w = 180.4 + 77.9 - 100.1 = 158.2$ mm. The tool points
down, so the grip point is 100 mm lower: **(218.4, 0, 58.2) mm**.

Code: `kinematics.forward`.

## 2. Inverse kinematics: which angles reach a pose?

Because the wrist axes meet in one point, position and orientation split into two small problems (Pieper's method).

1. Step back from the grip point to the wrist centre: $p_w = p - L_t\,R\,e_x$.
2. Base: $q_1 = \operatorname{atan2}(p_{w,y},\, p_{w,x})$, or 180 deg further (reaching over the back).
3. Elbow, law of cosines with $z' = p_{w,z} - h$:

$$\cos q_3 = \frac{r_w^2 + z'^2 - L_2^2 - L_3^2}{2 L_2 L_3}$$

4. Shoulder: $q_2 = \operatorname{atan2}(z', r_w) - \operatorname{atan2}(L_3 s_3,\; L_2 + L_3 c_3)$.
5. Wrist: $q_4, q_5, q_6$ from the rotation that is left, $\left(R_z(q_1) R_y(-(q_2+q_3))\right)^T R$.

Two choices each for base, elbow and wrist give up to 8 solutions. The software drops those outside the joint limits and
takes the one closest to the present angles.

Example: $z' = -22.2$ mm, so $\cos q_3 = (218.4^2 + 22.2^2 - 90^2 - 200.2^2) / (2 \cdot 90 \cdot 200.2) = 0$ and $q_3 = \pm 90$ deg.
Only $-90$ fits this pose within the limits: one solution is left, the example pose itself.

**What the limits do to the reach.** J3 stops at 114 deg, so the wrist centre can't come closer to the shoulder than
$\sqrt{L_2^2 + L_3^2 + 2 L_2 L_3 \cos 114°} = 183$ mm, and it can't go further than $L_2 + L_3 = 290$ mm. With the tool straight
down that leaves a band about 11 cm wide on the floor:

![Reach with the tool down](img/kinematics_reach_tool_down.png)

Code: `kinematics.inverse`.

## 3. Jacobian: how does the tool move when the joints turn?

$$\begin{bmatrix} v \\ \omega \end{bmatrix} = J(q)\,\dot q, \qquad J_i = \begin{bmatrix} a_i \times (p - p_i) \\ a_i \end{bmatrix}$$

$a_i$ is the axis of joint $i$, $p_i$ a point on it, $p$ the grip point. The top half is the lever arm turned by 90 deg: a joint
moves the tool more the further away it is. The orange arrows in the simulation are the $a_i$.

Example (rows 1-3 in m/rad):

$$J = \begin{bmatrix}
0 & 0.122 & 0.200 & 0 & 0.100 & 0 \\
0.218 & 0 & 0 & 0.087 & 0 & 0 \\
0 & 0.218 & 0.173 & 0 & 0 & 0 \\
0 & 0 & 0 & 0.866 & 0 & 0 \\
0 & -1 & -1 & 0 & -1 & 0 \\
1 & 0 & 0 & -0.5 & 0 & -1
\end{bmatrix}$$

Reading column 2: turning J2 by 1 deg (0.01745 rad) lifts the grip point by $0.218 \cdot 0.01745 = 3.8$ mm and moves it 2.1 mm
outwards.

Code: `kinematics.jacobian`. A test compares it with the numerically measured change of the pose.

## 4. Singular poses: when does the arm lose a direction?

Where $\det J = 0$ the joints can't produce every motion any more, and close to it a slow tool needs very fast joints. For
this arm (spherical wrist, no side offset) the determinant splits into factors:

$$|\det J| = L_2\,L_3\,|\sin q_3|\,|r_w|\,|\sin q_5|$$

| Factor is zero | Pose | What is lost |
|---|---|---|
| $\sin q_3$ | elbow straight | moving further out along the arm |
| $r_w$ | wrist centre above the base axis | sideways motion; J1 only spins the wrist on the spot |
| $\sin q_5$ | wrist straight | J4 and J6 turn about the same line |

Example: $0.0900 \cdot 0.2002 \cdot 1 \cdot 0.2184 \cdot 0.866 = 3.41 \cdot 10^{-3}$, far from singular. The panel warns within 10 deg of the
two straight poses and within 20 mm of the base axis; these limits were chosen by eye.

Code: `analysis.singularity`.

## 5. Holding torque: can the motors carry it?

The transposed Jacobian turns forces into joint torques: $\tau = J^T F$. For the arm's own weight, every part $k$ gets the
Jacobian of its centre of mass, and only the height row counts:

$$\tau = g \sum_k m_k\,J_{z,k}^T, \qquad \tau_{available} = \tau_{motor}\,N\,\eta, \qquad SF = \frac{\tau_{available}}{|\tau|}$$

$N$ is the gear ratio, $\eta = 0.7$ the assumed efficiency. The motor torques are assumed too; nothing was measured yet.

Worst case for J2 is the level arm, where every lever is longest. There $J_{z,k}$ is just the distance from the shoulder:

| Part | m [kg] | x [m] | m x [kg m] |
|---|---|---|---|
| J2 output and upper arm link | 0.287 | 0.018 | 0.0053 |
| J3 parts on the upper arm | 0.106 | 0.090 | 0.0095 |
| J3 elbow drive | 0.542 | 0.092 | 0.0498 |
| J4 drive and output | 0.454 | 0.170 | 0.0773 |
| J5 drive and output | 0.392 | 0.264 | 0.1035 |
| J6 drive | 0.241 | 0.303 | 0.0730 |
| Gripper and flange | 0.160 | 0.358 | 0.0573 |
| **Payload** | 0.500 | 0.390 | **0.1951** |
| Sum | | | 0.571 |

$\tau_2 = 9.81 \cdot 0.571 = 5.60$ N m, available $0.25 \cdot 66 \cdot 0.7 = 11.55$ N m, so $SF = 2.06$. The payload alone is 34 % of it.
In the example pose J2 needs 3.53 N m and J3 2.44 N m.

Code: `loads.jacobians`, `loads.capacity`, `analysis.analyse`.

## 6. Motor steps: what is sent to the Unos?

$$n_i = \operatorname{round}\left(q_i\,\frac{200 \cdot 8 \cdot N_i}{2\pi}\right), \qquad \dot q_{i,max} = \frac{f_{max}}{200 \cdot 8 \cdot N_i / 360°}$$

200 full steps per turn, 1/8 microstepping, $f_{max} = 2400$ steps/s. All joints get the same duration, set by the slowest one,
so they arrive together.

| Joint | Ratio $N$ | Steps per deg | Top speed [deg/s] |
|---|---|---|---|
| J1 | 11 | 48.9 | 49.1 |
| J2 | 66 | 293.3 | 8.2 |
| J3 | 42 | 186.7 | 12.9 |
| J4 | 25 | 111.1 | 21.6 |
| J5 | 31.11 | 138.3 | 17.4 |
| J6 | 5 | 22.2 | 108.0 |

The step size is not the accuracy: play in the printed gears will be much larger and is not known yet.

Code: `motion.plan_move`.

## 7. Tipping: does the box stay down?

For every edge of the footprint, $d_k$ is the distance of mass $k$ from the edge, positive on the inside:

$$SF_{tip} = \frac{\sum_{d_k > 0} m_k\,g\,d_k}{\sum_{d_k < 0} m_k\,g\,|d_k|}$$

Below 1 the box tips. Lowest value with the arm level and 500 g, over the whole J1 range: **2.25**, and **1.53** with an extra
5 N push down at the grip point. This assumes a hard, flat floor. A sudden stop: `docs/simulation-report.md`.

Code: `loads.tipping_at`, `loads.tipping_factor`.
