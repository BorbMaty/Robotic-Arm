# The formulas behind the arm

Every formula the software uses to move and check the UR-type arm, with one worked example. The numbers come from
`config/arm.toml` and `config/loads.toml` (2026-12-25). To see them live: start `uv run python -m robotic_arm.ui`, press Play
in the Unity simulation (`simulation/README.md`), F switches the panel.

Source for the methods: J. J. Craig, *Introduction to Robotics*, 3rd ed.: frames ch. 2-3, inverse kinematics ch. 4,
Jacobian ch. 5.

| Symbol | Meaning | Value |
|---|---|---|
| $h$ | table to J2 axis | 196 mm |
| $L_2$, $L_3$ | upper arm (J2 to J3), forearm (J3 to J4) | 110, 100 mm |
| $d$ | J5 axis beside the middle plane of the arm, + = left | -72.3 mm |
| $e$ | J4 axis to J6 axis, along J5 | 60.5 mm |
| $L_t$ | J5 axis to grip point | 86.5 mm |
| $q_1 \dots q_6$ | joint angles, zero = arm straight out along X | rad in formulas |
| $\varphi$ | $q_2+q_3+q_4$, tilt of the wrist from the horizontal | |

J2, J3 and J4 have parallel axes, like on a UR3, and the last three axes do **not** meet in one point.

![Geometry](img/kinematics_geometry.png)

**Example pose** in every section (the start pose of the UI): $q = (0, 60, -90, -60, 0, 0)$ deg, tool straight down, so $\varphi = -90$ deg.

## 1. Forward kinematics: where is the tool?

Lifting is a turn about $-Y$. The three lifts add up to one, then J5 turns about the wrist's own Z and J6 about the tool:

$$R = R_z(q_1)\,R_y(-\varphi)\,R_z(q_5)\,R_x(q_6)$$

The point $p_6$ where the J5 and J6 axes meet, seen in the arm's own vertical plane ($r$ outwards, $z$ up):

$$r = L_2 c_2 + L_3 c_{23} - e \sin\varphi, \qquad z = h + L_2 s_2 + L_3 s_{23} + e \cos\varphi$$

$$p_6 = \begin{bmatrix} r \cos q_1 - d \sin q_1 \\ r \sin q_1 + d \cos q_1 \\ z \end{bmatrix}, \qquad p = p_6 + L_t\,R\,e_x$$

Example: $r = 55 + 86.6 + 60.5 = 202.1$ mm and $z = 196 + 95.3 - 50 + 0 = 241.3$ mm. The tool points down, so the grip
point is 86.5 mm lower: **(202.1, -72.3, 154.8) mm**.

Code: `kinematics.link_frames`, `kinematics.forward`.

## 2. Inverse kinematics: which angles reach a pose?

Three parallel axes also give a closed-form solution (Pieper's second case). The trick: J2, J3 and J4 move $p_6$ only inside one
vertical plane, which stays at the distance $d$ from the base axis.

1. Step back from the grip point: $p_6 = p - L_t\,R\,e_x$.
2. Base: $r = \pm\sqrt{p_{6,x}^2 + p_{6,y}^2 - d^2}$ and $q_1 = \operatorname{atan2}(p_{6,y}, p_{6,x}) - \operatorname{atan2}(d, r)$. Minus = reaching over the back.
3. Wrist, from $M = R_z(q_1)^T R$: $q_5 = \operatorname{atan2}(M_{21}, \pm\sqrt{M_{22}^2 + M_{23}^2})$, then $q_6$ from the second row and the
   tilt $\varphi$ from the first column of $M$.
4. Step back to the J4 axis: $x = r + e \sin\varphi$, $z' = p_{6,z} - h - e \cos\varphi$. What is left is a flat arm with two links.
5. Elbow, law of cosines: $\cos q_3 = \dfrac{x^2 + z'^2 - L_2^2 - L_3^2}{2 L_2 L_3}$
6. Shoulder: $q_2 = \operatorname{atan2}(z', x) - \operatorname{atan2}(L_3 s_3,\; L_2 + L_3 c_3)$, and $q_4 = \varphi - q_2 - q_3$.

Two choices each for base, wrist and elbow give up to 8 solutions. The software drops those outside the joint limits and
takes the one closest to the present angles.

Example: $x = 202.1 - 60.5 = 141.6$ mm, $z' = 241.3 - 196 = 45.3$ mm, so
$\cos q_3 = (141.6^2 + 45.3^2 - 110^2 - 100^2) / (2 \cdot 110 \cdot 100) = 0$ and $q_3 = \pm 90$ deg. $+90$ would need $q_4 = -155.5$ deg, past the
limit of $-147$: one solution is left, the example pose itself.

**Reach with the tool straight down**, in the plane J1 = 0:

![Reach with the tool down](img/kinematics_reach_tool_down.png)

The picture knows only lengths and joint limits. The map on the touchscreen page also has the collisions in it.

Code: `kinematics.inverse`.

## 3. Jacobian: how does the tool move when the joints turn?

$$\begin{bmatrix} v \\ \omega \end{bmatrix} = J(q)\,\dot q, \qquad J_i = \begin{bmatrix} a_i \times (p - p_i) \\ a_i \end{bmatrix}$$

$a_i$ is the axis of joint $i$, $p_i$ a point on it, $p$ the grip point. The top half is the lever arm turned by 90 deg: a joint
moves the tool more the further away it is. The orange arrows in the simulation are the $a_i$.

Example (rows 1-3 in m/rad):

$$J = \begin{bmatrix}
0.072 & 0.041 & 0.136 & 0.086 & 0 & 0 \\
0.202 & 0 & 0 & 0 & 0.086 & 0 \\
0 & 0.202 & 0.147 & 0.060 & 0 & 0 \\
0 & 0 & 0 & 0 & 1 & 0 \\
0 & -1 & -1 & -1 & 0 & 0 \\
1 & 0 & 0 & 0 & 0 & -1
\end{bmatrix}$$

Reading column 2: turning J2 by 1 deg (0.01745 rad) lifts the grip point by $0.202 \cdot 0.01745 = 3.5$ mm and moves it 0.7 mm
outwards.

Code: `kinematics.jacobian`. A test compares it with the numerically measured change of the pose.

## 4. Singular poses: when does the arm lose a direction?

Where $\det J = 0$ the joints can't produce every motion any more, and close to it a slow tool needs very fast joints. For
this arm the determinant splits into factors:

$$|\det J| = L_2\,L_3\,|\sin q_3|\,|r|\,|\cos q_5|$$

| Factor is zero | Pose | What is lost |
|---|---|---|
| $\sin q_3$ | elbow straight | moving further out along the arm |
| $r$ | $p_6$ beside the base axis | sideways motion in the arm's plane |
| $\cos q_5$ | J5 at +-90 deg, tool square to the arm | J6 is parallel to J2, J3 and J4 |

Example: $0.110 \cdot 0.100 \cdot 1 \cdot 0.2021 \cdot 1 = 2.22 \cdot 10^{-3}$, far from singular. The panel warns within 10 deg of the
first and the last, and within 20 mm of the base axis; these limits were chosen by eye.

Code: `analysis.singularity`.

## 5. Holding torque: can the motors carry it?

The transposed Jacobian turns forces into joint torques: $\tau = J^T F$. For the arm's own weight, every part $k$ gets the
Jacobian of its centre of mass, and only the height row counts:

$$\tau = g \sum_k m_k\,J_{z,k}^T, \qquad \tau_{available} = \tau_{motor}\,N\,\eta, \qquad SF = \frac{\tau_{available}}{|\tau|}$$

$N$ is the gear ratio, $\eta = 0.7$ the assumed efficiency. The motor torques are assumed too; nothing was measured yet.

With the arm level at the zero pose $J_{z,k}$ is just the distance from the shoulder:

| Part | m [kg] | x [m] | m x [kg m] |
|---|---|---|---|
| J2 drive and upper arm | 1.006 | 0.001 | 0.0013 |
| J3 drive | 0.598 | 0.107 | 0.0641 |
| J3 output and forearm | 0.220 | 0.115 | 0.0254 |
| J4 drive and output | 0.437 | 0.208 | 0.0910 |
| J5 drive and output | 0.381 | 0.209 | 0.0798 |
| J6 drive, output and flange | 0.347 | 0.211 | 0.0733 |
| Gripper | 0.118 | 0.273 | 0.0322 |
| **Payload** | 0.500 | 0.297 | **0.1482** |
| Sum | | | 0.515 |

$\tau_2 = 9.81 \cdot 0.515 = 5.06$ N m, available $0.25 \cdot 72 \cdot 0.7 = 12.60$ N m, so $SF = 2.49$. The worst case is a little worse:
with the wrist tilted 45 deg down (J4) the tool reaches 32 mm further out, J2 needs **5.34 N m** and $SF = 2.36$.
In the example pose J2 needs 3.44 N m and J3 2.04 N m.

The heavy J2 motor sits on the shoulder axis and weighs nothing for J2: that is why the UR layout carries more with the same motor.

Code: `loads.jacobians`, `loads.capacity`, `analysis.analyse`.

## 6. Motor steps: what is sent to the Unos?

$$n_i = \operatorname{round}\left(q_i\,\frac{200 \cdot 8 \cdot N_i}{2\pi}\right), \qquad \dot q_{i,max} = \frac{f_{max}}{200 \cdot 8 \cdot N_i / 360°}$$

200 full steps per turn, 1/8 microstepping, $f_{max} = 2400$ steps/s. All joints get the same duration, set by the slowest one,
so they arrive together.

| Joint | Ratio $N$ | Steps per deg | Top speed [deg/s] |
|---|---|---|---|
| J1 | 11 | 48.9 | 49.1 |
| J2 | 72 | 320.0 | 7.5 |
| J3 | 42 | 186.7 | 12.9 |
| J4 | 36 | 160.0 | 15.0 |
| J5 | 25 | 111.1 | 21.6 |
| J6 | 5 | 22.2 | 108.0 |

The step size is not the accuracy: play in the printed gears will be much larger and is not known yet.

Code: `motion.plan_move`.

## 7. Tipping: does the box stay down?

For every edge of the footprint, $d_k$ is the distance of mass $k$ from the edge, positive on the inside:

$$SF_{tip} = \frac{\sum_{d_k > 0} m_k\,g\,d_k}{\sum_{d_k < 0} m_k\,g\,|d_k|}$$

Below 1 the box tips. Lowest value over all free poses with 500 g: **2.74**, and **1.91** with an extra
5 N push down at the grip point. The worst poses are the level arm with the wrist tilted 45 deg down, because the offset
wrist then reaches furthest. This assumes a hard, flat floor. A sudden stop: `docs/simulation-report.md`.

Code: `loads.tipping_at`, `loads.tipping_factor`.
