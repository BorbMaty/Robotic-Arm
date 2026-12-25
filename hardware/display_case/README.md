# Desk case for the 7 inch display

For the Waveshare 7HP-CAPQLED, standing free on the arm's right side, not fixed to the base box. **Draft: nothing printed. The measured plugs are in the CAD.**
`DC_Case.iam` is the case, `DC_Scene.iam` shows it beside the box and the arm. All sizes are in `DC_Params.ipt`; its rule `DesignChecks` writes the number of failed checks into `chk_fail` (0 now).

![front](img/case_front.png)

![rear](img/case_rear.png)

![rear, back taken off](img/case_rear_open.png)

![with box and arm](img/case_with_arm.png)

| | |
|---|---|
| Front | 190 x 139 mm, 25 mm thick, centred on the **picture** |
| With the cable hood | 257 mm wide |
| Screen to table | 60 deg (`q_lean`); 55 to 70 deg checked for clashes |
| Printed mass | about 0.26 kg at 25 % infill (estimate), five different parts and the pins |
| Place | origin at x -200, y -540 mm from the J1 axis, screen facing the arm's front. Nearest point 427 mm from the axis, the arm sweeps 398 mm |

## Display, from the maker's STEP file and drawing
Holes 156.8 x 115.2 mm. **Ears 165 x 124.4 mm** (`docs/bom.md` says 121.2, that is only the straight part of the ear). The maker's drawing gives 164.9 x 124.27.
With HDMI on the right seen from the front, the picture sits 2 mm to the left and 3.6 mm above the board centre, wide black border at the bottom. The maker's drawing shows the same, so this **agrees** with Mara's check.
Buttons from top to bottom: Power, Menu, Up/Left, Down/Right, Exit. The **upper** micro USB is Touch, the lower one Power Only. In the maker's photo the glass sticks out about 1.5 mm past the board on the HDMI side; the STEP file does not show that, the case has room for it.

## How it works
- Four posts carry the ears (M3x8). The face stays 0.6 mm off the glass; a soft strip of up to 0.5 mm can go there. The opening is 0.5 mm larger than the picture on each side and chamfered, so a finger reaches the edge.
- Five loose push pins pass the buttons through the left wall; the names are engraved beside them on the face (3 mm capitals).
- **Hood on the right:** covers the plugs, set back 5.6 mm, open to the rear. All sockets are reachable from there without tools, also "Power Only". The cables bend once to the rear and are tied to the outer wall, so a pull does not reach the sockets.
  If the real plugs are larger, only the hood has to be printed again.
- Tray between the legs: crossbar and box for ballast.

## Printed parts (PETG, 0.4 mm nozzle, 0.2 mm layers, no supports)

| Part | Size, mm | Printer | Orientation |
|---|---|---|---|
| Front | 190 x 139 x 23 | **A1 only** | face down; textured or smooth plate decides the look |
| Back | 190 x 139 x 2.4 | **A1 only** | outside down |
| Hood | 67 x 82 x 43 | both | front down |
| Leg, 2x the same | 135 x 117 x 10 | both | flat |
| Tray | 138 x 75 x 20 | both | floor down |
| PushPin, 5x | dia 8 x 15 | both | thick end down, brim |

Screws: M3x8 4 (ears), M3x8 countersunk 4 (back), M3x10 2 (hood), M3x20 with nut 4 (legs), M3x16 4 (tray). 3 cable ties, 4 rubber feet.

## Assembly
1. Hood to the Front, 2 M3x10 from the inside. Now, because the display covers them later.
2. Five pins into the left wall from the inside, thin end out. Front lies on its face from here on.
3. Display in, HDMI towards the hood, 4 M3x8, only hand-tight.
4. Legs to the Back, 4 M3x20 from the inside, nuts outside. Tray between the legs, 4 M3x16 from outside.
5. Back on, 4 M3x8 countersunk. The legs leave 8 mm for the screwdriver.
6. HDMI and Touch in through the rear of the hood, one cable tie each. Rubber feet. Ballast into the tray, held with glue or foam.

## Standing firm, `checks.py`, pressed with 5 N

| Ballast | Top edge, tipping factor | Button from the side, tipping factor | Friction needed (top / button) |
|---|---|---|---|
| none | 1.09 | **0.68: tips** | 0.62 / 1.13 |
| 0.5 kg | 1.51 | 1.53 | 0.37 / 0.54 |
| **0.7 kg** | **1.68** | **1.87** | 0.31 / 0.44 |

So it **needs about 0.7 kg of scrap steel**, for example parts of the donor printer (fills about half of the tray), and rubber feet. Without ballast hold the case on the right when you press a button.
Display mass 0.2 kg and infill are assumed.

## Cables (estimates, with some slack)

| | Screen to the arm's front (default) | Screen the other way |
|---|---|---|
| Way | out at the rear, one bend, straight to the box | behind the case, then to the box |
| HDMI | about 0.5 m | about 0.8 m |
| Touch USB, into the Pi | about 0.6 m | about 0.9 m |

One metre each fits both. The maker's page shows a 35 cm micro USB cable in the packet: **too short for the default place**. The Pi end needs a micro HDMI plug; the adapter in the packet probably does not fit the opening in the box, so a direct cable is better.

## Checks

| Check | Result |
|---|---|
| Interference with the maker's model and with a simple one, 2026-12-24 | none; HDMI plug 0.8 mm from the Hood (`chk_hood`), 0.7 mm from the Back |
| Controls: hood 5 mm, pin 1 mm, display 1 mm, tray 4 mm out of place | all reported |
| Flex: HDMI plug 46 mm long, plug 24 mm wide, display 0.5 mm larger, 55 and 70 deg | clear |
| Flex: plug 50 mm long, display 2 mm larger, glass gap 0.2 mm | alarm, as intended |

## Open points
- The plug and cable sizes measured 2026-12-24 are in the CAD, only the bend radius, 25 mm, is assumed.
- Heat: a shop lists 2.15 W for the display, the maker gives no value. Vents are there, nothing calculated.
- Travel and force of the buttons are unknown; `g_pin` (0.3 mm) is the play before a pin touches.
- `DC_D_Display.ipt` is the maker's model, converted. Its licence is unknown, so it is git-ignored: on a fresh clone `DC_Case.iam` asks for it, skip it or convert the maker's STEP again.

## Rebuild
Inside the Inventor MCP session: the scripts of `../arm/slim/cad/` and `../base_slim/cad/` as listed there, then `cad/case.py`. The leaning angle and all sizes are parameters, no rebuild needed.
