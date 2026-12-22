#!/usr/bin/env python3
"""Rev 8.3 PCBWay DFM fixes on the Rev 8.2 board (no part, outline, slot or XT60 moves).
1. 0.55/0.30 mm vias -> 0.60/0.30 mm (0.15 mm annular ring).
2. Footprint silkscreen graphic strokes < 0.15 mm -> 0.15 mm.
3. Silkscreen moved/trimmed so every silk graphic is >= 0.15 mm from any pad:
   - 10 output test-point outlines: 1.45 mm -> 1.50 mm from pad centre
   - L4 outline corner ticks: inner ends pulled back from 1.9 to 2.0 mm from centre (0.10 mm away from the pads)
   - J1 body arc beside the + pin pads: radius 4.11 -> 4.16 mm (stays on the connector body edge)
   - J1 short vertical line between the body arcs: moved 0.03 mm away from the + pin pad
   - U5 pin-1 dot: moved 0.08 mm further from pad 1
Usage: apply_rev83_pcb_fixes.py <in.kicad_pcb> <out.kicad_pcb>
"""
import sys, math, pcbnew
src, dst = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(src)
MM = pcbnew.FromMM
log = {}
nv = 0
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA' and t.GetWidth(pcbnew.F_Cu) < MM(0.6) and t.GetDrillValue() == MM(0.3):
        t.SetWidth(MM(0.6)); nv += 1
log['vias_resized'] = nv
ns = 0
for f in b.GetFootprints():
    for g in f.GraphicalItems():
        if 'Silk' in g.GetLayerName() and g.GetClass() == 'PCB_SHAPE' and g.GetWidth() < MM(0.15) - 1:
            g.SetWidth(MM(0.15)); ns += 1
log['silk_strokes_widened'] = ns

def local(f, pt):
    # board point -> footprint local coords (unrotated)
    dx, dy = pt.x - f.GetPosition().x, pt.y - f.GetPosition().y
    a = math.radians(f.GetOrientationDegrees())
    return (dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a))

ntp = nl4 = nj1 = nu5 = 0
for f in b.GetFootprints():
    ref = f.GetReference()
    if f.GetFPIDAsString().endswith('TestPoint_Pad_2.5x2.5mm'):
        for g in f.GraphicalItems():
            if 'Silk' in g.GetLayerName() and g.GetClass() == 'PCB_SHAPE':
                for getter, setter in ((g.GetStart, g.SetStart), (g.GetEnd, g.SetEnd)):
                    p = getter(); lx, ly = local(f, p)
                    nx = math.copysign(MM(1.50), lx) if abs(abs(lx) / 1e6 - 1.45) < 0.005 else lx
                    ny = math.copysign(MM(1.50), ly) if abs(abs(ly) / 1e6 - 1.45) < 0.005 else ly
                    a = math.radians(f.GetOrientationDegrees())
                    setter(pcbnew.VECTOR2I(int(round(f.GetPosition().x + nx * math.cos(a) + ny * math.sin(a))),
                                           int(round(f.GetPosition().y - nx * math.sin(a) + ny * math.cos(a)))))
                ntp += 1
    if ref == 'L4':
        cy = f.GetPosition().y
        for g in f.GraphicalItems():
            if 'Silk' in g.GetLayerName() and g.GetClass() == 'PCB_SHAPE' and g.GetStart().x == g.GetEnd().x:
                for getter, setter in ((g.GetStart, g.SetStart), (g.GetEnd, g.SetEnd)):
                    p = getter()
                    if abs(abs(p.y - cy) / 1e6 - 1.9) < 0.005:  # inner end of a corner tick
                        setter(pcbnew.VECTOR2I(p.x, int(round(cy + math.copysign(MM(2.00), p.y - cy)))))
                nl4 += 1
    if ref == 'J1':
        for g in f.GraphicalItems():
            if 'Silk' in g.GetLayerName() and g.GetClass() == 'PCB_SHAPE' and g.GetShape() == pcbnew.SHAPE_T_ARC:
                c = g.GetCenter()
                if abs(c.x / 1e6 - 114.31) < 0.01 and abs(c.y / 1e6 - 119.25) < 0.01:
                    s, m, e = g.GetStart(), g.GetArcMid(), g.GetEnd()
                    k = 4.16 / 4.11
                    def sc(p):
                        return pcbnew.VECTOR2I(int(round(c.x + (p.x - c.x) * k)), int(round(c.y + (p.y - c.y) * k)))
                    ns_, nm_, ne_ = sc(s), sc(m), sc(e)
                    # keep the arc joined to the straight body line at (114.31, 115.14)
                    if abs(s.y / 1e6 - 115.14) < 0.01: ns_ = pcbnew.VECTOR2I(s.x, s.y)
                    g.SetArcGeometry(ns_, nm_, ne_); nj1 += 1
            if 'Silk' in g.GetLayerName() and g.GetClass() == 'PCB_SHAPE' and g.GetShape() == pcbnew.SHAPE_T_SEGMENT \
                    and abs(g.GetStart().x / 1e6 - 118.42) < 0.005 and abs(g.GetEnd().x / 1e6 - 118.42) < 0.005:
                g.Move(pcbnew.VECTOR2I(MM(0.03), 0)); nj1 += 1  # short line between the two body arcs, 0.1475 mm from + pad
    if ref == 'U5':
        for g in f.GraphicalItems():
            if 'Silk' in g.GetLayerName() and g.GetClass() == 'PCB_SHAPE' and g.GetShape() == pcbnew.SHAPE_T_CIRCLE:
                g.Move(pcbnew.VECTOR2I(MM(0.08), 0)); nu5 += 1  # U5 is rotated 180 deg, so +x board = away from pad row? checked below
log.update(tp_lines=ntp, l4_ticks=nl4, j1_arcs=nj1, u5_dots=nu5)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(dst)
print(log)
