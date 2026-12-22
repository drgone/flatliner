#!/usr/bin/env python3
"""Emboss top-side traces and pads on the Rev 8.3 print dummy STL (no label text).

Usage (from the repo root):
    python3 scripts/emboss_stl.py [--height 0.30]

Reads hardware/flatliner.kicad_pcb and the plain dummy
mechanical/rev8.3_assembled_dummy_plain.stl (written by make_assembled_3d.py),
and writes mechanical/rev8.3_assembled_dummy.stl with the top-side copper
(tracks, vias, pads; not the ground/power pours) raised by 0.30 mm.
Silkscreen labels are not embossed and no copper is cut for them.
Model only: the PCB copper and silkscreen are not changed.

Print settings assumed: 0.4 mm nozzle. Raised lines are widened on the model to
about 0.45 mm where neighbours allow, keeping about 0.40 mm gaps.
The underside stays flat.
"""
import os
import sys
import pcbnew
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely.affinity import scale, translate

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(ROOT, 'hardware', 'flatliner.kicad_pcb')
PLAIN = os.path.join(ROOT, 'mechanical', 'rev8.3_assembled_dummy_plain.stl')
OUT = os.path.join(ROOT, 'mechanical', 'rev8.3_assembled_dummy.stl')

MINW = 0.45
MINGAP = 0.40
MINKEEP = 0.30
TEXT_STROKE = 0.42
TEXT_MIN_STROKE = 0.30
HOLE_CLEAR = 0.30
LABEL_GAP = 0.40
EDGE_CLEAR = 0.30
HEIGHT = 0.30
BOARD_T = 1.60


def sps_to_shapely(ps):
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.COutline(i)
        ext = [(o.CPoint(j).x / 1e6, o.CPoint(j).y / 1e6) for j in range(o.PointCount())]
        holes = []
        for h in range(ps.HoleCount(i)):
            hh = ps.CHole(i, h)
            holes.append([(hh.CPoint(j).x / 1e6, hh.CPoint(j).y / 1e6) for j in range(hh.PointCount())])
        if len(ext) >= 3:
            out.append(Polygon(ext, holes).buffer(0))
    return out


def item_poly(it, layer):
    ps = pcbnew.SHAPE_POLY_SET()
    it.TransformShapeToPolygon(ps, layer, 0, 3000, pcbnew.ERROR_INSIDE)
    return unary_union(sps_to_shapely(ps))


def glyphs(t):
    ps = pcbnew.SHAPE_POLY_SET()
    t.TransformTextToPolySet(ps, 0, 3000, pcbnew.ERROR_INSIDE)
    return unary_union(sps_to_shapely(ps))


def hole_shapes(b):
    # Use the oriented hole outline so rotated oblong slots (H1-H4, J1) keep their true direction.
    holes = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            d = p.GetDrillSize()
            if d.x <= 0:
                continue
            hs = p.GetEffectiveHoleShape()
            ps = pcbnew.SHAPE_POLY_SET()
            hs.TransformToPolygon(ps, 3000, pcbnew.ERROR_INSIDE)
            holes += sps_to_shapely(ps)
    return unary_union(holes)


def build(pcb=PCB):
    b = pcbnew.LoadBoard(pcb)
    F, S = pcbnew.F_Cu, pcbnew.F_SilkS
    ps = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ps)
    outline = unary_union(sps_to_shapely(ps))
    items = []
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_VIA':
            items.append(dict(kind='via', net=t.GetNetname(), w=t.GetWidth(F) / 1e6, g=item_poly(t, F)))
        elif t.GetLayer() == F:
            items.append(dict(kind='trk', net=t.GetNetname(), w=t.GetWidth() / 1e6, g=item_poly(t, F)))
    for fp in b.GetFootprints():
        if fp.GetReference() in ('H1', 'H2', 'H3', 'H4'):
            continue
        for p in fp.Pads():
            if p.IsOnLayer(F) and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                items.append(dict(kind='pad', net=p.GetNetname(), w=0, g=item_poly(p, F)))
    items = [it for it in items if not it['g'].is_empty]
    for it in items:
        it['e'] = max(0.0, (MINW - it['w']) / 2) if it['kind'] == 'trk' else 0.0
    for i, a in enumerate(items):
        if a['e'] <= 0:
            continue
        for j, c in enumerate(items):
            if i == j or c['net'] == a['net']:
                continue
            d = a['g'].distance(c['g'])
            if d > 2.0 or d < MINGAP:
                if d < MINGAP:
                    a['e'] = 0.0
                    break
                continue
            allow = (d - MINGAP - c['e']) / 1.0
            if allow < a['e']:
                a['e'] = max(0.0, allow)
    copper = unary_union([it['g'].buffer(it['e'], quad_segs=8) if it['e'] > 1e-6 else it['g'] for it in items])

    holes = hole_shapes(b)
    keepout = unary_union([holes.buffer(HOLE_CLEAR, quad_segs=16),
                           outline.difference(outline.buffer(-EDGE_CLEAR))])
    copper = copper.difference(keepout)

    # No label text on the STL (per later instruction): traces and pads only, no label moats.
    silk = Polygon()
    raised = copper.buffer(0)
    report = []
    return raised, outline, report, copper


def polygons(geom):
    for g in getattr(geom, 'geoms', [geom]):
        if g.geom_type == 'Polygon' and g.area > 1e-6:
            yield g
        elif g.geom_type in ('MultiPolygon', 'GeometryCollection'):
            yield from polygons(g)


def main():
    import numpy as np
    import trimesh
    height = HEIGHT
    if '--height' in sys.argv:
        height = float(sys.argv[sys.argv.index('--height') + 1])
    raised, outline, report, _copper = build()
    minx, miny, maxx, maxy = outline.bounds
    # STL frame: corner at (0,0), KiCad y flipped about the top edge
    prisms = []
    for poly in polygons(raised):
        p = trimesh.creation.extrude_polygon(poly, height + 0.05)
        v = p.vertices.copy()
        x = v[:, 0] - minx
        y = maxy - v[:, 1]  # mirror in y: flips winding
        z = v[:, 2] + BOARD_T - 0.05
        p.vertices = np.column_stack([x, y, z])
        p.fix_normals()  # restore outward normals so the solid is valid
        if p.is_watertight and p.volume > 1e-4:
            prisms.append(p)
    print('prisms', len(prisms))
    base = trimesh.load(PLAIN)
    # manifold3d boolean union keeps one watertight solid (needs: pip install manifold3d)
    import manifold3d as m3

    def to_manifold(tm):
        tm = tm.copy()
        tm.merge_vertices()
        return m3.Manifold(m3.Mesh(vert_properties=np.asarray(tm.vertices, dtype=np.float32),
                                  tri_verts=np.asarray(tm.faces, dtype=np.uint32)))
    mans = [to_manifold(base)] + [to_manifold(p) for p in prisms]
    res = m3.Manifold.batch_boolean(mans, m3.OpType.Add)
    om = res.to_mesh()
    m = trimesh.Trimesh(vertices=np.asarray(om.vert_properties)[:, :3], faces=np.asarray(om.tri_verts), process=True)
    # drop sealed internal void shells left inside the solid (keep the outer body only)
    parts = sorted(m.split(only_watertight=False), key=lambda q: -abs(q.volume))
    inner = [q for q in parts[1:] if q.volume < 0]
    if len(inner) != len(parts) - 1:
        sys.exit('emboss failed: unexpected separate body; %s unchanged' % OUT)
    m = parts[0]
    print('internal void shells removed', len(inner))
    if not (m.is_watertight and m.body_count == 1):
        sys.exit('emboss failed: result not watertight single body; %s unchanged' % OUT)
    m.export(OUT)
    print('watertight', m.is_watertight, 'bodies', m.body_count, 'size', np.round(m.extents, 3))


if __name__ == '__main__':
    main()
