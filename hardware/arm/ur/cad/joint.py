# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""What all six joints have in common: the output end (bearing pair, stop, encoder, cable chamber, column), the cap, and the planetary cartridge of J3 to J6.

Angles in degrees in the joint frame. E encoder, DIR way of the ribbon from its fixed end, A0 fixed end, MID ribbon end on the column in mid range,
QZ output angle in mid range (the zero pose is not the middle of J2 and J4), DU where the wires leave the chamber.
"""

ANG = {
    1: dict(E=90, DIR=-1, A0=190, MID=35, QZ=0, DU=215),
    2: dict(E=270, DIR=1, A0=14, MID=85, QZ=-76, DU=0),
    3: dict(E=270, DIR=-1, A0=162, MID=100, QZ=0, DU=180),
    4: dict(E=270, DIR=-1, A0=164, MID=111, QZ=-37, DU=180),
    5: dict(E=180, DIR=-1, A0=96, MID=28, QZ=0, DU=130),
    6: dict(E=180, DIR=1, A0=304, MID=332, QZ=0, DU=293),
}
W12 = lambda j: max(
    12.3, 0.35 * (v_(f"n_{j}p") + 2) + 0.3
)  # mm, half width of the encoder window: board, or the pinion that goes in with it
CAPZ = {1: 10, 2: 10, 3: 10, 4: 10, 5: 10, 6: 8}  # mm, end of the cap
FNU = lambda j, n: jd(j) + f"\\U{j}_{n}.ipt"
qs = lambda j: VP[f"q_{j}s"]
v_ = lambda n: VP[n]
beta = lambda j: (
    ANG[j]["MID"] - ANG[j]["QZ"]
)  # wire slot in the next link, in the frame of the hub


def seat_end(d, j):
    """cuts of the output end in the can: lip, bearing seats, chamber, encoder window, stop screws, tie notches"""
    a = ANG[j]
    p = f"z{j}_"
    ZC(d, f"D{j}_b / 2 ul - {3 if j < 3 else 1.5} mm", f"{p}h - 0.2 mm", f"{p}a")
    ZC(d, f"D{j}_b / 2 ul + c_brg", f"{p}a", f"{p}ch")
    ZC(d, f"r{j}_ch", f"{p}ch", f"L{j}")
    # window for the encoder, open to the front where the chamber is short; the tongue lies in a flat step behind it
    end = f"{p}ch + 11.4 mm" if j < 4 else f"L{j} + 1 mm"
    rwin(
        d,
        a["E"],
        -W12(j) - 0.1,
        W12(j) + 0.1,
        f"{p}g - 0.4 mm",
        end,
        f"r{j}_col",
        f"r{j}_o + 12 mm",
    )
    w = math.degrees(math.asin((W12(j) + 0.1) / v_(f"r{j}_o")))
    if tong(j) < v_(f"r{j}_o"):
        sec(
            d,
            tong(j),
            v_(f"r{j}_o") + 6,
            a["E"] - w,
            a["E"] + w,
            f"{p}p - 11.1 mm",
            f"{p}g",
            CUT,
        )
    for s in (-1, 1):
        rad(
            d,
            a["E"],
            f"{p}p - 6 mm",
            "1.25 mm",
            f"D{j}_b / 2 ul - 0.5 mm",
            f"r{j}_o",
            CUT,
            s * 7.0,
        )
        rcsk(
            d,
            stopc(j) + s * stopa(j),
            f"{p}p + 2.9 mm",
            f"r{j}_o",
            f"D{j}_b / 2 ul - 2 mm",
        )
    # fixed end of the ribbon: one 2.5 mm tie through two notches
    t = a["A0"] - a["DIR"] * 3
    w = LAY[j][1]
    for z0 in (f"{p}rib - 1.7 mm", f"{p}rib + {w} mm"):
        rwin(d, t, -1.7, 1.7, z0, f"{z0} + 1.6 mm", f"r{j}_ch - 1 mm", f"r{j}_o + 1 mm")
    rwin(
        d,
        t,
        -1.7,
        1.7,
        f"{p}rib",
        f"{p}rib + {w} mm",
        f"r{j}_o - 0.9 mm",
        f"r{j}_o + 1 mm",
    )


def tong(j):
    """inside radius of the encoder tongue: sunk into the can where the wall allows it"""
    return v_(f"r{j}_o") + (0.4 if j == 4 else -2.4)


def stopc(j):
    """direction of the stop lug in mid range: opposite the encoder; at J1 the blocks would meet the big pinion, there the lug passes under it"""
    return ANG[j]["E"] + {1: 0, 5: 164}.get(
        j, 180
    )  # J5: 16 deg aside, else a block screw goes through the wire duct


def lugw(j):
    return 9 if j > 2 else 7


def stopa(j):
    """middle of a stop block from the middle of the range"""
    return qs(j) + lugw(j) + 8


def u_block(j, s=1):
    def f(d):
        c = s * stopa(j) + stopc(j)
        r0, r1 = v_(f"d{j}_b") / 2 + hp(j) + 0.4, v_(f"D{j}_b") / 2 - 0.1
        sec(d, r0, r1, c - 8, c + 8, f"z{j}_p + 0.1 mm", f"z{j}_p + 5.7 mm")
        rad(d, c, f"z{j}_p + 2.9 mm", "1.25 mm", f"{r0 - 1} mm", f"{r1 + 1} mm")

    return f


def hp(j):
    """how far the output plate covers the inner ring"""
    return 2.5 if j < 3 else 1.8


def u_spacer(j):
    def f(d):
        Z(d, f"D{j}_b / 2 ul - c_slide", f"z{j}_a + B{j}_b", f"z{j}_b")
        ZC(d, f"D{j}_b / 2 ul - 1.8 mm", f"z{j}_a + B{j}_b", f"z{j}_b")

    return f


# output connection: screws and dowels of the column, (radius, screws, first angle, dowel radius position, dowel diameter)
COLP = {
    1: (13.0, 6, 30, 5),
    2: (13.5, 6, 0, 5),
    3: (10.5, 3, 60, 5),
    4: (6.0, 3, 60, 4),
    6: (5.4, 3, 60, 3),
}
CSK = {
    1: (22.5, 3, 30),
    2: (23.5, 6, 0),
    3: (19.5, 3, 60),
    4: (17.0, 3, 60),
}  # plate to hub


def dow(j):
    """dowel angles: between the screws"""
    r, n, a, dd = COLP[j]
    return [a + 180 / n + 120 * i for i in range(3)]


def u_out(j):
    """plate, encoder gear, stop lug and column in one"""

    def f(d):
        p = f"z{j}_"
        z = f"{p}g + b_eg"
        ng = v_(f"n_{j}g")
        root = 0.7 * (ng / 2 - 1.25)
        Z(d, f"d{j}_b / 2 ul + {hp(j)} mm", f"{p}p", f"{p}p + 2.3 mm")
        Z(d, f"{root:.3f} mm", f"{p}p", f"{p}g")
        ext(d, int(ng), 0.7, f"{p}g", z)
        rc = v_(f"r{j}_col")
        if rc > root:  # 45 deg under the column, so that it prints without support
            cone(
                d,
                "0 mm",
                "0 mm",
                f"r{j}_col",
                f"{z} + {rc - root + 0.3:.2f} mm",
                f"{z}",
                JOIN,
            )
            Z(d, f"r{j}_col", f"{z} + {rc - root + 0.3:.2f} mm", f"{p}x")
        else:
            Z(d, f"r{j}_col", z, f"{p}x")
        c = stopc(j) - ANG[j]["QZ"]
        sec(
            d,
            v_(f"d{j}_b") / 2 + 1,
            v_(f"D{j}_b") / 2 - 0.7,
            c - lugw(j),
            c + lugw(j),
            f"{p}p + 0.5 mm",
            f"{p}p + {2.3 if j == 1 else 5} mm",
        )
        if j == 5:
            ZC(d, "2.2 mm", f"{p}p", f"{p}x")
            P(d, "9.5 mm", "60 deg", "2.02 mm", f"{p}p", f"{p}p + 2.4 mm", 3)
            for s in (1, -1):
                box(
                    d,
                    3,
                    f"{min(s * 3.8, s * 6.1)} mm",
                    f"{max(s * 3.8, s * 6.1)} mm",
                    "-2.4 mm",
                    "2.4 mm",
                    f"{p}x",
                    f"{p}x + 2.5 mm",
                )
            return tiegroove(d, j)
        r, n, a, dd = COLP[j]
        P(d, f"{r} mm", f"{a} deg", "1.7 mm", f"{p}p", f"{p}x", n)
        P(
            d,
            f"{r} mm",
            f"{dow(j)[0]} deg",
            f"{dd / 2 + 0.02} mm",
            f"{p}p",
            f"{p}p + 8.5 mm",
            3,
        )
        P(
            d,
            f"{r} mm",
            f"{dow(j)[0]} deg",
            f"{dd / 2} mm - c_press / 2 ul",
            f"{p}x - 6.2 mm",
            f"{p}x",
            3,
        )
        for i in range(CSK[j][1] if j in CSK else 0):
            x, y = at(f"{CSK[j][0]} mm", f"{CSK[j][2] + 360 / CSK[j][1] * i} deg")
            ZC(d, "1.7 mm", f"{p}p", f"{p}p + 2.3 mm", x, y)
            cone(d, x, y, "3.2 mm", f"{p}p + 2.3 mm", f"{p}p + 0.6 mm")
        if j < 3:
            ZC(d, "9 mm", f"{p}p", f"{p}x")
        elif j == 3:
            ZC(d, "5.5 mm", f"{p}p", f"{p}x")
        tiegroove(d, j)

    return f


def tiegroove(d, j):
    """groove round the column for the tie that holds the turning end of the ribbon"""
    z = f"z{j}_rib + {LAY[j][1] / 2 - 1.5:.2f} mm"
    d1 = 0.9
    r0 = v_(f"r{j}_col")
    n = 60
    A = [2 * math.pi * i / n for i in range(n)]
    w, s, sk, o = _sk(d, 3, z)
    pv = val(d, z)
    q = sk.ModelToSketchSpace(tg.CreatePoint(0, 0, pv))
    c = tg.CreatePoint2d(q.X, q.Y)
    sk.SketchCircles.AddByCenterRadius(c, (r0 - d1) / 10)
    sk.SketchCircles.AddByCenterRadius(c, (r0 + 0.5) / 10)
    pr = sk.Profiles.AddForSolid()
    df = d.ComponentDefinition.Features.ExtrudeFeatures.CreateExtrudeDefinition(pr, CUT)
    df.SetDistanceExtent("3 mm", 20993 if s > 0 else 20994)
    d.ComponentDefinition.Features.ExtrudeFeatures.Add(df)
    sk.Visible = False


def hub_front(d, j):
    """seats in the front face of the hub"""
    p = f"z{j}_"
    if j == 5:
        ZC(d, "2.2 mm", f"{p}h", f"{p}p")
        hexcut(d, 7.2, f"{p}h", f"{p}h + 3.4 mm", CUT)
        P(
            d,
            "9.5 mm",
            "60 deg",
            "2 mm - c_press / 2 ul",
            f"{p}p - c_pre - 6 mm",
            f"{p}p",
            3,
        )
        return
    r, n, a, dd = COLP[j]
    P(d, f"{r} mm", f"{a} deg", "2 mm", f"{p}p - c_pre - 6 mm", f"{p}p", n)
    if j != 6:
        P(d, f"{r} mm", f"{a} deg", "1.7 mm", f"{p}p - 12 mm", f"{p}p", n)
    P(
        d,
        f"{r} mm",
        f"{dow(j)[0]} deg",
        f"{dd / 2} mm - c_press / 2 ul",
        f"{p}p - c_pre - {dd + 3} mm",
        f"{p}p",
        3,
    )
    if j in CSK:
        P(
            d,
            f"{CSK[j][0]} mm",
            f"{CSK[j][2]} deg",
            "1.25 mm",
            f"{p}p - c_pre - 7.6 mm",
            f"{p}p",
            CSK[j][1],
        )


def u_dowels(j):
    def f(d):
        p = f"z{j}_"
        if j == 5:
            return P(
                d, "9.5 mm", "60 deg", "2 mm", f"{p}p - 6 mm", f"{p}p + 2.2 mm", 3, JOIN
            )
        r, n, a, dd = COLP[j]
        k = dd + 3
        P(
            d,
            f"{r} mm",
            f"{dow(j)[0]} deg",
            f"{dd / 2} mm",
            f"{p}p - {k} mm",
            f"{p}p + {min(k, 8)} mm",
            3,
            JOIN,
        )
        P(
            d,
            f"{r} mm",
            f"{dow(j)[0]} deg",
            f"{dd / 2} mm",
            f"{p}x - {5.5 if j == 4 else 6} mm",
            f"{p}x + {2.5 if j == 4 else 4} mm",
            3,
            JOIN,
        )

    return f


# ---- encoder: pinion on its own axis, the mount in the joint frame with the encoder on angle 0
def u_epin(j):
    def f(d):
        c = f"z{j}_g + b_eg"
        ch = f"z{j}_ch"
        ext(d, int(v_(f"n_{j}p")), 0.7, f"z{j}_g + 0.1 mm", f"{c} - 0.1 mm")
        Z(d, "6.5 mm", f"{c} - 0.1 mm", f"{ch} + 0.4 mm")
        Z(d, "d_b0 / 2 ul", f"{ch} + 0.4 mm", f"{ch} + 5.6 mm")
        ZC(d, "2.05 mm", f"{ch} + 3.9 mm", f"{ch} + 5.6 mm")

    return f


def u_emount(j):
    """slides in through the window from outside; a tongue on the can holds it with two screws, a shim under the tongue sets the mesh"""

    def f(d):
        a = f"a{j}_e"
        ch = f"z{j}_ch"
        t = f"{ch} + 10.7 mm"
        b = f"{ch} + 0.3 mm"
        g = f"z{j}_g - 0.2 mm"
        w = f"{W12(j)} mm"
        mw = f"-{W12(j)} mm"
        out = f"{a} + 13.6 mm"
        tr = tong(j) + 0.4  # on the shim
        box(d, 3, f"{a} - 11.9 mm", out, mw, w, b, t)
        rin = v_(f"D{j}_b") / 2 + 0.4
        lo = max(
            rin, v_(f"a{j}_e")
        )  # the part under the bearing plate stays outside the lug and the gear
        box(d, 3, f"{lo} mm", out, mw, w, g, b)
        q = math.degrees(math.asin(W12(j) / (tr + 2.4)))
        sec(d, tr, tr + 2.4, -q, q, f"z{j}_p - 11 mm", f"z{j}_g + 1 mm")
        x = a
        ZC(d, f"0.35 mm * ( n_{j}p + 2 ul ) + 0.6 mm", f"z{j}_g - 0.3 mm", b, x)
        if 0.35 * (v_(f"n_{j}g") + 2) + 0.8 > lo:
            ZC(d, f"0.35 mm * ( n_{j}g + 2 ul ) + 0.8 mm", f"z{j}_g - 0.3 mm", b)
        ZC(d, "D_b0 / 2 ul + c_brg", b, f"{ch} + 5.4 mm", x)
        ZC(d, "8 mm", f"{ch} + 5 mm", f"{ch} + 6.5 mm", x)
        box(
            d,
            3,
            f"{a} - 12 mm",
            f"{a} + 11.8 mm",
            "-11.8 mm",
            "11.8 mm",
            f"{ch} + 6.4 mm",
            t,
            CUT,
        )
        for u in (8, -8):
            for y in (8, -8):
                Z(
                    d,
                    "2.7 mm",
                    f"{ch} + 6.2 mm",
                    f"{ch} + 8.1 mm",
                    x=f"{a} + {u} mm",
                    y=f"{y} mm",
                )
                ZC(
                    d,
                    "0.8 mm",
                    f"{ch} + 4.5 mm",
                    f"{ch} + 8.1 mm",
                    f"{a} + {u} mm",
                    f"{y} mm",
                )
        # wires of the board leave sideways towards the fixed end of the ribbon
        s = 1 if ANG[j]["DIR"] > 0 else -1
        box(
            d,
            3,
            f"{a} + 1 mm",
            f"{a} + 9 mm",
            f"{min(s * 11, s * 13)} mm",
            f"{max(s * 11, s * 13)} mm",
            f"{ch} + 7 mm",
            t,
            CUT,
        )
        for s in (-7.0, 7.0):
            rad(
                d, 0, f"z{j}_p - 6 mm", "1.7 mm", f"{tr - 2} mm", f"{tr + 3} mm", CUT, s
            )
            rad(
                d,
                0,
                f"z{j}_p - 6 mm",
                "3.2 mm",
                f"{tr + 2.4} mm",
                f"{tr + 0.7} mm",
                CUT,
                s,
                True,
            )

    return f


def u_eshim(j):
    def f(d):
        tr = tong(j)
        q = math.degrees(math.asin(W12(j) / (tr + 2.8))) - 0.3
        sec(d, tr + 0.02, tr + 0.38, -q, q, f"z{j}_p - 10.8 mm", f"z{j}_g - 0.6 mm")
        for s in (-7.0, 7.0):
            rad(
                d, 0, f"z{j}_p - 6 mm", "1.8 mm", f"{tr - 2} mm", f"{tr + 3} mm", CUT, s
            )

    return f


def u_board(j):
    """measured board, on the encoder axis"""

    def f(d):
        ch = f"z{j}_ch"
        box(
            d,
            3,
            "-11.65 mm",
            "11.65 mm",
            "-11.15 mm",
            "11.15 mm",
            f"{ch} + 8.1 mm",
            f"{ch} + 9.5 mm",
        )
        for u in (8, -8):
            for y in (8, -8):
                ZC(
                    d,
                    "1.6 mm",
                    f"{ch} + 8.1 mm",
                    f"{ch} + 9.5 mm",
                    f"{u} mm",
                    f"{y} mm",
                )
        box(
            d,
            3,
            "-2.5 mm",
            "2.5 mm",
            "-2 mm",
            "2 mm",
            f"{ch} + 6.6 mm",
            f"{ch} + 8.1 mm",
        )

    return f


def u_encscr(j):
    """four M2x4 pan heads on the encoder board; an M3 head would be 2.4 high and meet the ring"""

    def f(d):
        for u in (8, -8):
            for y in (8, -8):
                b = f"z{j}_ch + 9.5 mm"
                Z(d, "2 mm", b, f"{b} + 1.6 mm", x=f"{u} mm", y=f"{y} mm")
                Z(d, "0.95 mm", f"{b} - 4 mm", b, x=f"{u} mm", y=f"{y} mm")

    return f


def u_ring(j):
    """black ring in the joint gap, lid of the cable chamber; pressed into the can with a 1 mm rim"""

    def f(d):
        n, w = LAY[j]
        ri = v_(f"r{j}_col") + n * 1.3 + 2.4
        rc = v_(f"r{j}_ch")
        Z(d, f"r{j}_o + 0.6 mm", f"L{j}", f"L{j} + t_ring")
        rim = 0.45
        Z(d, f"r{j}_ch - 0.05 mm", f"L{j} - {rim} mm", f"L{j}")
        ZC(d, f"r{j}_ch - 1.2 mm", f"L{j} - {rim} mm", f"L{j}")
        ZC(d, f"{ri:.2f} mm", f"L{j}", f"L{j} + t_ring")
        if j > 2:  # tab that closes the encoder pocket
            rwin(
                d,
                ANG[j]["E"],
                -W12(j),
                W12(j),
                f"L{j}",
                f"L{j} + t_ring",
                f"r{j}_ch - 2 mm",
                f"a{j}_e + 13.8 mm",
                JOIN,
            )
        if j > 3:
            w_ = W12(j) + 0.3
            rwin(
                d,
                ANG[j]["E"],
                -w_,
                w_,
                f"L{j} - 1 mm",
                f"L{j}",
                "0 mm",
                f"r{j}_o + 2 mm",
            )

    return f


# ---- ribbon
def loop(j, q):
    """outline of the ribbon and its length; q = output angle from the middle of the range"""
    a = ANG[j]
    n, w = LAY[j]
    th = n * 1.3
    ri, ro = v_(f"r{j}_col") + 0.3, v_(f"r{j}_ch") - 0.3
    r1, r0 = ri + th / 2, ro - th / 2
    s = -a["DIR"]  # uloop runs downwards, the other way is its mirror image
    A0, MID = s * a["A0"], s * a["MID"]
    A0 = MID + (A0 - MID) % 360
    span, spare = qs(j), SPARE.get(j, 8)
    L = (
        r0 * math.radians(A0 - (MID - span - spare))
        + math.pi * (r0 - r1) / 2
        + r1 * math.radians(spare)
    )
    out, aL = uloop(ri, ro, th, A0, L, MID + s * q)
    return [(x, s * y) for x, y in out], L, s * aL


SPARE = {1: 2, 4: 4, 5: 2, 6: 4}


def uloop(ri, ro, th, a0, L, a1):
    """flat ribbon: outer strand from a0 down to aL, U-turn, inner strand back up to a1; length L on the middle line (geometry only)"""
    r1, r0 = ri + th / 2, ro - th / 2
    Rm = (r0 - r1) / 2
    aL = math.degrees(
        (r0 * math.radians(a0) + r1 * math.radians(a1) + math.pi * Rm - L) / (r0 + r1)
    )
    rm = (ri + ro) / 2
    a = math.radians(aL)
    c = (rm * math.cos(a), rm * math.sin(a))
    arc = lambda r, p, q: [
        (r * math.cos(math.radians(x)), r * math.sin(math.radians(x)))
        for x in lins(p, q, max(4, int(abs(q - p) / 4)))
    ]
    T = [math.pi * i / 18 for i in range(1, 18)]
    U = lambda q, ts: [
        (
            c[0] + q * math.cos(t - 0) * math.cos(a) + q * math.sin(t) * math.sin(a),
            c[1] + q * math.cos(t) * math.sin(a) - q * math.sin(t) * math.cos(a),
        )
        for t in ts
    ]
    R_ = (ro - ri) / 2
    return arc(ro, a0, aL) + U(R_, T) + arc(ri, aL, a1) + arc(ri + th, a1, aL) + U(
        R_ - th, T[::-1]
    ) + arc(ro - th, aL, a0), aL


def u_ribbon(j, q):
    return lambda d: poly(
        d, 3, loop(j, q)[0], f"z{j}_rib", f"z{j}_rib + {LAY[j][1]} mm"
    )


# ---- small bought parts, in place
def u_brg(j):
    return brg(f"d{j}_b", f"D{j}_b", f"B{j}_b")


def brg(b, D, B):
    return lambda d: (Z(d, f"{D} / 2 ul", "0 mm", B), ZC(d, f"{b} / 2 ul", "0 mm", B))


def u_magnet(j):
    return lambda d: Z(d, "2 mm", f"z{j}_ch + 3.9 mm", f"z{j}_ch + 5.6 mm")


def hexcut(d, af, s0, s1, op, x="0 mm", y="0 mm"):
    r = af / math.sqrt(3)
    u, v = val(d, x) * 10, val(d, y) * 10
    poly(
        d,
        3,
        [
            (
                u + r * math.cos(math.radians(30 + 60 * i)),
                v + r * math.sin(math.radians(30 + 60 * i)),
            )
            for i in range(6)
        ],
        s0,
        s1,
        op,
    )


# ---- cap and motor side
CAPS = {
    1: [30, 90, 150],
    2: [90, 210, 330],
    3: [90, 210, 330],
    4: [0, 90, 270],
    5: [0, 180],
    6: [0, 90, 180],
}
MPL = {
    1: [75, 135, 195],
    2: [],
    3: [30, 120, 240, 330],
    4: [0, 90, 270],
    5: [30, 157, 210, 330],
    6: [30, 150, 210, 330],
}
BORE = {
    1: 44.1,
    2: 36.5,
    3: 33.8,
    4: 27.5,
    5: 23.5,
    6: 23.5,
}  # mm, radius of the can round the motor
SHAFT = {1: "sh_c3", 2: "sh_c3", 3: "sh_c4", 4: "sh_4", 5: "sh_5", 6: "sh_n14"}
MOT = {1: "c3", 2: "c3", 3: "c4", 4: "c5", 5: "n14", 6: "n14"}


def fillet_end(d, z, r, mm):
    """round the outer edge of radius r at height z"""
    b = d.ComponentDefinition.SurfaceBodies.Item(1)
    ec = app.TransientObjects.CreateEdgeCollection()
    for e in b.Edges:
        g = e.Geometry
        try:
            if abs(g.Radius - r / 10) < 1e-4 and abs(g.Center.Z - z / 10) < 1e-4:
                ec.Add(e)
        except Exception:
            pass
    d.ComponentDefinition.Features.FilletFeatures.AddSimple(ec, mm / 10)


def u_cap(j, extra=None):
    """purple cap, three tabs with radial screws; the wall over the motor stays 0.7 mm or more from it"""

    def f(d):
        z1 = f"{CAPZ[j]} mm"
        ro = f"r{j}_o + 0.6 mm"
        Z(d, ro, "0 mm", z1)
        fillet_end(d, 0, v_(f"r{j}_o") + 0.6, 8 if j < 4 else 6)
        ZC(d, f"{BORE[j]} mm", "w_cap + 1 mm" if j < 4 else f"z{j}_m - 0.7 mm", z1)
        ZC(d, f"{BORE[j] - 4} mm", "w_cap", z1)
        for a in CAPS[j]:
            q = math.degrees(6 / BORE[j])
            sec(
                d,
                BORE[j] - 3.4,
                BORE[j] - 0.1,
                a - q,
                a + q,
                "w_cap",
                f"{CAPZ[j] + 8} mm",
            )
            sec(d, BORE[j] - 0.2, BORE[j] + 1, a - q, a + q, "w_cap + 1.5 mm", z1)
            rad(
                d,
                a,
                f"{CAPZ[j] + 4} mm",
                "1.25 mm",
                f"{BORE[j] - 5} mm",
                f"{BORE[j] + 1} mm",
            )
        # air
        for x in (-12, -6, 0, 6, 12):
            box(
                d,
                3,
                f"{x - 1} mm",
                f"{x + 1} mm",
                "-12 mm",
                "12 mm",
                "-1 mm",
                "w_cap + 0.2 mm",
                CUT,
            )
        if extra:
            extra(d)

    return f


def rear_cuts(d, j):
    """can round the motor and the cartridge, with the screws of cap and motor plate"""
    p = f"z{j}_"
    ZC(d, f"{BORE[j]} mm", "-1 mm", f"{p}f")
    ZC(d, f"r{j}_c + c_slide", f"{p}f - 0.1 mm", f"{p}h")
    for a in CAPS[j]:
        rcsk(d, a, f"{CAPZ[j] + 4} mm", f"r{j}_o", f"{BORE[j] - 2} mm")
    for a in MPL[j]:
        rcsk(d, a, f"{p}f + t{j}_mp / 2 ul", f"r{j}_o", f"r{j}_c - 2 mm")


def u_motor(j):
    L, sh = f"L_{MOT[j]}", SHAFT[j]
    if MOT[j] == "n14":
        return lambda d: motor_(d, f"z{j}_f", L, sh, "2 mm", "35 mm", "6 mm")
    return lambda d: motor_(d, f"z{j}_f", L, sh, "2 mm")


def u_mplate(j):
    """motor plate: the motor is screwed on from the gear side, so it is a part of its own"""

    def f(d):
        z0, z1 = f"z{j}_f", f"z{j}_f + t{j}_mp"
        Z(d, f"r{j}_c", z0, z1)
        ZC(d, "11.2 mm", z0, z1)
        for i in range(4):
            x, y = at(
                "18.385 mm" if MOT[j] == "n14" else "21.92 mm", f"{45 + 90 * i} deg"
            )
            ZC(d, "1.7 mm", z0, z1, x, y)
            cone(d, x, y, "3.2 mm", z1, f"{z1} - 1.7 mm")
        for a in MPL[j]:
            rad(
                d,
                a,
                f"{z0} + t{j}_mp / 2 ul",
                "1.25 mm",
                f"r{j}_c - 8 mm" if MOT[j] != "n14" else "r%d_c - 5 mm" % j,
                f"r{j}_c + 1 mm",
            )

    return f


def scr_common(d, j):
    """screws of the can: cap, motor plate, motor, stop blocks, encoder tongue"""
    p = f"z{j}_"
    for a in CAPS[j]:
        cskr(d, a, f"{CAPZ[j] + 4} mm", f"r{j}_o", 6)
    for a in MPL[j]:
        cskr(d, a, f"{p}f + t{j}_mp / 2 ul", f"r{j}_o", 8 if j != 1 else 10)
    for i in range(4):
        x, y = at("18.385 mm" if MOT[j] == "n14" else "21.92 mm", f"{45 + 90 * i} deg")
        cskz(d, x, y, f"{p}f + t{j}_mp", 8, 1)
    a = ANG[j]
    for s in (-1, 1):
        cskr(
            d,
            stopc(j) + s * stopa(j),
            f"{p}p + 2.9 mm",
            f"r{j}_o",
            20 if j == 1 else 10 if j < 4 else 8,
        )
        cskr(d, a["E"], f"{p}p - 6 mm", f"{tong(j) + 2.8} mm", 6, s * 7.0)


def scr_out(d, j, L, head):
    """screws that turn with the output: column to the next link (head seat at z_x + head), plate to the hub"""
    p = f"z{j}_"
    if j == 5:  # one M4 through the column, nut in the back of the hub
        cone(
            d,
            "0 mm",
            "0 mm",
            "3.9 mm",
            f"{p}x + {head} mm",
            f"{p}x + {head} mm - 2 mm",
            JOIN,
        )
        Z(d, "1.95 mm", f"{p}x + {head} mm - {L} mm", f"{p}x + {head} mm - 0.5 mm")
        hexcut(d, 7.0, f"{p}h", f"{p}h + 3.2 mm", JOIN)
        return
    r, n, a, dd = COLP[j]
    for i in range(n):
        x, y = at(f"{r} mm", f"{a + 360 / n * i} deg")
        (cskz if j == 4 else sock)(d, x, y, f"{p}x + {head} mm", L, 1)
    if j in CSK:
        for i in range(CSK[j][1]):
            x, y = at(f"{CSK[j][0]} mm", f"{CSK[j][2] + 360 / CSK[j][1] * i} deg")
            cskz(d, x, y, f"{p}p + 2.3 mm", 8, 1)


def tube_screws(d, x, z, r, kind):
    """four M3 across the wall of a tube along x at height z, under the black band: "hole" csk clearance, "thread" in the spigot, "screw" M3x6"""
    for ax, u, v, c in ((3, x, "0 mm", z), (2, x, z, "0 mm")):
        for s in (1, -1):
            q = lambda e: f"{c} + {s} ul * ( {r} - {e} mm )"
            lo = lambda a, b: (q(a), q(b)) if s > 0 else (q(b), q(a))
            if kind == "thread":
                cyl(d, ax, u, v, "1.25 mm", *lo(10, 0), CUT)
                continue
            op = CUT if kind == "hole" else JOIN
            if (
                kind == "screw"
            ):  # the head sinks 0.3 into the wider countersink, else its edge stands out of the round tube
                q = lambda e: f"{c} + {s} ul * ( {r} - {e} mm - 0.3 mm )"
            cyl(
                d,
                ax,
                u,
                v,
                "1.7 mm" if op == CUT else "1.45 mm",
                *lo(4.5 if op == CUT else 6, -1 if op == CUT else 0.5),
                op,
            )
            w, sg, sk, o = _sk(d, ax, q(0))
            p = sk.ModelToSketchSpace(
                tg.CreatePoint(*coords(ax, val(d, q(0)), val(d, u), val(d, v)))
            )
            sk.SketchCircles.AddByCenterRadius(
                tg.CreatePoint2d(p.X, p.Y), 0.32 if op == CUT else 0.29
            )
            _tap(d, sk, sg, q(0), q(1.7 if op == CUT else 1.6), op)


# ---- planetary cartridge of J3 to J6: (sun, planet, ring, module, pin diameter) per stage
ST = {
    3: [(12, 30, 72, 0.85, 4), (12, 24, 60, 1.0, 5)],
    4: [(12, 24, 60, 0.75, 4), (12, 24, 60, 0.75, 5)],
    5: [(12, 18, 48, 0.75, 4), (12, 18, 48, 0.75, 4)],
    6: [(12, 18, 48, 0.75, 4)],
}
CAR = {3: 22.0, 4: 17.5, 5: 15.0}  # mm, carrier radius
RNG = {3: [72, 144, 216, 288, 0], 4: [20, 100, 260, 340], 5: [30, 210, 300], 6: []}


def u_sun(j):
    def f(d):
        zs, zp, zr, m, _ = ST[j][0]
        p = f"z{j}_"
        e = f"{p}1 + b{j}_1"
        rr = m * (zs / 2 - 1.1)
        Z(d, f"{max(rr, 3.45):.3f} mm", f"{p}f + 2.4 mm", f"{p}1")
        ext(d, zs, m, f"{p}1", e, 0.15)
        if MOT[j] == "n14":  # round shaft behind the flat
            ZC(d, "2.55 mm", f"{p}f + 2.4 mm", f"{p}f + 7 mm")
            dbore(d, f"{p}f + 7 mm", e)
        else:
            dbore(d, f"{p}f + 2.4 mm", e)

    return f


def u_planet(j, s):
    def f(d):
        zs, zp, zr, m, pd = ST[j][s - 1]
        ext(d, zp, m, f"z{j}_{s}", f"z{j}_{s} + b{j}_{s}", -0.15)
        ZC(d, f"{pd / 2} mm + c_pin", f"z{j}_{s}", f"z{j}_{s} + b{j}_{s}")

    return f


def u_c1(j):
    """carrier of stage 1 with the sun of stage 2"""

    def f(d):
        p = f"z{j}_"
        m = ST[j][1][3]
        t = f"{p}c + t{j}_c"
        e = f"{p}2 + b{j}_2"
        Z(d, f"{CAR[j]} mm", f"{p}c", t)
        ext(d, 12, m, t, e, 0.15)
        ZC(
            d, "2.7 mm", f"{p}c", f"{p}f + {SHAFT[j]} + 0.8 mm"
        )  # blind: a through bore leaves too thin a rim under the teeth
        P(
            d,
            f"r{j}_1",
            "0 deg",
            f"{ST[j][0][4] / 2} mm - c_press / 2 ul",
            f"{p}c",
            t,
            3,
        )

    return f


def u_ringgear(j):
    """ring gear sleeve; the collar round the carrier takes the radial screws. J6 has no carrier: three keys instead"""

    def f(d):
        p = f"z{j}_"
        z0 = f"{p}f + t{j}_mp + 0.1 mm"
        z1 = f"{p}h - 0.1 mm"
        Z(d, f"r{j}_c", z0, z1)
        s = ST[j]
        if j == 6:
            int_(d, s[0][2], s[0][3], z0, z1, -0.15)
            q = math.degrees(3 / 21.6)
            f_ = sec(d, 20.5, 23.0, -q + 75, q + 75, z0, z1)
            patt(d, f_, 3)
            return
        int_(d, s[0][2], s[0][3], z0, f"{p}c - 0.3 mm", -0.15)
        ZC(d, f"{CAR[j] + 0.7} mm", f"{p}c - 0.4 mm", f"{p}2")
        int_(d, s[1][2], s[1][3], f"{p}2 - 0.4 mm", z1, -0.15)
        for a in RNG[j]:
            rad(
                d,
                a,
                f"{p}c + t{j}_c / 2 ul",
                "1.25 mm",
                f"{CAR[j]} mm",
                f"r{j}_c + 1 mm",
            )

    return f


def u_hub(j):
    """hub = carrier of the last stage, on both bearings"""

    def f(d):
        p = f"z{j}_"
        pd = ST[j][-1][4]
        Z(
            d,
            f"D{j}_b / 2 ul - 2 mm" if j != 5 else "16.5 mm",
            f"{p}h",
            f"{p}a - 0.3 mm",
        )
        Z(d, f"d{j}_b / 2 ul + 1.5 mm", f"{p}a - 0.3 mm", f"{p}a")
        Z(d, f"d{j}_b / 2 ul", f"{p}a", f"{p}p - c_pre")
        if j == 6:
            ZC(d, "3.2 mm", f"{p}h", f"{p}p")
            P(d, "r6_1", "0 deg", "2 mm - c_press / 2 ul", f"{p}h", f"{p}h + 3.6 mm", 3)
        else:
            if j != 5:
                ZC(d, "2.8 mm", f"{p}h", f"{p}p")
            P(
                d,
                f"r{j}_2",
                "0 deg",
                f"{pd / 2} mm - c_press / 2 ul",
                f"{p}h",
                f"{p}h + L{j}_pin - b{j}_2 - 0.4 mm",
                3,
            )
        hub_front(d, j)

    return f


def u_pin(j, s):
    def f(d):
        p = f"z{j}_"
        r = f"{ST[j][s - 1][4] / 2} mm"
        if j == 6:
            Z(d, r, f"{p}h + 3.5 mm - 10 mm", f"{p}h + 3.5 mm")
        elif s == 1:
            Z(d, r, f"{p}c + t{j}_c - 10 mm", f"{p}c + t{j}_c")
        else:
            Z(d, r, f"{p}h - b{j}_2 - 0.5 mm", f"{p}h - b{j}_2 - 0.5 mm + L{j}_pin")

    return f


def common_parts(j):
    """(name, function) of everything that all joints share"""
    s = qs(j)
    return [
        ("Spacer", u_spacer(j)),
        ("StopBlock", u_block(j)),
        *([("StopBlockB", u_block(j, -1))] if j == 5 else []),
        ("OutPlate", u_out(j)),
        ("EncPinion", u_epin(j)),
        ("EncMount", u_emount(j)),
        ("EncShim", u_eshim(j)),
        ("ScrewsEnc", u_encscr(j)),
        *([("GapRing", u_ring(j))] if j != 6 else []),
        ("MotorPlate", u_mplate(j)),
        ("Brg", u_brg(j)),
        ("Brg6800", brg("d_b0", "D_b0", "B_b0")),
        ("AS5600", u_board(j)),
        ("Magnet", u_magnet(j)),
        ("Motor", u_motor(j)),
        ("Dowels", u_dowels(j)),
        ("Ribbon_mid", u_ribbon(j, 0)),
        ("Ribbon_plus", u_ribbon(j, s)),
        ("Ribbon_minus", u_ribbon(j, -s)),
    ]


def planet_parts(j):
    r = [
        ("Sun", u_sun(j)),
        ("Planet1", u_planet(j, 1)),
        ("PlanetPin1", u_pin(j, 1)),
        ("RingGear", u_ringgear(j)),
        ("Hub", u_hub(j)),
    ]
    if j != 6:
        r += [
            ("Planet2", u_planet(j, 2)),
            ("PlanetPin2", u_pin(j, 2)),
            ("Carrier1", u_c1(j)),
        ]
    return r


# ---- assembly
def flipm(k, path, lead, E):
    """second stop block: the same part mirrored by half a turn about the radial line E"""
    c, s = math.cos(math.radians(2 * E)), math.sin(math.radians(2 * E))
    cols = ((c, s, 0), (s, -c, 0), (0, 0, -1))
    return cols


def enc_phase(j):
    """pinion angle for a clean mesh when the output stands at 0"""
    ng, np_ = v_(f"n_{j}g"), v_(f"n_{j}p")
    u = (ANG[j]["E"] * ng / 360) % 1
    return round((ANG[j]["E"] + 180 - (0.5 - u) * 360 / np_) % (360 / np_), 4)


def common_asm(j, qo):
    """fixed parts and output end; qo = expression of the output angle in the frame of the can"""
    H = "Housing"
    p = f"z{j}_"
    E = ANG[j]["E"]
    fixp(H, FNU(j, H))
    for n in (
        "Spacer",
        *(["GapRing"] if j != 6 else []),
        "MotorPlate",
        "Motor",
        "Cap",
        "ScrewsFixed",
        "StopBlock",
    ):
        fixp(n, FNU(j, n), H)
    if (
        j == 5
    ):  # same print, drawn in its second place, because it is not mirrored about an axis of the joint
        fixp("StopBlockB", FNU(j, "StopBlockB"), H)
    else:
        cols = flipm(None, None, None, E)
        z = f"2 ul * ( {p}p + 2.9 mm )"
        place("StopBlockB", FNU(j, "StopBlock"), cols, (0, 0, val(A, z) * 10))
        rigid("StopBlockB", H, cols, ("0 mm", "0 mm", z))
    for k, zz in (("BrgA", f"{p}a"), ("BrgB", f"{p}b")):
        place(k, FNU(j, "Brg"), IDENT, (0, 0, val(A, zz) * 10))
        rigid(k, H, IDENT, ("0 mm", "0 mm", zz))
    turnp("Hub", FNU(j, "Hub"), H, qo)
    for n in ("OutPlate", "Dowels", "ScrewsOut"):
        fixp(n, FNU(j, n), "Hub")
    turnp("EncMount", FNU(j, "EncMount"), H, f"{E} deg")
    fixp("EncShim", FNU(j, "EncShim"), "EncMount")
    ex, ey = f"a{j}_e * cos( {E} deg )", f"a{j}_e * sin( {E} deg )"
    turnp("AS5600", FNU(j, "AS5600"), H, f"{E} deg", ex, ey)
    turnp("ScrewsEnc", FNU(j, "ScrewsEnc"), H, f"{E} deg", ex, ey)
    turnp("BrgEnc", FNU(j, "Brg6800"), H, "0 deg", ex, ey, f"{p}ch + 0.4 mm")
    turnp(
        "EncPinion",
        FNU(j, "EncPinion"),
        H,
        f"{enc_phase(j)} deg - ( {qo} ) * n_{j}g / n_{j}p",
        ex,
        ey,
    )
    fixp("Magnet", FNU(j, "Magnet"), "EncPinion")
    fixp("Ribbon", FNU(j, "Ribbon_mid"), H)


def planet_asm(j):
    """whole assembly of J3 to J6. q_in = motor angle, 0 at the zero pose"""
    D = asm(j)
    U = AC.Parameters.UserParameters
    s = ST[j]
    i1 = 1 + s[0][2] / s[0][0]
    U.AddByExpression("q_in", "0 deg", "deg").Comment = "motor angle"
    if j == 6:
        U.AddByExpression(
            "q_o", f"q_in / {i1:g}", "deg"
        ).Comment = "output against the can"
    else:
        i2 = 1 + s[1][2] / s[1][0]
        U.AddByExpression("q_c", f"q_in / {i1:g}", "deg").Comment = "carrier 1"
        U.AddByExpression(
            "q_o", f"q_c / {i2:g}", "deg"
        ).Comment = "output against the can"
    common_asm(j, "q_o")
    fixp("RingGear", FNU(j, "RingGear"), "Housing")
    turnp("Sun", FNU(j, "Sun"), "Housing", "q_in")
    if j != 6:
        turnp("Carrier1", FNU(j, "Carrier1"), "Housing", "q_c")
    last = len(s)
    for st in range(1, last + 1):
        le, q = ("Hub", "q_o") if st == last else ("Carrier1", "q_c")
        zr, zp = s[st - 1][2], s[st - 1][1]
        for i in range(3):
            x, y = (
                f"r{j}_{st} * cos( {120 * i} deg )",
                f"r{j}_{st} * sin( {120 * i} deg )",
            )
            turnp(
                f"P{st}_{i}",
                FNU(j, f"Planet{st}"),
                le,
                f"{180 / zp} deg - {q} * {zr} / {zp}",
                x,
                y,
            )
            turnp(f"PlanetPin{st}_{i}", FNU(j, f"PlanetPin{st}"), le, "0 deg", x, y)
    finish(D)
    return D


IGC = [
    ("ScrewsFixed", k)
    for k in (
        "Housing",
        "MotorPlate",
        "Motor",
        "StopBlock",
        "Cap",
        "RingGear",
        "EncMount",
        "WebRing",
        "MuxTray",
    )
] + [
    ("Sun", "Motor"),
    ("Eccentric", "Motor"),
    ("PlanetPin", "Carrier"),
    ("PlanetPin", "Hub"),
    ("Dowels", "Hub"),
    ("Dowels", "OutPlate"),
    ("ScrewsOut", "Hub"),
    ("RingPins", "Housing"),
    ("OutPins", "Hub"),
    ("ScrewsEnc", "EncMount"),
    ("ScrewsElbow", "Elbow"),
    ("ScrewsFoot", "Foot"),
    ("ScrewsOut", "Foot"),
    ("Dowels", "Foot"),
    ("Dowels", "Elbow"),
]


def sweep(D, j, i, n=16, cyc=360):
    """clashes over n motor angles of one tooth-to-tooth cycle of the first carrier and at both stops; q_in in deg"""
    lo, hi = [(ANG[j]["QZ"] + s * (qs(j) - 0.5)) * i for s in (-1, 1)]
    a = [
        x
        for x in (cyc * k / n - cyc / 2 for k in range(n))
        if min(lo, hi) <= x <= max(lo, hi)
    ]
    out = run(D, "q_in", a, IGC)
    rib = {o.Name.split(":")[0]: o for o in D.ComponentDefinition.Occurrences}["Ribbon"]
    for q, nm in ((lo, "minus"), (hi, "plus")):
        rib.Replace(FNU(j, "Ribbon_" + nm), False)
        out += run(D, "q_in", [q], IGC)
    rib.Replace(FNU(j, "Ribbon_mid"), False)
    mid = ANG[j]["QZ"] * i
    out += run(D, "q_in", [mid], IGC)
    over = run(D, "q_in", [lo - 3.5 * i, hi + 3.5 * i], IGC)
    return out, "controls past the stops: " + str([(q, h[:2]) for q, h in over])


OR0 = [["Cap"], ["Motor", "Mux1", "MuxTray", "Mux2"], ["MotorPlate"]]
OR9 = [
    ["Hub", "OutPins", "BrgHub"] + [f"PlanetPin2_{i}" for i in range(3)],
    ["ScrewsFixed"],
    ["Housing", "EncShim"],
    ["BrgA"],
    ["Spacer"],
    ["BrgB"],
    ["StopBlock", "StopBlockB"],
    ["EncMount", "AS5600", "ScrewsEnc", "BrgEnc", "EncPinion", "Magnet"],
    ["Ribbon", "Wires", "WiresFoot", "WiresElbow", "WiresTool"],
    ["OutPlate", "Dowels"],
    ["GapRing"],
    ["BandUp"],
    ["Elbow", "Foot"],
    ["ScrewsOut"],
    ["ScrewsElbow", "BandFore", "ScrewsFoot"],
    ["ElbowCap"],
    ["Flange"],
    ["WireCover"],
    ["PodLid"],
]
TINT = {
    "Motor": "dark",
    "Housing": "a",
    "Cap": "p",
    "GapRing": "black",
    "EncMount": "d",
    "OutPlate": "b",
    "Hub": "c",
    "RingGear": "e",
    "WebRing": "e",
    "MotorPlate": "b",
    "Wires": "orange",
    "WiresFoot": "orange",
    "WiresElbow": "orange",
    "WiresTool": "orange",
    "BandUp": "black",
    "BandFore": "black",
    "Flange": "black",
    "ElbowCap": "p",
    "Elbow": "a",
    "Foot": "a",
    "PodLid": "black",
    "WireCover": "p",
}
RGB["p"] = (95, 45, 140)


def pics(D, j, mid, step=30, eye=(260, -200, 150)):
    """assembled, section, exploded and the open cable chamber"""
    D.ComponentDefinition.Parameters.UserParameters.Item(
        "q_in"
    ).Expression = f"{ANG[j]['QZ'] * mid} deg"
    D.Update()
    D.Save2(False)
    render(
        D,
        f"u{j}",
        j,
        step=step,
        order=OR0 + mid_order(j) + OR9,
        tint=TINT,
        eye=eye,
        up=(0, 0, 1),
    )
    D.Activate()
    oc = {o.Name.split(":")[0]: o for o in D.ComponentDefinition.Occurrences}
    hid = [
        oc[k]
        for k in (
            "GapRing",
            "ScrewsOut",
            "Foot",
            "ScrewsFoot",
            "Elbow",
            "ElbowCap",
            "ScrewsElbow",
            "BandFore",
            "Flange",
            "WireCover",
            "PodLid",
        )
        if k in oc
    ]
    for o in hid:
        o.Visible = False
    for k, o in oc.items():
        key = (
            next((c for t_, c in COLS if t_ in k), None)
            or TINT.get(k)
            or "abcde"[sum(map(ord, k.rstrip("0123456789"))) % 5]
        )
        _paint(D, o, key)
    app.ActiveView.DisplayMode = 8708
    r = v_(f"r{j}_o")
    snap(
        D,
        (60, -80, 600),
        (0, 0, v_(f"L{j}")),
        jd(j) + rf"\img\u{j}_cables.png",
        3.1 * r,
        up=(0, 1, 0),
        w=1200,
        h=900,
    )
    for o in hid:
        o.Visible = True
    D.ComponentDefinition.Parameters.UserParameters.Item("q_in").Expression = "0 deg"
    D.Update()
    D.Save2(False)


def mid_order(j):
    """the gears between motor plate and hub, from the rear"""
    if j == 1:
        return [
            ["BrgPlate"],
            ["RingPins"],
            ["Eccentric"],
            ["Disc1", "BrgDisc1"],
            ["Disc2", "BrgDisc2"],
        ]
    if j == 2:
        return [
            ["Sun"],
            [f"Planet{i}" for i in range(3)],
            ["Carrier"] + [f"PlanetPin{i}" for i in range(3)],
            ["WebRing", "BrgWeb"],
            ["Eccentric"],
            ["RingPins"],
            ["Disc1", "BrgDisc1"],
            ["Disc2", "BrgDisc2"],
        ]
    r = [["Sun"], [f"P1_{i}" for i in range(3)]]
    if j != 6:
        r += [
            ["Carrier1"] + [f"PlanetPin1_{i}" for i in range(3)],
            ["RingGear"],
            [f"P2_{i}" for i in range(3)],
        ]
    else:
        r += [["RingGear"] + [f"PlanetPin1_{i}" for i in range(3)]]
    return r
