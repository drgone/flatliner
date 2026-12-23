#!/usr/bin/env python3
"""Transform Flatliner Rev 8.3 PCB into Rev 8.4:
1. Nudge ROV1A/ROV1B up 0.50 mm (Y=115.30 -> 114.80) so J3 1x4 has clean courtyard clearance top & bottom.
2. Expand J3 (DNP) from 1x3 to 1x4 (1=SENSE, 2=ON/OFF, 3=INH, 4=GND) at (121.60, 117.40).
3. Add Q6 (2N7002 SOT-23) at (114.20, 139.45) rot=0 and R19 (22k 0603) at (110.60, 139.40) rot=0.
4. Route /INH from J3.3 to Q6.1 + R19.2, and /ONB from Q6.3 to existing /ONB bus.
5. Update F.SilkS (J3 1x4 labels, all >=0.80 mm height & zero overlap) and B.SilkS (REV 8.4, drop FORK:, add J3.3 INH).
6. Enforce all Rev 8.3/8.4 DFM rules (0.60/0.30 vias, >=0.15 mm silk strokes, zone refill).
"""
import sys, pcbnew

SRC = sys.argv[1] if len(sys.argv) > 1 else "/tmp/flatliner_rev83_backup.kicad_pcb"
DST = sys.argv[2] if len(sys.argv) > 2 else "/workspace/flatliner2-clean/hardware/flatliner.kicad_pcb"

MM = pcbnew.FromMM
PT = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))

b = pcbnew.LoadBoard(SRC)

# 1. Ensure /INH net exists
net_inh = b.FindNet("/INH")
if net_inh is None:
    net_inh = pcbnew.NETINFO_ITEM(b, "/INH")
    b.Add(net_inh)

def get_net(name):
    n = b.FindNet(name)
    assert n is not None, f"Net {name} not found"
    return n

# 1b. Nudge ROV1A & ROV1B up 0.50 mm (Y=115.30 -> 114.80) and update their 3 connected segments
for ref in ("ROV1A", "ROV1B"):
    fp = b.FindFootprintByReference(ref)
    fp.Move(pcbnew.VECTOR2I(0, MM(-0.50)))

for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        continue
    net = t.GetNetname()
    s, e = t.GetStart(), t.GetEnd()
    x1, y1, x2, y2 = s.x / 1e6, s.y / 1e6, e.x / 1e6, e.y / 1e6
    if net == "Net-(ROV1A-Pad2)" and abs(y1 - 115.30) < 0.05 and abs(y2 - 115.30) < 0.05:
        t.SetStart(PT(x1, 114.80)); t.SetEnd(PT(x2, 114.80))
    elif net == "Net-(ROV1B-Pad2)" and abs(y1 - 115.30) < 0.05:
        t.SetStart(PT(x1, 114.80))
    elif net == "Net-(ROV1B-Pad2)" and abs(y2 - 115.30) < 0.05:
        t.SetEnd(PT(x2, 114.80))
    elif net == "/VIN" and t.GetLayerName() == "F.Cu":
        if abs(y1 - 115.30) < 0.05 and abs(y2 - 115.30) < 0.05 and 121.0 < x1 < 122.2:
            t.SetStart(PT(x1, 114.80)); t.SetEnd(PT(x2, 114.80))
        elif abs(x1 - 121.80) < 0.05 and abs(x2 - 121.80) < 0.05:
            if abs(y1 - 115.30) < 0.05:
                t.SetStart(PT(x1, 114.80))
            if abs(y2 - 115.30) < 0.05:
                t.SetEnd(PT(x2, 114.80))

# 2. Replace J3 (1x3 -> 1x4) at (121.60, 117.40)
old_j3 = b.FindFootprintByReference("J3")
assert old_j3 is not None, "J3 not found"
b.Remove(old_j3)

j3 = pcbnew.FootprintLoad("/usr/share/kicad/footprints/Connector_PinHeader_2.54mm.pretty", "PinHeader_1x04_P2.54mm_Vertical")
j3.SetFPID(pcbnew.LIB_ID("Connector_PinHeader_2.54mm", "PinHeader_1x04_P2.54mm_Vertical"))
j3.SetReference("J3")
j3.SetValue("DNP 1x4")
j3.SetPosition(PT(121.60, 117.40))
j3.SetOrientationDegrees(0)
j3.Reference().SetVisible(False)
j3.Value().SetVisible(False)
j3.SetDNP(True)
j3.SetExcludedFromBOM(True)
j3.SetExcludedFromPosFiles(True)
for pad in j3.Pads():
    num = pad.GetNumber()
    pad.SetNet(get_net({"1": "/VOUT_TEL", "2": "/ON", "3": "/INH", "4": "GND"}[num]))
for g in j3.GraphicalItems():
    if "Silk" in g.GetLayerName() and g.GetClass() == "PCB_SHAPE" and g.GetWidth() < MM(0.15):
        g.SetWidth(MM(0.15))
b.Add(j3)

# 3. Add Q6 (2N7002 SOT-23) at (114.20, 139.45) rot=0
old_q6 = b.FindFootprintByReference("Q6")
if old_q6 is not None:
    b.Remove(old_q6)
q6 = pcbnew.FootprintLoad("/usr/share/kicad/footprints/Package_TO_SOT_SMD.pretty", "SOT-23")
q6.SetFPID(pcbnew.LIB_ID("Package_TO_SOT_SMD", "SOT-23"))
q6.SetReference("Q6")
q6.SetValue("2N7002")
q6.SetPosition(PT(114.20, 139.45))
q6.SetOrientationDegrees(0)
q6.Reference().SetVisible(False)
q6.Value().SetVisible(False)
for pad in q6.Pads():
    num = pad.GetNumber()
    pad.SetNet(get_net({"1": "/INH", "2": "GND", "3": "/ONB"}[num]))
for g in q6.GraphicalItems():
    if "Silk" in g.GetLayerName() and g.GetClass() == "PCB_SHAPE" and g.GetWidth() < MM(0.15):
        g.SetWidth(MM(0.15))
b.Add(q6)

# 4. Add R19 (22k 0603) at (110.60, 139.40) rot=0
old_r19 = b.FindFootprintByReference("R19")
if old_r19 is not None:
    b.Remove(old_r19)
r19 = pcbnew.FootprintLoad("/usr/share/kicad/footprints/Resistor_SMD.pretty", "R_0603_1608Metric")
r19.SetFPID(pcbnew.LIB_ID("Resistor_SMD", "R_0603_1608Metric"))
r19.SetReference("R19")
r19.SetValue("22k")
r19.SetPosition(PT(110.60, 139.40))
r19.SetOrientationDegrees(180)
r19.Reference().SetVisible(False)
r19.Value().SetVisible(False)
for pad in r19.Pads():
    num = pad.GetNumber()
    pad.SetNet(get_net({"1": "/INH", "2": "GND"}[num]))
for g in r19.GraphicalItems():
    if "Silk" in g.GetLayerName() and g.GetClass() == "PCB_SHAPE" and g.GetWidth() < MM(0.15):
        g.SetWidth(MM(0.15))
b.Add(r19)

# 5. Remove obsolete J3 pin 1 & pin 2 stubs/vias
to_remove = []
for t in b.GetTracks():
    net = t.GetNetname()
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition()
        x, y = p.x / 1e6, p.y / 1e6
        if (net == "/VOUT_TEL" and abs(x - 121.60) < 0.05 and abs(y - 118.20) < 0.05) or \
           (net == "/ON" and abs(x - 120.25) < 0.05 and abs(y - 122.54) < 0.05):
            to_remove.append(t)
    else:
        s, e = t.GetStart(), t.GetEnd()
        x1, y1, x2, y2 = s.x / 1e6, s.y / 1e6, e.x / 1e6, e.y / 1e6
        if net == "/VOUT_TEL" and (
            (t.GetLayerName() == "F.Cu" and abs(x1 - 121.60) < 0.05 and abs(x2 - 121.60) < 0.05) or
            (t.GetLayerName() == "B.Cu" and abs(y1 - 118.20) < 0.05 and abs(y2 - 118.20) < 0.05)
        ):
            to_remove.append(t)
        if net == "/ON" and t.GetLayerName() == "F.Cu" and abs(y1 - 122.54) < 0.05 and abs(y2 - 122.54) < 0.05:
            to_remove.append(t)
for t in to_remove:
    b.Remove(t)

def add_track(pts, width_mm, layer_name, net_name):
    layer = b.GetLayerID(layer_name)
    net = get_net(net_name)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        tr = pcbnew.PCB_TRACK(b)
        tr.SetStart(PT(x1, y1))
        tr.SetEnd(PT(x2, y2))
        tr.SetWidth(MM(width_mm))
        tr.SetLayer(layer)
        tr.SetNet(net)
        b.Add(tr)

def add_via(x, y, net_name, d_mm=0.60, drill_mm=0.30):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(PT(x, y))
    v.SetWidth(pcbnew.F_Cu, MM(d_mm))
    v.SetDrill(MM(drill_mm))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetNet(get_net(net_name))
    b.Add(v)

# Reconnect /VOUT_TEL directly to J3.1 (121.60, 117.40) on B.Cu
add_track([(118.90, 118.20), (118.90, 117.40), (121.60, 117.40)], 0.25, "B.Cu", "/VOUT_TEL")

# Reconnect /ON directly to J3.2 (121.60, 119.94) on B.Cu
add_track([(120.25, 122.54), (120.25, 119.94), (121.60, 119.94)], 0.25, "B.Cu", "/ON")

# Route /INH from J3.3 (121.60, 122.48) on B.Cu -> via (112.60, 137.00) -> F.Cu to Q6.1 & R19.2
add_track([
    (121.60, 122.48),
    (123.10, 123.40),
    (123.10, 136.60),
    (112.60, 136.60),
    (112.60, 137.00),
], 0.25, "B.Cu", "/INH")
add_via(112.60, 137.00, "/INH")
q6_p1 = (113.26, 138.50)
r19_p2 = (111.42, 139.40)
add_track([(112.60, 137.00), (112.60, 138.50), q6_p1], 0.25, "F.Cu", "/INH")
add_track([(112.60, 138.50), (112.10, 138.90), (112.10, 139.40), r19_p2], 0.25, "F.Cu", "/INH")

# Route /ONB from Q6.3 (115.14, 139.45) -> via (115.14, 138.10) -> B.Cu to existing /ONB at (124.20, 138.10)
q6_p3 = (115.14, 139.45)
add_track([q6_p3, (115.14, 138.10)], 0.25, "F.Cu", "/ONB")
add_via(115.14, 138.10, "/ONB")
add_track([(115.14, 138.10), (124.20, 138.10)], 0.25, "B.Cu", "/ONB")

# 6. Update F.SilkS & B.SilkS text
to_del_txt = []
for d in b.GetDrawings():
    if d.GetClass() == "PCB_TEXT":
        txt = d.GetText()
        lay = d.GetLayerName()
        if lay == "F.Silkscreen" and txt in ("SENSE", "ON/OFF", "GND") and d.GetPosition().x < MM(130):
            to_del_txt.append(d)
        elif lay == "B.Silkscreen":
            if txt == "REV 8.3":
                d.SetText("REV 8.4")
            elif "FORK:" in txt:
                d.SetText("CERN-OHL-S v2")
                d.SetPosition(PT(137.00, 134.80))
            elif txt.startswith("SRC:"):
                d.SetPosition(PT(137.00, 137.00))
            elif txt.startswith("J3.1 SENSE"):
                d.SetPosition(PT(137.00, 127.60))
            elif txt.startswith("J3.2 ON/OFF"):
                d.SetPosition(PT(137.00, 130.00))
for d in to_del_txt:
    b.Remove(d)

def add_silk(txt, x, y, size=0.80, layer="F.SilkS", rot=0.0):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(txt)
    t.SetPosition(PT(x, y))
    t.SetLayer(b.GetLayerID(layer))
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(0.15))
    t.SetTextAngleDegrees(rot)
    if layer == "B.SilkS":
        t.SetMirrored(True)
    b.Add(t)

# F.SilkS J3 1x4 pin labels (all size=0.80, thickness=0.15, zero overlap):
# Pin 1 (121.60, 117.40) SENSE  -> right of Pin 1 in open gap below ROV1A/ROV1B
# Pin 2 (121.60, 119.94) ON/OFF -> left of Pin 2
# Pin 3 (121.60, 122.48) INH    -> right/left clear of pads
# Pin 4 (121.60, 125.02) GND    -> left of Pin 4
add_silk("SENSE",  124.70, 116.50, 0.80, "F.SilkS", 0.0)
add_silk("ON/OFF", 119.35, 120.35, 0.80, "F.SilkS", 90.0)
add_silk("INH",    119.35, 124.45, 0.80, "F.SilkS", 90.0)
add_silk("GND",    119.35, 127.35, 0.80, "F.SilkS", 90.0)

# B.SilkS J3.3 INH legend line
add_silk("J3.3 INH: 3.3-12V=OFF, OPEN/GND=ON", 137.00, 132.40, 0.80, "B.SilkS", 0.0)

# Preserve Rev 8.3/8.4 project design settings (0.30 mm edge clearance, 0.15 mm silk clearance)
ds = b.GetDesignSettings()
ds.m_CopperEdgeClearance = MM(0.30)
ds.m_SilkClearance = MM(0.15)

# Refill copper zones
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(DST)
print(f"Saved Rev 8.4 PCB to {DST} (removed {len(to_remove)} old tracks/vias)")
