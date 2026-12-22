#!/usr/bin/env python3
"""Make a Flatliner print dummy whose J1 (Amass XT60PW-M) accepts a real XT60-F plug.

Run from the repo root:  freecadcmd scripts/make_xt60fit_dummy.py

Inputs : mechanical/rev8.3_assembled_dummy.stl   (unchanged)
Outputs: mechanical/rev8.3_assembled_dummy_xt60fit.stl
         mechanical/rev8.3_xt60fit_coupon.stl      (J1 socket on a small piece of board)
Optional: XT60FIT_PLUG_STEP=/path/plug.step also writes the mating XT60-F plug solid
(fit check only; keep it outside the repo).

The existing dummy has a solid J1 body with two cosmetic 4.5 mm recesses. This script
cuts a real socket into that body: the XT60-F nose profile (with its two chamfered
corners and the centre key rib) plus a print clearance, open through the mating face,
no pins. The cut starts outside the mating face, so the cosmetic recesses disappear.

Coordinates: STL mm, board corner (0, 0), bottom Z = 0, J1 mating face at X = 0.11,
facing -X. Board + is the high-Y side of J1, - is the low-Y side.

Sources (see mechanical/README.md):
  XT60-F nose profile: KiCad 9 3D library AMASS_XT60-F_1x02_P7.2mm_Vertical.step
    nose 14.00 x 6.60 mm, chamfers on the pad 1 (-) end, nose length 7.70 mm
    (shoulder z 8.00 to nose face z 15.70), centre key rib 1.00 mm past the nose face.
  XT60-F drawing Amass V1.2: nose 7.70, 15.70, 20.20, body 15.50 x 8.10.
  XT60PW-M drawing Amass V1.2: cavity measured 14.1 x 6.7 mm, chamfers on one end of
    the 15.5 mm axis, cavity depth about 8.7 mm, body 15.50 x 18.20 x 8.40.
"""
import os
import sys
import FreeCAD
import Part
import Mesh
from FreeCAD import Vector

# ---------------- parameters (mm) ----------------
CLEARANCE = 0.20        # per side, PETG, 0.4 mm nozzle, Bambu H2S (about half a line width)
CAVITY_DEPTH = 9.50     # from the mating face to the cavity back; plug needs 7.70 + 1.00 rib = 8.70
MOUTH_OVERCUT = 1.00    # cutter starts this far outside the mating face

# J1 body in the STL (measured from rev8.3_assembled_dummy.stl, matches the datasheet envelope)
X_MATE = 0.11
J1_Y_MIN, J1_Y_MAX = 10.65, 26.15
J1_Z_MIN, J1_Z_MAX = 1.60, 10.00
BOARD_T = 1.60

# XT60-F nose outline in plug model coordinates (KiCad XT60-F model, slice through the nose)
# plug x: along the 14.00 mm nose width, pad 1 (-) end at -3.40, pad 2 (+) end at 10.60
# plug y: along the 6.60 mm nose thickness
NOSE = [(-3.40, -1.199), (-3.40, 1.199), (-0.878, 3.30), (10.60, 3.30),
        (10.60, -3.30), (-0.878, -3.30)]
NOSE_CX = 3.60          # centre of the nose width = midway between the contacts (0 and 7.2)
NOSE_LEN = 7.70         # nose face to shoulder (datasheet 7.70)
RIB = (2.95, 4.25, -1.70, 2.30)   # centre key rib, plug x0, x1, y0, y1
RIB_LEN = 1.00          # rib beyond the nose face
PLUG_BODY = [(-4.15, -1.55), (-4.15, 1.55), (-1.15, 4.05), (11.35, 4.05),
             (11.35, -4.05), (-1.15, -4.05)]   # grip body 15.50 x 8.10, chamfers on the - end
PLUG_BACK = 8.00        # grip body length behind the shoulder (model z 0..8.0)

# coupon
COUPON_X = 26.0
COUPON_Y = (6.0, 31.0)


def plug_to_stl(px, py):
    """Plug model (px, py) -> STL (Y, Z). Plug -x (pad 1, -) goes to low STL Y."""
    cy = (J1_Y_MIN + J1_Y_MAX) / 2
    cz = (J1_Z_MIN + J1_Z_MAX) / 2
    return cy + (px - NOSE_CX), cz + py


def profile_wire(points, x_plane, offset=0.0):
    pts = [Vector(x_plane, *plug_to_stl(px, py)) for px, py in points]
    wire = Part.makePolygon(pts + [pts[0]])
    if offset:
        face = Part.Face(wire)
        off = face.makeOffset2D(offset, join=0)   # sharp corners
        wire = off.OuterWire if hasattr(off, 'OuterWire') else off.Wires[0]
    return wire


def cavity_cutter(clearance=CLEARANCE, depth=CAVITY_DEPTH):
    x0 = X_MATE - MOUTH_OVERCUT
    length = depth + MOUTH_OVERCUT
    wire = profile_wire(NOSE, x0, clearance)
    return Part.Face(wire).extrude(Vector(length, 0, 0))


def plug_solid(insertion_extra=0.0):
    """XT60-F plug at full insertion: shoulder on the mating face, nose inside the socket.
    insertion_extra > 0 pushes it further in (used to test the stop)."""
    # depth coordinate d measured from the shoulder into the socket (d > 0 inside)
    # STL x = X_MATE + d; the socket is in +X from the mating face, outside is -X.
    # nose occupies d = 0 .. 7.70, rib to 8.70, grip body d = -8 .. 0 (outside)
    def prism(points, d0, d1):
        xa = X_MATE + d0 - insertion_extra
        xb = X_MATE + d1 - insertion_extra
        wire = profile_wire(points, xa)
        return Part.Face(wire).extrude(Vector(xb - xa, 0, 0))
    nose = prism(NOSE, 0.0, NOSE_LEN)
    body = prism(PLUG_BODY, -PLUG_BACK, 0.0)
    x0, x1, y0, y1 = RIB
    rib = prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], NOSE_LEN, NOSE_LEN + RIB_LEN)
    s = nose.fuse(body).fuse(rib).removeSplitter()
    return s


def load_dummy(path):
    m = Mesh.Mesh(path)
    shape = Part.Shape()
    shape.makeShapeFromMesh(m.Topology, 0.01)
    solid = Part.makeSolid(shape)
    solid = solid.removeSplitter()
    return solid


def export_stl(shape, path, tol=0.01):
    mesh = Mesh.Mesh()
    pts, facets = shape.tessellate(tol)
    mesh.addFacets([[pts[a], pts[b], pts[c]] for a, b, c in facets])
    mesh.write(path)


def main():
    here = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.path.join(os.getcwd(), 'scripts')
    root = os.path.dirname(here)
    mech = os.path.join(root, 'mechanical')
    src = os.path.join(mech, 'rev8.3_assembled_dummy.stl')
    dummy = load_dummy(src)
    print('dummy solids', len(dummy.Solids), 'valid', dummy.isValid(), 'volume %.2f' % dummy.Volume)

    cut = cavity_cutter()
    fit = dummy.cut(cut).removeSplitter()
    fit = max(fit.Solids, key=lambda s: s.Volume) if len(fit.Solids) > 1 else fit
    print('fit solids', len(fit.Solids), 'valid', fit.isValid(), 'volume %.2f' % fit.Volume)
    export_stl(fit, os.path.join(mech, 'rev8.3_assembled_dummy_xt60fit.stl'))

    # coupon: same geometry, clipped to a small piece of board around J1
    box = Part.makeBox(COUPON_X, COUPON_Y[1] - COUPON_Y[0], 20.0, Vector(0, COUPON_Y[0], -1))
    coupon = fit.common(box).removeSplitter()
    print('coupon solids', len(coupon.Solids), 'valid', coupon.isValid(), 'volume %.2f' % coupon.Volume)
    export_stl(coupon, os.path.join(mech, 'rev8.3_xt60fit_coupon.stl'))

    plug = plug_solid()
    if os.environ.get('XT60FIT_PLUG_STEP'):
        plug.exportStep(os.environ['XT60FIT_PLUG_STEP'])
    b = plug.BoundBox
    print('plug bbox X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f' % (b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax))
    cb = cut.BoundBox
    print('cavity bbox X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f' % (cb.XMin, cb.XMax, cb.YMin, cb.YMax, cb.ZMin, cb.ZMax))


if __name__ == '__main__':
    main()
