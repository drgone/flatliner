#!/usr/bin/env python3
"""Copper cross-section widths for power nets, both layers.
Rasterises zones + pads + tracks + vias per net per layer, then scans rows (horizontal cut,
reports vertical extent of copper) and columns (vertical cut, reports horizontal extent).
Prints every copper run of the net on the cut, as (start_mm, width_mm).
Usage: zone_width.py board NET rows_csv [cols_csv]
"""
import sys, pcbnew
from PIL import Image, ImageDraw
import numpy as np
b = pcbnew.LoadBoard(sys.argv[1])
net = sys.argv[2]
step = 0.02
W, H = int(91 / step), int(80 / step)
def P(x, y): return (x / step, y / step)
def raster(layer):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for z in b.Zones():
        if z.GetNetname() != net or not z.IsOnLayer(layer) or z.GetIsRuleArea(): continue
        ps = z.GetFilledPolysList(layer)
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            d.polygon([P(pcbnew.ToMM(o.CPoint(k).x), pcbnew.ToMM(o.CPoint(k).y)) for k in range(o.PointCount())], fill=1)
            for h in range(ps.HoleCount(i)):
                hh = ps.Hole(i, h)
                d.polygon([P(pcbnew.ToMM(hh.CPoint(k).x), pcbnew.ToMM(hh.CPoint(k).y)) for k in range(hh.PointCount())], fill=0)
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == net and (p.IsOnLayer(layer) or p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH):
                ps = p.GetEffectivePolygon(layer, pcbnew.ERROR_INSIDE)
                for i in range(ps.OutlineCount()):
                    o = ps.Outline(i)
                    d.polygon([P(pcbnew.ToMM(o.CPoint(k).x), pcbnew.ToMM(o.CPoint(k).y)) for k in range(o.PointCount())], fill=1)
    for t in b.GetTracks():
        if t.GetNetname() != net: continue
        if type(t).__name__ == 'PCB_VIA':
            p = t.GetPosition(); r = pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)) / 2
            x, y = pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)
            d.ellipse([P(x - r, y - r), P(x + r, y + r)], fill=1)
        elif t.GetLayer() == layer:
            s, e = t.GetStart(), t.GetEnd(); w = pcbnew.ToMM(t.GetWidth())
            d.line([P(pcbnew.ToMM(s.x), pcbnew.ToMM(s.y)), P(pcbnew.ToMM(e.x), pcbnew.ToMM(e.y))], fill=1, width=int(round(w / step)))
            for q in (s, e):
                x, y = pcbnew.ToMM(q.x), pcbnew.ToMM(q.y)
                d.ellipse([P(x - w / 2, y - w / 2), P(x + w / 2, y + w / 2)], fill=1)
    return np.array(im) > 0
def runs(line):
    xs = np.nonzero(line)[0]; out = []
    if len(xs) == 0: return out
    st = prev = xs[0]
    for x in xs[1:]:
        if x != prev + 1: out.append((round(st * step, 2), round((prev - st + 1) * step, 2))); st = x
        prev = x
    out.append((round(st * step, 2), round((prev - st + 1) * step, 2)))
    return out
M = {'F': raster(pcbnew.F_Cu), 'B': raster(pcbnew.B_Cu)}
for y in [float(v) for v in sys.argv[3].split(',') if v]:
    print(net, 'row y=%g' % y, ' | '.join(L + ':' + str(runs(M[L][int(y / step)])) for L in 'FB'))
if len(sys.argv) > 4:
    for x in [float(v) for v in sys.argv[4].split(',') if v]:
        print(net, 'col x=%g' % x, ' | '.join(L + ':' + str(runs(M[L][:, int(x / step)])) for L in 'FB'))
