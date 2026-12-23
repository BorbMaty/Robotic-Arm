# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Stand-ins for the bought parts, the box assembly and the check assembly with the slim arm. Run after parts.py."""


def d_unos(d):
    for y0 in ("uA_y0", "uB_y0"):
        B(
            d,
            "ub_x0",
            "ub_x0 + uno_l",
            y0,
            f"{y0} + uno_w",
            "z_dk + so_h",
            "z_dk + so_h + uno_stack",
        )
        B(
            d,
            "ub_x0 - 7 mm - 38 mm",
            "ub_x0",
            f"{y0} + 31 mm",
            f"{y0} + 44 mm",
            "z_dk + so_h + 2 mm",
            "z_dk + so_h + 13 mm",
        )


def d_pi(d):
    B(d, "pb_x0", "pb_x0 + pi_l", "pb_y0", "pb_y0 + pi_w", "z_pi", "z_pi + 1.5 mm")
    B(
        d,
        "pb_x0 + 5 mm",
        "pb_x0 + 60 mm",
        "pb_y0 + 8 mm",
        "pb_y0 + 48 mm",
        "z_pi + 1.5 mm",
        "z_pi + 8 mm",
    )
    B(
        d,
        "pb_x0 + pi_l - 18 mm",
        "pb_x0 + pi_l + 3 mm",
        "pb_y0 + 2 mm",
        "pb_y0 + 54 mm",
        "z_pi + 1.5 mm",
        "z_pi + 17.5 mm",
    )
    B(
        d,
        "pb_x0 + pi_l + 3 mm",
        "pb_x0 + pi_l + 38 mm",
        "pb_y0 + 20 mm",
        "pb_y0 + 54 mm",
        "z_pi + 2 mm",
        "z_pi + 17 mm",
    )  # USB-A plugs, assumed
    B(
        d,
        "pb_x0 - 2.5 mm",
        "pb_x0 + 13 mm",
        "pb_y0 + 22.5 mm",
        "pb_y0 + 33.5 mm",
        "z_pi - 1.4 mm",
        "z_pi",
    )  # SD card
    for x, w, h in (
        (UX, "usbc_w", "usbc_h"),
        (HX, "hdmi_w", "hdmi_h"),
    ):  # plugs, outside in
        B(
            d,
            f"{x} - {w} / 2 ul",
            f"{x} + {w} / 2 ul",
            "-1 ul * box_hw - 8 mm",
            "pb_y0 - 1.2 mm",
            f"z_plg - {h} / 2 ul",
            f"z_plg + {h} / 2 ul",
        )
        B(
            d,
            f"{x} - 4.5 mm",
            f"{x} + 4.5 mm",
            "pb_y0 - 1.2 mm",
            "pb_y0 + 6 mm",
            "z_pi + 1.5 mm",
            "z_pi + 4.7 mm",
        )


def d_psu(d):
    B(d, "psu_xb", "psu_xf", "psu_y0", "psu_y1", "psu_z0", "psu_z0 + psu_h")


def d_inlet(d):
    box(
        d,
        2,
        "inlet_x - 23.15 mm",
        "inlet_x + 23.15 mm",
        "inlet_z - 13.3 mm",
        "inlet_z + 13.3 mm",
        "box_hw - 50 mm",
        "box_hw",
    )
    box(
        d,
        2,
        "inlet_x - 34 mm",
        "inlet_x + 34 mm",
        "inlet_z - 15 mm",
        "inlet_z + 15 mm",
        "box_hw",
        "box_hw + 5 mm",
    )


def d_fan(d):
    box(
        d,
        1,
        "fan_y - 20 mm",
        "fan_y + 20 mm",
        "z_fan - 20 mm",
        "z_fan + 20 mm",
        f"{XI1} - fan_t",
        XI1,
    )


def d_small(d):
    for x, y, l, w, h in (
        ("-222 mm", "66 mm", "xl_l", "xl_w", 20),
        ("-145 mm", "72 mm", "mx_l", "mx_w", 6),
        ("-220 mm", "113 mm", "fh_l", "fh_w", 18),
        ("-160 mm", "113 mm", "fh_l", "fh_w", 18),
    ):
        B(
            d,
            f"{x} + 0.5 mm",
            f"{x} + 0.5 mm + {l}",
            f"{y} + 0.5 mm",
            f"{y} + 0.5 mm + {w}",
            "z_dk + 3 mm",
            f"z_dk + 3 mm + {h} mm",
        )


def d_leads(d):
    """the two 24 V wires in the gate, 2.6 mm over the insulation (assumed)"""
    for s in (-1, 1):
        cyl(
            d,
            1,
            f"lead_y0 + lead_w / 2 ul + {s} ul * 2.4 mm",
            "lead_z + 1.4 mm",
            "1.3 mm",
            "mw_x0 - 12 mm",
            "mw_x0 + mw_t + 6 mm",
        )


def d_wires(d):
    """33 wires, 3 layers: foot window, tile clamp, opening, channel, deck slot, inner clamp"""
    B(d, "-91.5 mm", "-60 mm", "-7.2 mm", "7.2 mm", "15 mm", "18.6 mm")
    B(d, "-98.5 mm", "-88.5 mm", "-45 mm", "7.2 mm", "17 mm", "27 mm")
    B(d, "-91.6 mm", "-88 mm", "-45.2 mm", "-30.8 mm", "18 mm", "z_dk + 22 mm")


def d_display(d):
    """7 inch display, plain block tilted 60 deg, only for the cable route; no case designed"""
    a = math.radians(60)
    u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    p = [
        (-480 - i * 121 * u[0] + j * 15 * v[0], 20 + i * 121 * u[1] + j * 15 * v[1])
        for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))
    ]
    poly(d, 1, [(-(q[0] + 960), q[1]) if False else q for q in p], "-245 mm", "-80 mm")


def d_screws(d):
    """the screws that could reach somewhere they must not: deck, seam bar, boards"""
    for x in DX:
        for y in (
            "-1 ul * box_hw + boss_in",
            "box_hw - boss_in",
            "seam_y - seam_w / 4 ul",
            "seam_y + seam_w / 4 ul",
        ):
            Z(d, "pilot_d / 2 ul", "z_dk - 10 mm", "z_dk", x=x, y=y)
            Z(d, "2.75 mm", "z_dk", "z_dk + 3 mm", x=x, y=y)
    for x in (-222, -195, -165, -135, -112):
        for y in ("seam_u - 4 mm", "seam_u + 4 mm"):
            Z(d, "pilot_d / 2 ul", "z_dk - 8 mm", "z_dk", x=f"{x} mm", y=y)
    for y0 in ("uA_y0", "uB_y0"):
        for hx, hy in ((13.97, 2.54), (15.24, 50.8), (66.04, 7.62), (66.04, 35.56)):
            Z(
                d,
                "pilot_d / 2 ul",
                "z_dk + so_h - 6.4 mm",
                "z_dk + so_h",
                x=f"ub_x0 + {hx} mm",
                y=f"{y0} + {hy} mm",
            )


BDUM = [
    ("D_PSU", d_psu),
    ("D_Inlet", d_inlet),
    ("D_Pi", d_pi),
    ("D_Unos", d_unos),
    ("D_Fan", d_fan),
    ("D_Small", d_small),
    ("D_Wires", d_wires),
    ("D_Leads", d_leads),
    ("D_Screws", d_screws),
    ("D_Display", d_display),
]
BNAMES = ["Tray_L", "Tray_R"] + [n for n, _ in BPARTS] + [n for n, _ in BDUM]


def d_env(d):
    """outline of the box, for the clearance check with the arm"""
    B(d, "box_x0", "box_x1", "-1 ul * box_hw", "box_hw", "0 mm", "z_top")


def flood(names, box_, seeds, blocks=(), step=1.0, path=None, cache={}):
    """voxel test on the real parts: which seeds are joined inside box_ (mm) for a cube-shaped probe of 2 steps (2 mm)?
    A gap of up to 1 mm never passes, 3 mm always does. path=(a, b): print the way from seed a to seed b.

    names: parts that count as solid; blocks: extra closed boxes; returns {seed name: set of joined seed names}
    """
    import collections

    x0, x1, y0, y1, z0, z1 = box_
    nx, ny, nz = (int(round((b - a) / step)) for a, b in ((x0, x1), (y0, y1), (z0, z1)))
    solid = bytearray(cache.get(tuple(names), nx * ny * nz))
    ox, oy, oz = (
        0.0137,
        0.0219,
        0.5,
    )  # off the round numbers, so that no ray runs along an edge
    for n in names if tuple(names) not in cache else ():
        d = app.Documents.Open(BX + rf"\BS_{n}.ipt", False)
        cols = collections.defaultdict(list)
        for b in d.ComponentDefinition.SurfaceBodies:
            r = b.CalculateFacets(0.01)
            _, nf, xyz, _, idx = r if len(r) == 5 else r[:5]
            for f in range(nf):
                t = [
                    tuple(xyz[3 * (idx[3 * f + k] - 1) + a] * 10 for a in range(3))
                    for k in range(3)
                ]
                (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
                det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
                if abs(det) < 1e-9:
                    continue
                for i in range(
                    max(0, int((min(ax, bx, cx) - x0) / step) - 1),
                    min(nx, int((max(ax, bx, cx) - x0) / step) + 2),
                ):
                    px = x0 + (i + 0.5) * step + ox
                    for j in range(
                        max(0, int((min(ay, by, cy) - y0) / step) - 1),
                        min(ny, int((max(ay, by, cy) - y0) / step) + 2),
                    ):
                        py = y0 + (j + 0.5) * step + oy
                        u = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) / det
                        v = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) / det
                        if u >= 0 and v >= 0 and u + v <= 1:
                            cols[i, j].append(az + u * (bz - az) + v * (cz - az))
        odd = 0
        for (i, j), zs in cols.items():
            zs.sort()
            if len(zs) % 2:
                odd += 1
                continue
            for a, b in zip(zs[::2], zs[1::2]):
                for k in range(
                    max(0, math.ceil((a - z0) / step - oz)),
                    min(nz, math.floor((b - z0) / step - oz) + 1),
                ):
                    solid[(i * ny + j) * nz + k] = 1
        if odd:
            print("odd columns", n, odd)
    cache[tuple(names)] = bytes(solid)
    for a0, a1, b0, b1, c0, c1 in blocks:
        for i in range(
            max(0, int((a0 - x0) / step)), min(nx, math.ceil((a1 - x0) / step))
        ):
            for j in range(
                max(0, int((b0 - y0) / step)), min(ny, math.ceil((b1 - y0) / step))
            ):
                for k in range(
                    max(0, int((c0 - z0) / step)), min(nz, math.ceil((c1 - z0) / step))
                ):
                    solid[(i * ny + j) * nz + k] = 1
    # the probe fills this voxel and its next neighbour in x, y and z
    A = int.from_bytes(solid, "little")
    for sh in (1, nz, ny * nz):
        A |= A >> (8 * sh)
    solid = bytearray(A.to_bytes(len(solid), "little"))
    at_ = lambda p: (
        (int((p[0] - x0) / step) * ny + int((p[1] - y0) / step)) * nz
        + int((p[2] - z0) / step)
    )
    out, size = {}, {}
    for s, p in seeds.items():
        if solid[at_(p)]:
            out[s] = "seed inside a part"
            continue
        seen = bytearray(solid)
        q = collections.deque([at_(p)])
        came = {} if path and path[0] == s else None
        seen[q[0]] = 2
        m = 0
        while q:
            c = q.popleft()
            m += 1
            k, r_ = c % nz, c // nz
            j, i = r_ % ny, r_ // ny
            for ok, e in (
                (k > 0, c - 1),
                (k < nz - 1, c + 1),
                (j > 0, c - nz),
                (j < ny - 1, c + nz),
                (i > 0, c - ny * nz),
                (i < nx - 1, c + ny * nz),
            ):
                if ok and not seen[e]:
                    seen[e] = 2
                    q.append(e)
                    if came is not None:
                        came[e] = c
        if came:
            c, way = at_(seeds[path[1]]), []
            while c in came:
                way.append(
                    (
                        round(x0 + c // nz // ny * step),
                        round(y0 + c // nz % ny * step),
                        round(z0 + c % nz * step),
                    )
                )
                c = came[c]
            print("way", path, way[::-6])
        out[s] = {t for t, w in seeds.items() if t != s and seen[at_(w)] == 2}
        size[s] = round(m * step**3 / 1000, 1)
    return out, size


def box_asm():
    """every part sits on the frame of the first tray half by three flush constraints"""
    fn = BX + r"\BS_Box.iam"
    D = _new(12291)
    D.ComponentDefinition.Parameters.DerivedParameterTables.Add(BSM)
    D.SaveAs(fn, False)
    bind(D)
    for i, n in enumerate(BNAMES):
        place(n, BX + rf"\BS_{n}.ipt", grounded=i == 0)
        if i:
            rigid(n, BNAMES[0])
    D.Update2(True)
    D.Save2(False)
    return D


def box_alarm():
    """the same alarm rule as in S_Params.ipt, now in BS_Master.ipt"""
    IL = app.ApplicationAddIns.ItemById(
        "{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}"
    ).Automation
    d = app.Documents.Open(BSM, True)
    U = d.ComponentDefinition.Parameters.UserParameters
    if "chk_fail" not in {p.Name for p in U}:
        U.AddByExpression("chk_fail", "0 ul", "ul").ExposedAsProperty = True
    try:
        IL.DeleteRule(d, "DesignChecks")
    except Exception:
        pass
    IL.AddRule(d, "DesignChecks", RULE.replace("Slim arm", "Base box"))
    IL.RunRule(d, "DesignChecks")
    r = [U.Item("chk_fail").Value]
    U.Item("uno_stack").Expression = "49 mm"  # control: one check has to fail
    d.Update()
    IL.RunRule(d, "DesignChecks")
    r.append(U.Item("chk_fail").Value)
    U.Item("uno_stack").Expression = "45 mm"
    d.Update()
    IL.RunRule(d, "DesignChecks")
    r.append(U.Item("chk_fail").Value)
    d.Save2(False)
    return r


def check_asm():
    """box outline and tile with the slim arm standing on the tile"""
    fn = BX + r"\BS_Check.iam"
    D = _new(12291)
    D.ComponentDefinition.Parameters.DerivedParameterTables.Add(BSM)
    D.SaveAs(fn, False)
    bind(D)
    place("Box", BX + r"\BS_Box.iam", grounded=True)
    place("Env", BX + r"\BS_Env.ipt")
    rigid("Env", "Box")
    place("Arm", SD + r"\S_Arm.iam", IDENT, (0, 0, 180.4))
    rigid("Arm", "Box", off=("0 mm", "0 mm", "tile_t + 174.4 mm"))
    D.Update2(True)
    D.Save2(False)
    return D


TINT = {
    "Tray_L": "b",
    "Tray_R": "b",
    "Deck_L": "a",
    "Deck_R": "a",
    "Lid_L": "d",
    "Lid_R": "d",
    "J1_Tile": "b",
    "PiShelf": "c",
    "SeamBar": "e",
    "FanCollar": "e",
    "LeadGate": "e",
    "Insert_Low": "c",
    "Insert_Up": "c",
    "ClampTile": "c",
    "ClampDeck": "c",
    "D_PSU": "steel",
    "D_Inlet": "black",
    "D_Pi": "blue",
    "D_Unos": "blue",
    "D_Fan": "dark",
    "D_Small": "blue",
    "D_Wires": "orange",
    "D_Leads": "orange",
    "D_Screws": "black",
    "D_Display": "dark",
}
LIFT = {
    "D_PSU": 60,
    "D_Leads": 60,
    "LeadGate": 80,
    "D_Inlet": 0,
    "SeamBar": 110,
    "Deck_L": 170,
    "Deck_R": 170,
    "ClampDeck": 170,
    "D_Screws": 230,
    "FanCollar": 250,
    "D_Unos": 250,
    "D_Fan": 250,
    "D_Small": 250,
    "PiShelf": 290,
    "D_Pi": 330,
    "Insert_Low": 330,
    "Insert_Up": 365,
    "Lid_L": 400,
    "Lid_R": 400,
    "D_Wires": 90,
    "ClampTile": 60,
}


def box_pics():
    """pictures from a temporary assembly that is never saved"""
    T_ = app.Documents.Add(12291, app.FileManager.GetTemplateFile(12291, 8962), True)
    TC = T_.ComponentDefinition
    oc = {}
    try:
        for n in BNAMES:
            oc[n] = TC.Occurrences.Add(BX + rf"\BS_{n}.ipt", tg.CreateMatrix())
            oc[n].Grounded = True
            _paint(T_, oc[n], TINT[n])
        app.ActiveView.DisplayMode = 8708
        im = BX + "\\img\\"
        oc["D_Display"].Visible = oc["D_Screws"].Visible = False
        for n in ("Lid_L", "Lid_R"):
            oc[n].Visible = False
        snap(
            T_, (330, -520, 520), (-90, 0, 50), im + "box_open.png", 520, w=1400, h=1000
        )
        snap(
            T_,
            (-700, 420, 380),
            (-130, 0, 50),
            im + "box_open_rear.png",
            470,
            w=1400,
            h=1000,
        )
        for n in ("Lid_L", "Lid_R", "D_Screws"):
            oc[n].Visible = True
        for n, z in LIFT.items():
            m = oc[n].Transformation
            m.SetTranslation(tg.CreateVector(0, 0, z / 10))
            oc[n].Grounded = False
            oc[n].SetTransformWithoutConstraints(m)
            oc[n].Grounded = True
        snap(
            T_,
            (700, -900, 700),
            (-115, 0, 265),
            im + "box_exploded.png",
            720,
            w=1100,
            h=1200,
        )
        A_ = TC.Occurrences
        for n in LIFT:
            oc[n].SetTransformWithoutConstraints(tg.CreateMatrix())
        oc["D_Display"].Visible = True
        m = tg.CreateMatrix()
        m.SetTranslation(tg.CreateVector(0, 0, 18.04))
        A_.Add(SD + r"\S_Arm.iam", m).Grounded = True
        snap(
            T_,
            (700, -1000, 600),
            (20, -150, 110),
            im + "box_with_arm.png",
            1050,
            w=1500,
            h=1000,
        )
    finally:
        T_.Close(True)
