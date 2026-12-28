"""Controller case: box, lid and breaker bracket (FreeCAD 26.3, all units mm).

The heatsink sets half its thickness into the lid from above, and the
electronics hang below it. The breaker lies underneath with its switch through
the front wall, clipped to a DIN rail profile printed as part of a separate bracket. The bracket
slides front to back, so the exact breaker depth does not matter. Battery and
motor leads drop into slots in the back wall with their XT60s on; the lid
clamps them.

x runs along the case, y from the front (switch) to the back, z = 0 is the
underside. The driver board is assumed centred on the heatsink (unconfirmed).
Breaker sizes are typical ones, not measured.

Run from the repo root: freecadcmd hardware/case/case.py
Output goes to hardware/case/build/ (not committed).
"""

import os

import FreeCAD
import MeshPart
import Part

VERSION = 10  # bump on every geometry change; used in the STL and STEP names

# Measured
HEATSINK_L, HEATSINK_W, HEATSINK_T = 135.0, 85.0, 4.0
HOLE_PITCH_L = 123.5
HOLE_PITCH_W = 73.5  # unconfirmed: measurements range from 72.5 to 75
BOARD_L, BOARD_W = 114.5, 67.5
STACK_H = 40.0  # driver board plus Nano, from the heatsink

# Breaker and rail, typical values (unconfirmed)
BREAKER_W = 36.0
BREAKER_BODY = 85.0  # terminal end to terminal end
BREAKER_FRONT = 45.0  # raised front that passes through the wall
BREAKER_SHOULDER = 44.0  # rail face to the shoulder beside the raised front
BREAKER_FACE = 60.0  # rail face to the raised front

# Printed 35 mm DIN rail profile
RAIL_W, RAIL_H = 35.0, 7.5
RAIL_WEB = 25.0  # solid middle
RAIL_LIP_T = 1.2  # lip edge the breaker clips over (steel rail is 1.0)
RAIL_LIP_FLAT = 2.5  # flat behind the lip edge, then 45 degrees to the middle
STOP_T = 2.0  # ledge under the breaker so it cannot slide down

# Box
OUTER_L, OUTER_W = 152.0, 118.0
WALL, FLOOR, LID_T = 3.0, 3.0, 3.0
CORNER_R = 6.0
INSIDE_R = 2.0  # rounding on inside corners
MID_X, MID_Y = OUTER_L / 2, OUTER_W / 2
BREAKER_Z = 31.0
STACK_GAP = 8.0  # between breaker and electronics
TOP = BREAKER_Z + BREAKER_W / 2 + STACK_GAP + STACK_H + HEATSINK_T
RECESS = 2.0  # how deep the heatsink sets into the lid
LID_TOP = TOP - HEATSINK_T + RECESS
RIM = LID_TOP - LID_T  # top edge of the box
BED_CHAMFER = 0.5  # on edges that print against the bed

# Heatsink seat (in the lid)
FIT_CLEARANCE = 0.4
BOARD_CLEARANCE = 1.0
SEAT_WALL, SEAT_LIP_T, LIP = 3.0, 3.0, 2.0
POST_H, POST_R = 12.0, 4.5
# Heat-set inserts made for 3D printing (M3 x 5.7, M4 x 8.1): hole diameter, depth
INSERT_M4, INSERT_M4_DEPTH = 5.7, 9.0
INSERT_M3, INSERT_M3_DEPTH = 4.0, 7.0
CLEAR_M4 = 4.5

# Lid fixing (M3)
LID_POST = 9.0
CLEAR_M3 = 3.4
RIM_T, RIM_H, RIM_GAP = 2.0, 4.0, 0.3

# Breaker bracket
PAD_TOP = 11.0
PAD_Y = (66.0, 98.0)
BRACKET_T, BRACKET_L, FOOT_T = 6.0, 60.0, 4.0
BRACKET_SCREW_X = 18.0
ADJUST = 4.0  # travel each way
RAIL_Y = WALL + 1.0 + BREAKER_SHOULDER  # face the breaker clips against

# Cable exits: two channels each, silicone wire up to 12 AWG
CABLE_D, CHANNEL_W, CHANNEL_PITCH = 4.5, 5.0, 8.0
CHANNEL_BOTTOM = RIM - 20.0
CLAMP_SQUEEZE = 0.5
EXITS = {"BATTERY": 32.0, "MOTOR": OUTER_L - 32.0}  # x centre of each exit
# Mounting tabs on the short sides, for self-tapping screws into the mower body
TAB_OUT, TAB_W, TAB_T = 20.0, 22.0, 5.0
TAB_SCREW_OUT = 12.0  # screw centre from the wall, leaves room for a driver
TAB_SCREW_D = 5.2  # suits screws up to about 4.8 mm
TAB_Y = (25.0, OUTER_W - 25.0)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

V = FreeCAD.Vector


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cbox(cx, cy, length, width, z0, z1):
    return box(cx - length / 2, cy - width / 2, z0, cx + length / 2, cy + width / 2, z1)


def cyl(x, y, d, z0, z1):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0))


def rounded(x0, y0, z0, x1, y1, z1, r):
    solid = box(x0, y0, z0, x1, y1, z1)
    edges = [e for e in solid.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.99]
    return solid.makeFillet(r, edges)


def soften(shape, wanted, radius):
    """Round the edges picked by wanted(start, end).

    Rounds them together so they blend where they meet. If that does not fit,
    rounds what it can one at a time. Returns the shape and a "done/picked" note.
    """

    def ends(e):
        return e.Vertexes[0].Point, e.Vertexes[-1].Point

    def usable(sh):  # collapsed edges at rounded corners have no curve
        return [e for e in sh.Edges if e.Length > 1e-4]

    def attempt(sh, edges):
        try:
            trial = sh.makeFillet(radius, edges)
        except Exception:  # the CAD kernel raises when a fillet does not fit
            return None
        return trial if trial.isValid() and len(trial.Solids) == 1 else None

    picked = [e for e in usable(shape) if wanted(*ends(e))]
    if not picked:
        return shape, "0/0"
    together = attempt(shape, picked)
    if together:
        return together, f"{len(picked)}/{len(picked)}"

    done = 0
    for middle in [e.valueAt((e.FirstParameter + e.LastParameter) / 2) for e in picked]:
        probe = Part.Vertex(middle)
        for edge in usable(shape):
            if wanted(*ends(edge)) and edge.distToShape(probe)[0] < 1e-4:
                trial = attempt(shape, [edge])
                if trial:
                    shape = trial
                    done += 1
                break
    return shape, f"{done}/{len(picked)}"


def bed_chamfer(shape, z, wanted=lambda a, b: True):
    """Trim the edges lying on the print bed, so a squashed first layer fits."""
    edges = []
    for e in shape.Edges:
        if e.Length < 1e-4:
            continue
        a, b = e.Vertexes[0].Point, e.Vertexes[-1].Point
        if abs(a.z - z) < 0.01 and abs(b.z - z) < 0.01 and wanted(a, b):
            edges.append(e)
    return shape.makeChamfer(BED_CHAMFER, edges)


def lid_screws():
    d = WALL + LID_POST / 2
    return [(x, y) for x in (d, OUTER_L - d) for y in (d, OUTER_W - d)]


def heatsink_screws():
    return [
        (MID_X + sx * HOLE_PITCH_L / 2, MID_Y + sy * HOLE_PITCH_W / 2)
        for sx in (-1, 1)
        for sy in (-1, 1)
    ]


def channels():
    return [x + s * CHANNEL_PITCH / 2 for x in EXITS.values() for s in (-1, 1)]


def engraved(text, size, x, z, front, depth=0.6):
    """Text cut into the outside of the front or back wall."""
    faces = [
        Part.makeFace(wires, "Part::FaceMakerBullseye")
        for wires in Part.makeWireString(text, FONT, size)
        if wires
    ]
    shape = Part.makeCompound([f.extrude(V(0, 0, depth)) for f in faces])
    c = shape.BoundBox.Center
    shape.translate(V(-c.x, -c.y, -depth))
    shape.rotate(V(0, 0, 0), V(1, 0, 0), 90)
    if not front:
        shape.rotate(V(0, 0, 0), V(0, 0, 1), 180)
    shape.translate(V(x, 0 if front else OUTER_W, z))
    return shape


def build_box():
    outer = rounded(0, 0, 0, OUTER_L, OUTER_W, RIM, CORNER_R)
    inner = rounded(
        WALL, WALL, FLOOR, OUTER_L - WALL, OUTER_W - WALL, RIM, CORNER_R - WALL
    )
    keep = [cbox(x, y, LID_POST, LID_POST, 0, RIM) for x, y in lid_screws()]
    for s in (-1, 1):
        x = MID_X + s * BRACKET_SCREW_X
        keep.append(box(x - 6, PAD_Y[0], 0, x + 6, PAD_Y[1], PAD_TOP))
    tie_y = OUTER_W - WALL - 11
    for x in EXITS.values():
        keep.append(cbox(x, tie_y, 18, 6, 0, CHANNEL_BOTTOM))

    # Round the hollow itself: its upright corners, then where walls meet floor.
    hollow = inner.cut(keep).removeSplitter()
    hollow, uprights = soften(hollow, lambda a, b: abs(a.z - b.z) > 1, INSIDE_R)
    hollow, floor = soften(
        hollow, lambda a, b: max(a.z, b.z) < FLOOR + 0.01, INSIDE_R - 0.5
    )
    print(f"box rounded: uprights {uprights}, floor line {floor}")
    body = outer.cut(hollow)

    adds = []
    for y in TAB_Y:
        tab = rounded(
            -TAB_OUT, y - TAB_W / 2, 0, OUTER_L + TAB_OUT, y + TAB_W / 2, TAB_T, 5
        )
        adds.append(tab.cut(box(WALL, 0, 0, OUTER_L - WALL, OUTER_W, TAB_T)))
    for x in EXITS.values():  # stops the tall tie posts wobbling as they print
        adds.append(
            box(x - 1.5, tie_y, 0, x + 1.5, OUTER_W - WALL / 2, CHANNEL_BOTTOM - 14)
        )
    body = bed_chamfer(body.fuse(adds).removeSplitter(), 0)

    screw_y = RAIL_Y + RAIL_H + BRACKET_T + 18
    cuts = [cyl(x, y, CLEAR_M3, RIM - 14, RIM) for x, y in lid_screws()]
    cuts += [
        cyl(x, y, INSERT_M3, RIM - INSERT_M3_DEPTH, RIM) for x, y in lid_screws()
    ]
    cuts += [
        cyl(x, y, TAB_SCREW_D, 0, TAB_T)
        for x in (-TAB_SCREW_OUT, OUTER_L + TAB_SCREW_OUT)
        for y in TAB_Y
    ]
    # Insert holes for the bracket: mid-travel of its slots.
    cuts += [
        cyl(MID_X + s * BRACKET_SCREW_X, screw_y, d, PAD_TOP - depth, PAD_TOP)
        for s in (-1, 1)
        for d, depth in ((INSERT_M3, INSERT_M3_DEPTH), (CLEAR_M3, 9.5))
    ]
    cuts.append(
        cbox(
            MID_X,
            WALL / 2,
            BREAKER_FRONT + 1.5,
            WALL,
            BREAKER_Z - BREAKER_W / 2 - 0.75,
            BREAKER_Z + BREAKER_W / 2 + 0.75,
        )
    )
    for x in EXITS.values():
        cuts.append(cbox(x, tie_y, 18, 3, CHANNEL_BOTTOM - 7, CHANNEL_BOTTOM - 3))
    r = CHANNEL_W / 2
    for x in channels():
        cuts.append(
            box(x - r, OUTER_W - WALL, CHANNEL_BOTTOM + r, x + r, OUTER_W, RIM)
        )
        cuts.append(
            Part.makeCylinder(
                r, WALL, V(x, OUTER_W - WALL, CHANNEL_BOTTOM + r), V(0, 1, 0)
            )
        )
    cuts.append(engraved("RESET STARTS BLADE", 7.5, MID_X, 78, True))
    cuts.append(engraved("WAIT FOR BLADE TO STOP", 6, MID_X, 65, True))
    for name, x in EXITS.items():
        cuts.append(engraved(name, 7, x, CHANNEL_BOTTOM - 12, False))
    return body.cut(cuts).removeSplitter()


def build_lid():
    seat_l = HEATSINK_L + 2 * FIT_CLEARANCE
    seat_w = HEATSINK_W + 2 * FIT_CLEARANCE
    open_l, open_w = HEATSINK_L - 2 * LIP, HEATSINK_W - 2 * LIP
    face = TOP - HEATSINK_T  # board side of the heatsink
    low = face - POST_H
    pad_x, pad_y = HOLE_PITCH_L - 2 * POST_R, HOLE_PITCH_W - 2 * POST_R

    lid = rounded(0, 0, RIM, OUTER_L, OUTER_W, LID_TOP, CORNER_R)
    lid = lid.fuse(
        cbox(
            MID_X,
            MID_Y,
            seat_l + 2 * SEAT_WALL,
            seat_w + 2 * SEAT_WALL,
            face - SEAT_LIP_T,
            LID_TOP,
        )
    )
    lid = lid.cut(
        [
            cbox(MID_X, MID_Y, seat_l, seat_w, face, LID_TOP),
            cbox(MID_X, MID_Y, pad_x, open_w, low, LID_TOP),
            cbox(MID_X, MID_Y, open_l, pad_y, low, LID_TOP),
        ]
    )
    posts = cbox(MID_X, MID_Y, seat_l, seat_w, low, face).cut(
        [
            cbox(MID_X, MID_Y, pad_x, seat_w, low, face),
            cbox(MID_X, MID_Y, seat_l, pad_y, low, face),
        ]
    )

    # Locating rim just inside the walls, cleared around the lid posts.
    g = WALL + RIM_GAP
    rim = box(g, g, RIM - RIM_H, OUTER_L - g, OUTER_W - g, RIM).cut(
        box(
            g + RIM_T,
            g + RIM_T,
            RIM - RIM_H,
            OUTER_L - g - RIM_T,
            OUTER_W - g - RIM_T,
            RIM,
        )
    )
    keep = LID_POST + 2 * RIM_GAP + 1 + 2 * INSIDE_R
    rim = rim.cut(
        [cbox(x, y, keep, keep, RIM - RIM_H, RIM) for x, y in lid_screws()]
    )

    # Tongues fill the channels and press on the cables, backed by a plate inside.
    tongue_z = CHANNEL_BOTTOM + CABLE_D - CLAMP_SQUEEZE
    plate_y = OUTER_W - WALL - RIM_GAP
    adds = [posts, rim]
    for x in EXITS.values():
        adds.append(box(x - 9, plate_y - 3, tongue_z, x + 9, plate_y, RIM))
    for x in channels():
        half = (CHANNEL_W - 0.4) / 2
        adds.append(box(x - half, plate_y - 1, tongue_z, x + half, OUTER_W, RIM))
    lid = lid.fuse(adds)

    cuts = []
    # Inserts go in from below, so the screws pull them against solid plastic.
    cuts += [cyl(x, y, CLEAR_M4, low, face) for x, y in heatsink_screws()]
    cuts += [
        cyl(x, y, INSERT_M4, low, low + INSERT_M4_DEPTH) for x, y in heatsink_screws()
    ]
    cuts.append(
        cbox(
            MID_X,
            MID_Y,
            BOARD_L + 2 * BOARD_CLEARANCE,
            BOARD_W + 2 * BOARD_CLEARANCE,
            low,
            face,
        )
    )
    lid = lid.cut(cuts).removeSplitter()

    collar_x, collar_y = seat_l / 2 + SEAT_WALL, seat_w / 2 + SEAT_WALL

    def inside(a, b):
        return all(
            abs(q.x - MID_X) < collar_x + 0.01 and abs(q.y - MID_Y) < collar_y + 0.01
            for q in (a, b)
        )

    def level(a, b, z):
        return max(abs(a.z - z), abs(b.z - z)) < 0.01

    def post_corner(a, b):
        return inside(a, b) and abs(a.z - b.z) > 2.5 and max(a.z, b.z) < face + 0.01

    lid, corners = soften(lid, post_corner, 0.45)  # the board notch steps are 1 mm
    lid, roots = soften(
        lid,
        lambda a, b: inside(a, b) and level(a, b, RIM) and (a - b).Length > 50,
        1.0,
    )
    print(f"lid rounded: post corners {corners}, collar root {roots}")
    lid = lid.cut([cyl(x, y, CLEAR_M3, RIM, LID_TOP) for x, y in lid_screws()])
    return bed_chamfer(lid.removeSplitter(), LID_TOP)


def build_bracket():
    y0 = RAIL_Y + RAIL_H
    y1 = y0 + BRACKET_T
    foot_end = y1 + 32
    half = BRACKET_L / 2
    top = BREAKER_Z + BREAKER_W / 2 + 2
    z0 = PAD_TOP + FOOT_T
    body = box(MID_X - half, y0, PAD_TOP, MID_X + half, y1, top).fuse(
        box(MID_X - half, y0, PAD_TOP, MID_X + half, foot_end, z0)
    )
    ribs = []
    for x in (MID_X - half, MID_X + half - 4):
        tri = Part.makePolygon(
            [  # blunt ends, so the rounding has something to run along
                V(x, y1, z0),
                V(x, foot_end, z0),
                V(x, foot_end, z0 + 4),
                V(x, y1 + 4, top),
                V(x, y1, top),
                V(x, y1, z0),
            ]
        )
        ribs.append(Part.Face(tri).extrude(V(4, 0, 0)))
    body = body.fuse(ribs).removeSplitter()

    # Rail cross-section, drawn from above and extruded upwards.
    edge, web = RAIL_W / 2, RAIL_WEB / 2
    slope = edge - RAIL_LIP_FLAT - web
    side = [
        (edge, RAIL_Y),
        (edge, RAIL_Y + RAIL_LIP_T),
        (edge - RAIL_LIP_FLAT, RAIL_Y + RAIL_LIP_T),
        (web, RAIL_Y + RAIL_LIP_T + slope),
        (web, y0),
    ]
    outline = [V(MID_X + x, y, PAD_TOP) for x, y in side]
    outline += [V(MID_X - x, y, PAD_TOP) for x, y in reversed(side)]
    outline.append(outline[0])
    rail = Part.Face(Part.makePolygon(outline)).extrude(V(0, 0, top - PAD_TOP))
    stop = rounded(
        MID_X - web, RAIL_Y - 8, PAD_TOP, MID_X + web, y0, PAD_TOP + STOP_T, 3
    )
    rib_x = half - 4

    def wanted(a, b):
        on_foot = max(abs(a.z - z0), abs(b.z - z0)) < 0.01
        on_upright = max(abs(a.y - y1), abs(b.y - y1)) < 0.01
        between = max(abs(a.x - MID_X), abs(b.x - MID_X)) < rib_x + 0.01
        # Leave the two outer edges: the end of the foot and the top.
        outer = min(a.y, b.y) > foot_end - 0.01 or min(a.z, b.z) > top - 0.01
        return between and (on_foot or on_upright) and not outer

    body, count = soften(body, wanted, INSIDE_R)

    # Outside corners. The underside stays square: it sits on the print bed.
    def front_corner(a, b):
        return abs(a.z - b.z) > 1 and all(
            abs(q.y - y0) < 0.01 and abs(abs(q.x - MID_X) - half) < 0.01 for q in (a, b)
        )

    def rib_edge(a, b):
        on_rib = all(
            min(abs(abs(q.x - MID_X) - half), abs(abs(q.x - MID_X) - rib_x)) < 0.01
            for q in (a, b)
        )
        upright = abs(a.z - b.z) > 1 and abs(a.y - b.y) < 0.01
        return on_rib and min(a.y, b.y) > y1 - 0.01 and (
            upright or min(a.z, b.z) > z0 + 0.01
        )

    body, fronts = soften(body, front_corner, 3.0)
    body, rib_edges = soften(body, rib_edge, 1.2)
    body = bed_chamfer(body, PAD_TOP, lambda a, b: max(a.y, b.y) > y0 + 0.01)
    print(f"bracket rounded: inside {count}, front {fronts}, ribs {rib_edges}")

    cuts = []
    for s in (-1, 1):
        x, y = MID_X + s * BRACKET_SCREW_X, y1 + 18
        cuts += [
            cyl(x, y - ADJUST, CLEAR_M3, PAD_TOP, z0),
            cyl(x, y + ADJUST, CLEAR_M3, PAD_TOP, z0),
            cbox(x, y, CLEAR_M3, 2 * ADJUST, PAD_TOP, z0),
        ]
    return body.cut(cuts).fuse([rail, stop]).removeSplitter()


def stand_ins():
    """Simple blocks for the parts inside, to check for collisions."""
    z0, z1 = BREAKER_Z - BREAKER_W / 2, BREAKER_Z + BREAKER_W / 2
    face = TOP - HEATSINK_T
    hb, hf = BREAKER_BODY / 2, BREAKER_FRONT / 2
    breaker = box(MID_X - hb, RAIL_Y - BREAKER_SHOULDER, z0, MID_X + hb, RAIL_Y, z1).fuse(
        box(MID_X - hf, RAIL_Y - BREAKER_FACE, z0, MID_X + hf, RAIL_Y, z1)
    )
    return {
        "Heatsink": cbox(MID_X, MID_Y, HEATSINK_L, HEATSINK_W, face, TOP),
        "Electronics": cbox(MID_X, MID_Y, BOARD_L, BOARD_W, face - STACK_H, face),
        "Breaker": breaker,
    }


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")
    os.makedirs(out, exist_ok=True)

    doc = FreeCAD.newDocument("ControllerCaseV10")
    shapes = {"Box": build_box(), "Lid": build_lid(), "Bracket": build_bracket()}
    solids = {**shapes, **stand_ins()}
    for name, shape in solids.items():
        doc.addObject("Part::Feature", name).Shape = shape
    doc.recompute()

    names = list(solids)
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            clash = solids[a].common(solids[b]).Volume
            if clash > 0.01:
                print(f"CLASH {a} / {b}: {clash:.1f} mm3")

    for name, shape in shapes.items():
        if not shape.isValid() or len(shape.Solids) != 1:
            raise RuntimeError(f"{name}: valid={shape.isValid()} solids={len(shape.Solids)}")
        stem = os.path.join(out, f"case_{name.lower()}_v{VERSION}")
        shape.exportStep(stem + ".step")
        printable = shape.copy()
        if name == "Lid":  # print with the outside face down
            printable.rotate(V(0, 0, 0), V(1, 0, 0), 180)
        b = printable.BoundBox
        printable.translate(V(-b.XMin, -b.YMin, -b.ZMin))
        mesh = MeshPart.meshFromShape(
            Shape=printable, LinearDeflection=0.05, AngularDeflection=0.35
        )
        if (
            not mesh.isSolid()
            or mesh.countComponents() != 1
            or mesh.hasSelfIntersections()
            or mesh.hasNonManifolds()
        ):
            raise RuntimeError(f"{name}: mesh is not clean enough to print")
        mesh.write(stem + ".stl")
        print(
            f"{name}: {b.XLength:.1f} x {b.YLength:.1f} x {b.ZLength:.1f} mm, "
            f"{shape.Volume / 1000:.0f} cm3 solid"
        )
    print(f"assembled height {TOP:.1f} mm")
    doc.saveAs(os.path.join(out, f"case_v{VERSION}.FCStd"))


main()
