# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Fit and gear test piece: print this first, before any joint. All sizes come from S_Params.ipt."""


def test_piece(d):
    """module 0.75 ring (as in J5 and J6) with a pin for one planet, bearing seat, and three steps each for press pins, planet bores and inserts"""
    box(d, 3, "-22 mm", "62 mm", "-22 mm", "22 mm", "0 mm", "8 mm")
    int_(d, 48, 0.75, "2 mm", "8 mm", -0.15)
    ZC(d, "2 mm - c_press / 2 ul", "0 mm", "2 mm", "r6_p", "0 mm")
    ZC(d, "2.55 mm", "0 mm", "2 mm")
    ZC(d, "D_b0 / 2 ul + c_brg", "3 mm", "8 mm", "33 mm", "-10 mm")
    ZC(d, "7.5 mm", "0 mm", "3 mm", "33 mm", "-10 mm")
    for i in (-1, 0, 1):
        n = f"{12 + 6.0 * i:.1f} mm"
        ZC(
            d,
            f"2.5 mm - ( c_press + {i} ul * 0.05 mm ) / 2 ul",
            "0 mm",
            "8 mm",
            f"{33 + 8 * i} mm",
            "6 mm",
        )  # press fit 5 mm pin: looser, chosen, tighter from the right
        ZC(
            d,
            f"2 mm - ( c_press + {i} ul * 0.05 mm ) / 2 ul",
            "0 mm",
            "8 mm",
            f"{33 + 8 * i} mm",
            "15 mm",
        )  # the same for 4 mm
        ZC(
            d,
            f"2 mm + c_pin + {i} ul * 0.05 mm",
            "0 mm",
            "8 mm",
            "49 mm",
            f"{8 * i} mm",
        )  # planet on its pin
        ZC(
            d, f"2 mm + {i} ul * 0.1 mm", "0 mm", "7 mm", "57 mm", f"{8 * i} mm"
        )  # M3 insert
