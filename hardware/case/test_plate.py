"""Heatsink fit-test plate for the controller case (FreeCAD 26.3, all units mm).

A thin frame that checks the heatsink outline and M4 hole pattern
before the full case is printed. Prints flat, recess facing up, no supports.

Run from the repo root: freecadcmd hardware/case/test_plate.py
Output goes to hardware/case/build/ (not committed).
"""

import os

import FreeCAD
import Part

VERSION = 5  # bump on every geometry change; used in the STL and STEP names

# Measured on the heatsink
HEATSINK_L = 135.0
HEATSINK_W = 85.0
HOLE_PITCH_L = 123.5
HOLE_PITCH_W = 73.5  # unconfirmed: measurements range from 72.5 to 75

# Design choices
FIT_CLEARANCE = 0.3  # gap per side around the heatsink
WALL = 3.0  # rim around the recess
FLOOR = 1.0
RIM_H = 1.0  # just enough to locate on the heatsink edges; total height 2 mm
SCREW_HOLE_D = 4.5  # M4 clearance
BOARD_L = 114.5  # driver board, assumed centred on the heatsink (unconfirmed)
BOARD_W = 67.5
BOARD_CLEARANCE = 1.0  # gap per side between board and corner pads
LIP = 2.0  # how far the frame overlaps the heatsink edge
PAD_R = 4.5  # plastic kept around each screw, away from the board

V = FreeCAD.Vector


def centred_box(length, width, height, z=0.0):
    return Part.makeBox(length, width, height, V(-length / 2, -width / 2, z))


def build():
    recess_l = HEATSINK_L + 2 * FIT_CLEARANCE
    recess_w = HEATSINK_W + 2 * FIT_CLEARANCE

    plate = centred_box(recess_l + 2 * WALL, recess_w + 2 * WALL, FLOOR + RIM_H)
    cuts = [
        centred_box(recess_l, recess_w, RIM_H, FLOOR),
        # Two crossing openings leave a pad in each corner, room for wires between.
        centred_box(HOLE_PITCH_L - 2 * PAD_R, HEATSINK_W - 2 * LIP, FLOOR),
        centred_box(HEATSINK_L - 2 * LIP, HOLE_PITCH_W - 2 * PAD_R, FLOOR),
        centred_box(
            BOARD_L + 2 * BOARD_CLEARANCE, BOARD_W + 2 * BOARD_CLEARANCE, FLOOR
        ),
    ]
    for sx in (-1, 1):
        for sy in (-1, 1):
            centre = V(sx * HOLE_PITCH_L / 2, sy * HOLE_PITCH_W / 2, 0)
            cuts.append(Part.makeCylinder(SCREW_HOLE_D / 2, FLOOR, centre))
    return plate.cut(cuts).removeSplitter()


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")
    os.makedirs(out, exist_ok=True)

    doc = FreeCAD.newDocument("HeatsinkTestPlate")
    obj = doc.addObject("Part::Feature", "TestPlate")
    obj.Shape = build()
    doc.recompute()

    shape = obj.Shape
    if not shape.isValid() or len(shape.Solids) != 1:
        raise RuntimeError("test plate is not a single valid solid")

    obj.Shape.copy().exportStl(os.path.join(out, f"test_plate_v{VERSION}.stl"))
    obj.Shape.exportStep(os.path.join(out, f"test_plate_v{VERSION}.step"))
    doc.saveAs(os.path.join(out, "test_plate.FCStd"))
    box = shape.BoundBox
    print(f"size {box.XLength:.1f} x {box.YLength:.1f} x {box.ZLength:.1f} mm")
    print(f"volume {shape.Volume / 1000:.1f} cm3")


main()
