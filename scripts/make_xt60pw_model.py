#!/usr/bin/env python3
"""Build a simplified 3D body of the Amass XT60PW-M right-angle PCB connector for J1.

Run with FreeCAD's Python:  freecadcmd scripts/make_xt60pw_model.py
Output: mechanical/models/generated/AMASS_XT60PW-M_Horizontal_simplified.step

Why: KiCad's official 3D library has no XT60PW-M horizontal model (the footprint's
reference ${KICAD9_3DMODEL_DIR}/Connector_AMASS.3dshapes/AMASS_XT60PW-M_1x02_P7.20mm_Horizontal.step
does not exist upstream), and the LCSC/EasyEDA model named CONN-TH_XT60PW-M (C98732) is a
vertical-mount body, so it cannot stand in for the right-angle part.

Dimensions from the Amass datasheets (XT60PW-M30.G.Y.T spec 2025v0 and XT60PW-M V1.2):
  length 18.20 mm (mating axis), width 15.50 mm, height 8.40 mm above the PCB.
Placement in the J1 footprint (ltc4368:AMASS_XT60PW-M_XT30PW-M_Combo_Horizontal), footprint
coordinates: pad 1 (-) at (0, 0), pad 2 (+) at (7.2, 0); F.Fab body outline x -4.15..11.35,
y -16.35 (flat mating face) .. 1.85 (rounded rear), rear corner arcs.
KiCad model coordinates are footprint coordinates with Y mirrored: model (x, y) = footprint (x, -y).
Solder tails and locating pegs are left out (they sit inside or below the board).

Mating face: the open D-shaped XT60 shroud cavity, 14.00 x 6.60 mm, with the two chamfered
corners on the pad 1 (-) end and square corners on the pad 2 (+) end, the same profile as the
XT60-fit print dummy (scripts/make_xt60fit_dummy.py). The profile is the XT60-F nose outline
taken from the KiCad 9 XT60-M/XT60-F models. Two 3.5 mm male bullet pins stand in the cavity,
centred on the contacts. The STEP file carries colours (yellow housing, gold pins).
"""
import os
import re
import FreeCAD
import Part
from FreeCAD import Vector

W_HALF_L = -4.15   # body side near pad 1 (-)
W_HALF_R = 11.35   # body side near pad 2 (+)
Y_MATE = 16.35     # model y of mating face  (footprint y = -16.35)
Y_REAR_FLAT = -1.85 + 4.0  # rear straight sides end where the corner arcs start (footprint y = -2.15)
Y_REAR = -1.85     # model y of rear end (footprint y = 1.85)
H = 8.40

# XT60 shroud cavity (plug-nose coordinates: px along the 14.00 mm width, pad 1 (-) end at -3.40,
# pad 2 (+) end at 10.60; py along the 6.60 mm thickness). Same outline as make_xt60fit_dummy.py.
CAVITY = [(-3.40, -1.199), (-3.40, 1.199), (-0.878, 3.30), (10.60, 3.30),
          (10.60, -3.30), (-0.878, -3.30)]
CAVITY_DEPTH = 8.70    # from the mating face (datasheet: about 8.7 mm)
PIN_D = 3.50           # male bullet pin diameter
PIN_RECESS = 1.40      # pin tip behind the mating face (KiCad XT60-M model: 14.60 vs face 16.00)
PIN_CHAMFER = 0.40

YELLOW = (0.95, 0.78, 0.05)
GOLD = (0.90, 0.72, 0.25)


def outline_face():
    # footprint coords, then mirror Y
    p = lambda x, y: Vector(x, -y, 0)
    # rear corner arcs from footprint F.Fab: arc (-4.15,-2.15) mid (-2.98,-0.68) end (-0.15,1.85)
    #                                   arc (7.35,1.85) mid (10.18,0.68) end (11.35,-2.15)
    e = []
    e.append(Part.makeLine(p(-4.15, -16.35), p(11.35, -16.35)))
    e.append(Part.makeLine(p(11.35, -16.35), p(11.35, -2.15)))
    e.append(Part.Arc(p(11.35, -2.15), p(10.18, 0.68), p(7.35, 1.85)).toShape())
    e.append(Part.makeLine(p(7.35, 1.85), p(-0.15, 1.85)))
    e.append(Part.Arc(p(-0.15, 1.85), p(-2.98, 0.68), p(-4.15, -2.15)).toShape())
    e.append(Part.makeLine(p(-4.15, -2.15), p(-4.15, -16.35)))
    wire = Part.Wire(e)
    return Part.Face(wire)


def cavity_cutter():
    # plug px = footprint x = model x; plug py = height above the body mid-plane
    pts = [Vector(px, Y_MATE + 0.5, H / 2 + py) for px, py in CAVITY]
    wire = Part.makePolygon(pts + [pts[0]])
    return Part.Face(wire).extrude(Vector(0, -(CAVITY_DEPTH + 0.5), 0))


def pin(cx):
    y_back = Y_MATE - CAVITY_DEPTH - 0.2
    y_tip = Y_MATE - PIN_RECESS
    r = PIN_D / 2
    axis = Vector(0, 1, 0)
    body = Part.makeCylinder(r, (y_tip - PIN_CHAMFER) - y_back, Vector(cx, y_back, H / 2), axis)
    tip = Part.makeCone(r, r - PIN_CHAMFER, PIN_CHAMFER, Vector(cx, y_tip - PIN_CHAMFER, H / 2), axis)
    return body.fuse(tip).removeSplitter()


def build():
    body = outline_face().extrude(Vector(0, 0, H))
    # chamfer the top long edges slightly to suggest the moulded housing (cosmetic, <=0.6 mm)
    top_edges = [ed for ed in body.Edges if abs(ed.BoundBox.ZMin - H) < 1e-6 and abs(ed.BoundBox.ZMax - H) < 1e-6
                 and ed.BoundBox.ZLength < 1e-6]
    try:
        body = body.makeChamfer(0.6, top_edges)
    except Exception as ex:
        print('chamfer skipped:', ex)
    body = body.cut(cavity_cutter()).removeSplitter()
    pins = [pin(0.0), pin(7.2)]
    return body, pins


def export_coloured(path, body, pins):
    """Write housing + pins as one STEP assembly with colours (AP214, XCAF).

    freecadcmd has no ViewObject colours, so the XCAF document is built through the
    OpenCASCADE Python bindings bundled with FreeCAD. Product names matter for the
    renders: scripts/render_assembled_3d.py paints every GLB part whose name contains
    'XT60' or 'AMASS' XT yellow, so the housing keeps such a name and the pins are
    named 'bullet_pinN' so they keep their gold colour from the STEP file.
    """
    tmp = path + '.tmp.step'
    Part.makeCompound([body] + pins).exportStep(tmp)
    try:
        from OCC.Core.STEPControl import STEPControl_Reader
        from OCC.Core.TopExp import TopExp_Explorer
        from OCC.Core.TopAbs import TopAbs_SOLID
        from OCC.Core.TopoDS import topods
        from OCC.Core.TDocStd import TDocStd_Document
        from OCC.Core.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorGen
        from OCC.Core.STEPCAFControl import STEPCAFControl_Writer
        from OCC.Core.STEPControl import STEPControl_AsIs
        from OCC.Core.Quantity import Quantity_Color, Quantity_TOC_RGB
        from OCC.Core.Interface import Interface_Static

        rd = STEPControl_Reader()
        rd.ReadFile(tmp)
        rd.TransferRoots()
        ex = TopExp_Explorer(rd.OneShape(), TopAbs_SOLID)
        sols = []
        while ex.More():
            sols.append(topods.Solid(ex.Current()))
            ex.Next()
        assert len(sols) == 3, 'expected housing + 2 pins, got %d solids' % len(sols)
        doc = TDocStd_Document('MDTV-XCAF')
        st = XCAFDoc_DocumentTool.ShapeTool(doc.Main())
        ct = XCAFDoc_DocumentTool.ColorTool(doc.Main())
        for i, so in enumerate(sols):
            lab = st.AddShape(so, False)
            ct.SetColor(lab, Quantity_Color(*(YELLOW if i == 0 else GOLD), Quantity_TOC_RGB), XCAFDoc_ColorGen)
        Interface_Static.SetCVal('write.step.schema', 'AP214IS')
        w = STEPCAFControl_Writer()
        w.SetColorMode(True)
        w.SetNameMode(True)
        w.Transfer(doc, STEPControl_AsIs)
        w.Write(path)
        # name the products in order of appearance (housing first, then the two pins)
        text = open(path).read()
        names = iter(['XT60PW_M_housing', 'bullet_pin1', 'bullet_pin2'])
        text = re.sub(r"PRODUCT\('SOLID','SOLID'", lambda m: "PRODUCT('%s','%s'" % ((n,) * 2 if (n := next(names)) else ('', '')), text)
        open(path, 'w').write(text)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


# freecadcmd runs a script with __name__ set to the file name, not '__main__'
if __name__ in ('__main__', 'make_xt60pw_model'):
    here = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
    root = os.path.dirname(here) if os.path.basename(here) == 'scripts' else os.getcwd()
    out = os.path.join(root, 'mechanical', 'models', 'generated')
    os.makedirs(out, exist_ok=True)
    body, pins = build()
    path = os.path.join(out, 'AMASS_XT60PW-M_Horizontal_simplified.step')
    export_coloured(path, body, pins)
    chk = Part.Shape()
    chk.read(path)
    s = Part.makeCompound([body] + pins)
    b = s.BoundBox
    print('wrote', path, 'solids', len(chk.Solids), 'housing valid', body.isValid(),
          'bbox X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f' % (b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax))
