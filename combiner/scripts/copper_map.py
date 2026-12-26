#!/usr/bin/env python3
"""Raster copper map: filled zones + tracks + pads, coloured by net. Usage: copper_map.py board out_prefix [scale_px_per_mm]"""
import sys, pcbnew
from PIL import Image, ImageDraw
board, out = sys.argv[1], sys.argv[2]
S = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0
b = pcbnew.LoadBoard(board)
W, H = int(92 * S), int(81 * S)
palette = {}
base = [(220,40,40),(40,120,230),(30,170,60),(240,150,20),(160,60,200),(0,170,170),(200,200,40),(230,80,160),(120,80,40),(80,80,80)]
def col(n):
    if n == "GND": return (150,150,150)
    if n not in palette: palette[n] = base[len(palette) % len(base)]
    return palette[n]
def P(x, y): return ((x + 1) * S, (y + 1) * S)
for layer, nm in ((pcbnew.F_Cu, "F"), (pcbnew.B_Cu, "B")):
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for z in b.Zones():
        if not z.IsOnLayer(layer) or z.GetIsRuleArea(): continue
        ps = z.GetFilledPolysList(layer)
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            pts = [P(pcbnew.ToMM(o.CPoint(k).x), pcbnew.ToMM(o.CPoint(k).y)) for k in range(o.PointCount())]
            if len(pts) > 2: d.polygon(pts, fill=col(z.GetNetname()))
            for h in range(ps.HoleCount(i)):
                hh = ps.Hole(i, h)
                hp = [P(pcbnew.ToMM(hh.CPoint(k).x), pcbnew.ToMM(hh.CPoint(k).y)) for k in range(hh.PointCount())]
                if len(hp) > 2: d.polygon(hp, fill=(255, 255, 255))
    for t in b.GetTracks():
        if type(t).__name__ == "PCB_VIA":
            p = t.GetPosition(); r = pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)) / 2
            x, y = pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)
            d.ellipse([P(x - r, y - r), P(x + r, y + r)], fill=col(t.GetNetname()), outline=(0, 0, 0))
        elif t.GetLayer() == layer:
            s, e = t.GetStart(), t.GetEnd()
            d.line([P(pcbnew.ToMM(s.x), pcbnew.ToMM(s.y)), P(pcbnew.ToMM(e.x), pcbnew.ToMM(e.y))], fill=col(t.GetNetname()), width=max(1, int(pcbnew.ToMM(t.GetWidth()) * S)))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if not p.IsOnLayer(layer) and not p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH): continue
            bb = p.GetBoundingBox()
            box = [P(pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop())), P(pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))]
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                d.ellipse(box, fill=(255, 255, 255), outline=(0, 0, 0)); continue
            c = col(p.GetNetname())
            if p.GetShape() in (pcbnew.PAD_SHAPE_CIRCLE, pcbnew.PAD_SHAPE_OVAL) or p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                d.ellipse(box, fill=c)
            else:
                d.rectangle(box, fill=c)
            if p.GetDrillSize().x > 0:
                px, py = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
                rx, ry = pcbnew.ToMM(p.GetDrillSize().x) / 2, pcbnew.ToMM(p.GetDrillSize().y) / 2
                d.ellipse([P(px - rx, py - ry), P(px + rx, py + ry)], fill=(255, 255, 255))
    # grid every 5 mm
    for g in range(0, 91, 5):
        d.line([P(g, 0), P(g, 79)], fill=(200, 200, 255))
        d.text(P(g, -0.9), str(g), fill=(0, 0, 0))
    for g in range(0, 80, 5):
        d.line([P(0, g), P(90, g)], fill=(200, 200, 255))
        d.text(P(-0.9, g), str(g), fill=(0, 0, 0))
    for fp in b.GetFootprints():
        p = fp.GetPosition()
        d.text(P(pcbnew.ToMM(p.x) + 0.2, pcbnew.ToMM(p.y) + 0.2), fp.GetReference(), fill=(0, 0, 0))
    im.save(f"{out}_{nm}.png")
print(palette)
