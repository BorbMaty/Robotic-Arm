# ruff: noqa - build script that shares one Inventor session namespace, not an importable module
"""Second fit test: a closed slice of the J2 housing and the real J2 disc. Run after the scripts in ../cad up to j2.py and ../../../base_slim/cad/parts.py (bpart).

Both parts call the functions of the real parts, so they always show the current geometry and fits.
"""

ST0, ST1 = (
    "z2_d2 - 0.2 mm",
    "z2_a + 5 mm",
)  # slice: room of one disc, rib, 5 of the 9 mm of the 6811


def st_ring(d):
    """J2 housing from the second disc to the middle of the first 6811"""
    j2_house(d)
    Z(d, "r2_o", ST0, ST1, INT)


ST_PARTS = [("RingTest", st_ring), ("DiscTest", j2_disc)]


def st_build():
    for n, f in ST_PARTS:
        bpart(n, f, SD + r"\test\ST_", SPR)
