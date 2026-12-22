#!/usr/bin/env python3
"""Add part bodies that KiCad's GLB export silently drops (seen with the SWPA5040S inductors),
then fail unless every fitted part has geometry above the board.

Usage: complete_glb.py ASM.glb ASSEMBLED.kicad_pcb ASSIGNMENT.json REPO_ROOT
"""
import json, os, subprocess, sys, tempfile
import numpy as np
import pcbnew
import trimesh

T = 1.6  # board thickness, mm; GLB is Y up, metres, X/Z = KiCad X/Y


def boxes(scene):
    out = []
    for node in scene.graph.nodes_geometry:
        M, g = scene.graph.get(node)
        if g is None or 'soldermask' in g or 'silkscreen' in g:
            continue
        m = scene.geometry[g].copy()
        m.apply_transform(M)
        out.append(m.bounds * 1000)
    return np.array(out)


def missing(scene, fps):
    b = boxes(scene)
    bad = []
    for ref, fp in fps.items():
        x, y = fp['bb']
        cx, cy = (b[:, 0, 0] + b[:, 1, 0]) / 2, (b[:, 0, 2] + b[:, 1, 2]) / 2
        hit = (cx > x[0]) & (cx < x[1]) & (cy > y[0]) & (cy < y[1]) & (b[:, 1, 1] > T + 0.2)
        if not hit.any():
            bad.append(ref)
    return bad


def solids(step):
    with tempfile.TemporaryDirectory() as d:
        s = os.path.join(d, 'x.py')
        open(s, 'w').write(
            "import Part, MeshPart\n"
            f"for i, o in enumerate(Part.read({step!r}).Solids):\n"
            f"    MeshPart.meshFromShape(Shape=o, LinearDeflection=0.02, AngularDeflection=0.3).write({d!r} + '/%d.stl' % i)\n")
        subprocess.run(['freecadcmd', s], check=True, stdout=subprocess.DEVNULL)
        ms = [trimesh.load(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith('.stl')]
    return sorted(ms, key=lambda m: -m.volume)


def main():
    glb, pcb, assign, root = sys.argv[1:5]
    assign = {r: p for r, p in json.load(open(assign)).items() if p}
    fps = {}
    for fp in pcbnew.LoadBoard(pcb).GetFootprints():
        r = fp.GetReference()
        if r in assign:
            p = fp.GetPosition()
            a = fp.GetBoundingBox(False)
            fps[r] = dict(pos=(p.x / 1e6, p.y / 1e6), rot=fp.GetOrientationDegrees(), models=list(fp.Models()),
                          bb=((a.GetLeft() / 1e6, a.GetRight() / 1e6), (a.GetTop() / 1e6, a.GetBottom() / 1e6)))
    assert len(fps) == len(assign), 'fitted parts not all on the board'
    scene = trimesh.load(glb)
    bad = missing(scene, fps)
    print('missing from KiCad GLB:', bad)
    for ref in bad:
        fp = fps[ref]
        md = fp['models'][0]
        assert all(abs(v) < 1e-6 for q in (md.m_Offset, md.m_Rotation) for v in (q.x, q.y, q.z)), ref + ': offset model'
        M = trimesh.transformations.rotation_matrix(np.radians(fp['rot']), [0, 0, 1])
        M[:3, 3] = [fp['pos'][0], -fp['pos'][1], T]
        Y = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])
        for i, m in enumerate(solids(os.path.join(root, assign[ref]))):
            m.apply_transform(Y @ M)
            m.apply_scale(0.001)
            col = [38, 37, 37, 255] if i == 0 else [210, 209, 199, 255]
            m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(baseColorFactor=col))
            scene.add_geometry(m, geom_name=f'{ref}_body{i}', node_name=f'{ref}_body{i}')
    bad = missing(scene, fps)
    if bad:
        sys.exit('no 3D body in the render model for: ' + ', '.join(bad))
    scene.export(glb)
    print('all %d fitted parts have a body in the render model' % len(fps))


if __name__ == '__main__':
    main()
