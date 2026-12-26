"""Writes names on the section picture: img/v2_sections_raw.png (from Inventor) to img/v2_sections.png.

Run: uv run python hardware/arm/ur_study/label.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shapes import values

IMG = Path(__file__).parent / "img"
MM = 1300 / 235  # pixels per mm, from the camera in cad/build.py
X0, Y0 = 650 + 47 * MM, 700 - 76 * MM  # pixel of s = 0 on the J4 axis


def main():
    """title and part names of all three joints"""
    v = values()
    im = Image.open(IMG / "v2_sections_raw.png").convert("RGB")
    d = ImageDraw.Draw(im)
    big, small = (ImageFont.load_default(size) for size in (26, 18))
    for i, (j, text) in enumerate(
        ((4, "36:1, C005"), (5, "25:1, NEMA 14"), (6, "5:1, NEMA 14"))
    ):
        y, r = Y0 + 75 * i * MM, v[f"r{j}"]
        size = f"J{j}   {text}   dia {2 * r:.0f} x {v[f'L{j}c']:.0f} mm"
        d.text((30, y - 15), size.split("   ")[0], font=big, fill="white")
        d.text(
            (X0 + 20, y - 40),
            size.replace("   ", "\n"),
            font=small,
            fill="white",
            spacing=8,
        )
        spots = [
            ("motor", (v[f"s{j}_m"] + v[f"s{j}_f"]) / 2),
            ("gears", (v[f"s{j}_1"] + v[f"s{j}_h"]) / 2),
            ("bearings", v[f"s{j}_a"] + 7.25),
            ("cable + sensor", (v[f"s{j}_ch"] + v[f"L{j}c"]) / 2),
        ]
        for name, s in spots:
            x = X0 - s * MM
            w = d.textlength(name, font=small)
            d.text((x - w / 2, y - r * MM - 34), name, font=small, fill="white")
            d.line((x, y - r * MM - 12, x, y - r * MM - 3), fill="white", width=2)
    im.save(IMG / "v2_sections.png")


if __name__ == "__main__":
    main()
