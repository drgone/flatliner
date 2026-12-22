#!/usr/bin/env python3
"""Check the Rev 8.3 dummy STL against the KiCad board.

Usage: python3 scripts/check_assembled_stl.py mechanical/rev8.3_assembled_dummy.stl hardware/flatliner.kicad_pcb

Reports watertightness, body count, volume, bounding box, flat bottom, and compares the
board outline and every drilled hole (position and size) with the KiCad file.
For the embossed dummy it also compares the top surface with the plain dummy
(--plain mechanical/rev8.3_assembled_dummy_plain.stl): raised height on the board top,
and that nothing outside the raised traces/pads was lowered.
The STL is in mm with the board corner at (0, 0) and the bottom at Z = 0; the KiCad
board occupies X 100..174, Y 105.6..141.4 (74.0 x 35.8 mm), so KiCad (x, y) = STL (x - 100, 141.4 - y).
"""
import sys

import numpy as np
import trimesh

OX = 100.0


def board_top_y(pcb):
    import pcbnew
    b = pcbnew.LoadBoard(pcb)
    bb = b.GetBoardEdgesBoundingBox()
    # Edge.Cuts lines are 0.1 mm wide, so the bounding box extends 0.05 mm past the outline
    return bb.GetBottom() / 1e6 - 0.05


def kicad_holes(pcb):
    import pcbnew
    b = pcbnew.LoadBoard(pcb)
    holes = {}
    for fp in b.GetFootprints():
        for p in fp.Pads():
            d = p.GetDrillSize()
            if d.x > 0:
                k = (round(p.GetPosition().x / 1e6, 3), round(p.GetPosition().y / 1e6, 3))
                holes[k] = (fp.GetReference(), d.x / 1e6, d.y / 1e6)
    bb = b.GetBoardEdgesBoundingBox()
    outline = (bb.GetWidth() / 1e6, bb.GetHeight() / 1e6)
    return holes, outline


def sorted_close(a, b, tol=0.05):
    return all(abs(x - y) < tol for x, y in zip(sorted(a), sorted(b)))


def stl_holes(mesh, z):
    sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    loops = []
    for pts in sec.discrete:
        pts = np.asarray(pts)
        lo, hi = pts.min(axis=0), pts.max(axis=0)
        loops.append(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[0] - lo[0], hi[1] - lo[1]))
    outer = max(loops, key=lambda l: l[2] * l[3])
    return outer, [l for l in loops if l is not outer]


def main():
    stl, pcb = sys.argv[1], sys.argv[2]
    m = trimesh.load(stl)
    print('watertight:', m.is_watertight, ' winding consistent:', m.is_winding_consistent)
    print('bodies:', m.body_count, ' euler:', m.euler_number)
    print('volume: %.1f mm^3' % m.volume)
    b = m.bounds
    print('bbox min %s max %s  size %.3f x %.3f x %.3f mm' % (np.round(b[0], 3).tolist(), np.round(b[1], 3).tolist(), *(b[1] - b[0])))
    n = m.face_normals
    on_bottom = np.all(np.abs(m.triangles[:, :, 2]) < 1e-4, axis=1)
    print('lowest vertex z: %.4f; area of faces lying on Z=0: %.1f mm^2' % (m.vertices[:, 2].min(), m.area_faces[on_bottom].sum()))
    # KiCad Edge.Cuts lines are drawn 0.1 mm wide, so the edge bounding box is 0.05 mm larger on each side

    holes, outline = kicad_holes(pcb)
    OY_TOP = board_top_y(pcb)
    outer, found = stl_holes(m, 0.8)
    print('outline KiCad Edge.Cuts bbox %.2f x %.2f mm (incl. 0.1 mm line width), STL section %.2f x %.2f mm' % (*outline, outer[2], outer[3]))
    print('drilled holes in KiCad: %d, holes in STL section at z=0.8: %d' % (len(holes), len(found)))
    ok = True
    for (kx, ky), (ref, dx, dy) in sorted(holes.items(), key=lambda kv: kv[1][0]):
        sx, sy = kx - OX, OY_TOP - ky
        best = min(found, key=lambda l: (l[0] - sx) ** 2 + (l[1] - sy) ** 2)
        err = ((best[0] - sx) ** 2 + (best[1] - sy) ** 2) ** 0.5
        size_ok = sorted_close((best[2], best[3]), (dx, dy))
        good = err < 0.03 and size_ok
        ok &= good
        print('  %-4s KiCad (%7.2f,%7.2f) drill %.2fx%.2f -> STL (%6.2f,%6.2f) size %.2fx%.2f  offset %.3f  %s'
              % (ref, kx, ky, dx, dy, best[0], best[1], best[2], best[3], err, 'OK' if good else 'MISMATCH'))
    print('all holes match:' , ok)
    if '--plain' in sys.argv:
        plain = trimesh.load(sys.argv[sys.argv.index('--plain') + 1])
        step = 0.05
        xs = np.arange(step / 2, 74.0, step)
        ys = np.arange(step / 2, 35.8, step)
        X, Y = np.meshgrid(xs, ys)

        def top_z(mesh):
            pts = np.column_stack([X.ravel(), Y.ravel(), np.full(X.size, 30.0)])
            loc, ir, _ = mesh.ray.intersects_location(pts, np.tile([0, 0, -1.0], (len(pts), 1)), multiple_hits=False)
            z = np.full(len(pts), np.nan)
            z[ir] = loc[:, 2]
            return z.reshape(X.shape)
        ze, zp = top_z(m), top_z(plain)
        board = np.abs(zp - 1.6) < 0.02
        d = ze - zp
        raised = board & (d > 0.05)
        full = raised & (np.abs(d - 0.30) < 0.01)
        lowered = (ze < zp - 0.01) & ~np.isnan(zp)
        # isolated single-cell hits on vertical part edges are ray artefacts; count lowered cells
        print('emboss: raised area on board top %.1f mm^2, %.1f%% of it at 0.30 mm (min %.3f, max %.3f)'
              % (raised.sum() * step * step, 100.0 * full.sum() / max(1, raised.sum()), d[raised].min(), d[raised].max()))
        print('emboss: cells lower than the plain dummy: %d' % lowered.sum())
        holes_or_out = np.isnan(zp)
        print('emboss: volume added %.1f mm^3' % (m.volume - plain.volume))


if __name__ == '__main__':
    main()
