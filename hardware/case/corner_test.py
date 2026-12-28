"""Corner-post fit test for the controller case (FreeCAD 26.3, all units mm).

A short, floorless slice of the case wall. The heatsink sits in a recess and
screws into thickened corners, which are notched to clear the driver board.
Modelled in print orientation: heatsink recess facing up, no supports.

ASSUMPTION (unconfirmed): the driver board is centred on the heatsink.

Run from the repo root: freecadcmd hardware/case/corner_test.py
Output goes to hardware/case/build/ (not committed).
"""

import os

import FreeCAD
import Part

# Measured
HEATSINK_L = 135.0
HEATSINK_W = 85.0
HEATSINK_T = 4.0
HOLE_PITCH_L = 123.5
HOLE_PITCH_W = 73.5  # unconfirmed: measurements range from 72.5 to 75
BOARD_L = 114.5
BOARD_W = 67.5

# Design choices
FIT_CLEARANCE = 0.3  # gap per side around the heatsink
BOARD_CLEARANCE = 1.0 # gap per side between board and corner posts
WALL = 3.0
LIP = 2.0  # how far the wall overlaps the heatsink edge
POST_H = 12.0
POST_R = 4.5  # plastic kept around each screw, away from the board
PILOT_D = 3.4  # M4 screw cuts its own thread

V = FreeCAD.Vector


def centred_box(length, width, height, z=0.0):
    return Part.makeBox(length, width, height, V(-length / 2, -width / 2, z))


def build():
    recess_l = HEATSINK_L + 2 * FIT_CLEARANCE
    recess_w = HEATSINK_W + 2 * FIT_CLEARANCE
    cavity_l = HEATSINK_L - 2 * LIP
    cavity_w = HEATSINK_W - 2 * LIP

    body = centred_box(recess_l + 2 * WALL, recess_w + 2 * WALL, POST_H + HEATSINK_T)
    body = body.cut(
        [
            centred_box(cavity_l, cavity_w, POST_H),
            centred_box(recess_l, recess_w, HEATSINK_T, POST_H),
        ]
    )

    # Corner blocks run from the cavity corner to just past each screw.
    inner_x = HOLE_PITCH_L / 2 - POST_R
    inner_y = HOLE_PITCH_W / 2 - POST_R
    posts = centred_box(cavity_l, cavity_w, POST_H).cut(
        [
            centred_box(2 * inner_x, cavity_w, POST_H),
            centred_box(cavity_l, 2 * inner_y, POST_H),
        ]
    )
    body = body.fuse(posts)

    cuts = [
        centred_box(
            BOARD_L + 2 * BOARD_CLEARANCE, BOARD_W + 2 * BOARD_CLEARANCE, POST_H
        )
    ]
    for sx in (-1, 1):
        for sy in (-1, 1):
            centre = V(sx * HOLE_PITCH_L / 2, sy * HOLE_PITCH_W / 2, 0)
            cuts.append(Part.makeCylinder(PILOT_D / 2, POST_H, centre))
    return body.cut(cuts).removeSplitter()


def main():
    dx = (HOLE_PITCH_L - BOARD_L) / 2 - BOARD_CLEARANCE
    dy = (HOLE_PITCH_W - BOARD_W) / 2 - BOARD_CLEARANCE
    thinnest = (dx**2 + dy**2) ** 0.5 - PILOT_D / 2

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")
    os.makedirs(out, exist_ok=True)

    doc = FreeCAD.newDocument("CornerTest")
    obj = doc.addObject("Part::Feature", "CornerTest")
    obj.Shape = build()
    doc.recompute()

    shape = obj.Shape
    if not shape.isValid() or len(shape.Solids) != 1:
        raise RuntimeError("corner test is not a single valid solid")

    shape.copy().exportStl(os.path.join(out, "corner_test.stl"))
    shape.exportStep(os.path.join(out, "corner_test.step"))
    doc.saveAs(os.path.join(out, "corner_test.FCStd"))
    box = shape.BoundBox
    print(f"size {box.XLength:.1f} x {box.YLength:.1f} x {box.ZLength:.1f} mm")
    print(f"volume {shape.Volume / 1000:.1f} cm3")
    print(f"thinnest plastic between screw and board notch {thinnest:.2f} mm")


main()
