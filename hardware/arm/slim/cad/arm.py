# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Whole arm: the six joint assemblies, coupled through their own parts. The pose is set in one place, S_Pose.ipt (q1 ... q6)."""

SPO = SD + r"\S_Pose.ipt"
DRV = {
    1: "-11 ul * q1",
    2: "66 ul * q2",
    3: "42 ul * q3",
    4: "25 ul * q4",
    5: "-560 ul / 18 ul * q5",
    6: "5 ul * q6",
}


def pose_link():
    """pose part, and q_in of every joint assembly tied to it"""
    params(
        [
            (f"q{i}", "0 deg", f"J{i} angle, kinematics convention of the software")
            for i in range(1, 7)
        ],
        SPO,
    )
    for j in range(1, 7):
        d = app.Documents.Open(jd(j) + f"\\S{j}.iam", True)
        P_ = d.ComponentDefinition.Parameters
        if SPO not in [
            t.ReferencedDocumentDescriptor.FullDocumentName
            for t in P_.DerivedParameterTables
        ]:
            P_.DerivedParameterTables.Add(SPO)
        P_.UserParameters.Item("q_in").Expression = DRV[j]
        d.Update()
        d.Save2(False)


def nested(k, part):
    o = next(x for x in occ[k].SubOccurrences if x.Name.split(":")[0] == part)
    occ[k + "/" + part] = o
    return k + "/" + part


def arm_asm():
    D = asm(0, "S_Arm", SD)
    A_ = lambda j: jd(j) + f"\\S{j}.iam"
    place("S1", A_(1), IDENT, grounded=True)
    up = ((1, 0, 0), (0, 0, -1), (0, 1, 0))
    cy = ((0, 1, 0), (0, 0, 1), (1, 0, 0))
    cyb = ((0, 0, 1), (1, 0, 0), (0, 1, 0))
    place("S2", A_(2), up, (0, 0, 0))
    rigid("S2", nested("S1", "Turret"), up)
    place("S3", A_(3), up, (90, 0, 0))
    rigid(
        nested("S3", "Hub"),
        nested("S2", "Link"),
        ((-1, 0, 0), (0, -1, 0), (0, 0, 1)),
        ("90 mm", "0 mm", "0 mm"),
    )
    place("S4", A_(4), IDENT, (90, 0, 0))
    rigid("S4", nested("S3", "Housing"), cy)
    place("S5", A_(5), up, (290.2, 0, 0))
    rigid("S5", nested("S4", "Hub"), cyb, ("0 mm", "0 mm", "L3"))
    place("S6", A_(6), IDENT, (290.2, 0, 0))
    rigid("S6", nested("S5", "Cradle"), cy)
    finish(D)
    return D
