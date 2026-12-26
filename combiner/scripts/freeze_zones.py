#!/usr/bin/env python3
"""Replace each non-GND zone outline by its filled polygons (filled while the original tracks
are still present), so later track removal + refill cannot let other nets' zones grow into the
freed corridors. KiCad 9 saves only one outline contour per zone, so each extra filled polygon
becomes its own zone.
Usage: freeze_zones.py board"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())

def copy_poly(filled, k, o):
    src = filled.Outline(k)
    idx = o.NewOutline()
    for j in range(src.PointCount()):
        o.Append(src.CPoint(j).x, src.CPoint(j).y, idx)
    for h in range(filled.HoleCount(k)):
        hh = filled.Hole(k, h)
        hi = o.NewHole(idx)
        for j in range(hh.PointCount()):
            o.Append(hh.CPoint(j).x, hh.CPoint(j).y, idx, hi)

n = 0
extra = []
for z in list(b.Zones()):
    if z.GetNetname() == "GND" or z.GetIsRuleArea():
        continue
    layer = z.GetLayer()
    filled = z.GetFilledPolysList(layer)
    cnt = filled.OutlineCount()
    o = z.Outline()
    o.RemoveAllContours()
    if cnt == 0:
        b.Remove(z)
        continue
    copy_poly(filled, 0, o)
    for k in range(1, cnt):
        nz = z.Duplicate()
        no = nz.Outline()
        no.RemoveAllContours()
        copy_poly(filled, k, no)
        extra.append(nz)
    n += 1
for nz in extra:
    b.Add(nz)
print("frozen", n, "extra zones", len(extra))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(sys.argv[1])
