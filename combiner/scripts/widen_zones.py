#!/usr/bin/env python3
"""Grow copper zones for power nets from existing copper.
Usage: widen_zones.py board NET[,NET..] grow_mm [clearance_mm] [priority]
Zone outline = existing net copper (tracks/pads/vias) buffered by grow_mm, clipped to
(board inset by edge clearance) minus (other-net copper buffered by clearance).
Existing tracks stay; the zone adds copper around them. Filler enforces clearances."""
import sys, pcbnew
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

board_path = sys.argv[1]
nets = sys.argv[2].split(",")
grow = float(sys.argv[3])
clr = float(sys.argv[4]) if len(sys.argv) > 4 else 0.2
prio = int(sys.argv[5]) if len(sys.argv) > 5 else 1
EDGE = 0.55
b = pcbnew.LoadBoard(board_path)
mm = pcbnew.ToMM

def poly_of(ps, i=None):
    outs = []
    rng = range(ps.OutlineCount()) if i is None else [i]
    for k in rng:
        o = ps.Outline(k)
        ext = [(mm(o.CPoint(j).x), mm(o.CPoint(j).y)) for j in range(o.PointCount())]
        holes = []
        for h in range(ps.HoleCount(k)):
            hh = ps.Hole(k, h)
            holes.append([(mm(hh.CPoint(j).x), mm(hh.CPoint(j).y)) for j in range(hh.PointCount())])
        if len(ext) >= 3:
            outs.append(Polygon(ext, holes).buffer(0))
    return unary_union(outs) if outs else Polygon()

def shape_poly(item, layer):
    ps = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(ps, layer, 0, 5000, pcbnew.ERROR_INSIDE)
    return poly_of(ps)

outline = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(outline)
board = poly_of(outline).buffer(-EDGE)

layers = [pcbnew.F_Cu, pcbnew.B_Cu]
for layer in layers:
    own_by = {}
    other_by = {}
    items = list(b.GetTracks())
    for fp in b.GetFootprints():
        items += list(fp.Pads())
    for it in items:
        if not it.IsOnLayer(layer):
            continue
        n = it.GetNetname()
        g = shape_poly(it, layer)
        if n in nets:
            own_by.setdefault(n, []).append(g)
        else:
            other_by.setdefault(n, []).append(g)
    for z in b.Zones():
        if z.GetIsRuleArea() or not z.IsOnLayer(layer):
            continue
        if z.GetNetname() in nets:
            continue
        if z.GetNetname() == "GND" and "--push-gnd" in sys.argv:
            continue  # GND pour retreats from higher-priority power zones
        other_by.setdefault(z.GetNetname(), []).append(poly_of(z.GetFilledPolysList(layer)))
    others = unary_union([g for gs in other_by.values() for g in gs]) if other_by else Polygon()
    allowed = board.difference(others.buffer(clr + 0.01))
    for n in nets:
        if n not in own_by:
            continue
        own = unary_union(own_by[n])
        region = own.buffer(grow, join_style=2).intersection(allowed).union(own.intersection(board))
        # keep only pieces touching existing net copper
        pieces = [region] if region.geom_type == "Polygon" else list(region.geoms)
        keep = [p for p in pieces if p.intersects(own) and p.area > 0.05]
        for p in keep:
            p = p.simplify(0.01)
            z = pcbnew.ZONE(b)
            z.SetLayer(layer)
            z.SetNet(b.FindNet(n))
            z.SetAssignedPriority(prio)
            z.SetLocalClearance(pcbnew.FromMM(clr))
            z.SetMinThickness(pcbnew.FromMM(0.25))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
            o = z.Outline()
            idx = o.NewOutline()
            for x, y in list(p.exterior.coords)[:-1]:
                o.Append(pcbnew.FromMM(x), pcbnew.FromMM(y), idx)
            for ring in p.interiors:
                hi = o.NewHole(idx)
                for x, y in list(ring.coords)[:-1]:
                    o.Append(pcbnew.FromMM(x), pcbnew.FromMM(y), idx, hi)
            b.Add(z)
        print(b.GetLayerName(layer), n, "pieces", len(keep), "area", round(sum(p.area for p in keep), 1))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(board_path)
