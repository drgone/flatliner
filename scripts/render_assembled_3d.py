#!/usr/bin/env python3
"""Render the assembled Rev 8.3 board (KiCad GLB export) or the dummy STL with VTK, offscreen.

Usage: python3 scripts/render_assembled_3d.py glb|stl INPUT OUTPUT.png VIEW
VIEW: iso (angled), iso_conn (angled from the connector side), top, bottom.

GLB: soldermask is recoloured to solder-mask green, silkscreen drawn opaque white,
the generated J1 body (grey) is coloured XT yellow. STL: drawn in one colour.
The image is cropped tightly around the board.
"""
import sys

import numpy as np
import trimesh
import vtk
from PIL import Image
from vtk.util import numpy_support

MASK = (0.035, 0.30, 0.13)
XT_YELLOW = (0.97, 0.78, 0.05)
STL_COLOUR = (0.20, 0.55, 0.35)

VIEWS = {
    # direction from centre to camera, view up (Z up)
    'iso': ((-0.55, -0.85, 0.95), (0, 0, 1)),
    'iso_conn': ((-0.95, 0.75, 0.70), (0, 0, 1)),
    'top': ((0, 0, 1), (0, 1, 0)),
    'bottom': ((0, 0, -1), (0, -1, 0)),
}


def colour_for(name, mesh):
    v = mesh.visual
    if 'soldermask' in name:
        return MASK, 1.0
    if 'AMASS' in name or 'XT60' in name:
        return XT_YELLOW, 1.0
    mat = getattr(v, 'material', None)
    bc = getattr(mat, 'baseColorFactor', None) if mat is not None else None
    if bc is not None:
        c = np.array(bc, dtype=float) / 255.0
        return tuple(c[:3]), float(c[3])
    try:
        c = np.array(v.vertex_colors[0], dtype=float) / 255.0
        return tuple(c[:3]), float(c[3])
    except Exception:
        return (0.5, 0.5, 0.5), 1.0


def load_parts(kind, src):
    """Return [(name, source_mesh, placed_mesh)] in GLB coordinates (Y up, metres)."""
    if kind == 'glb':
        scene = trimesh.load(src)
        parts = []
        for name, mesh in scene.geometry.items():
            node = scene.graph.geometry_nodes.get(name)
            T = scene.graph.get(node[0])[0] if node else np.eye(4)
            m = mesh.copy()
            m.apply_transform(T)
            parts.append((name, mesh, m))
        return parts
    m = trimesh.load(src).copy()
    m.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    m.apply_scale(0.001)
    return [('stl', m, m)]


def crop(path, pad=30):
    im = Image.open(path).convert('RGB')
    a = np.array(im).astype(int)
    ys, xs = np.where(~(a > 246).all(axis=2))
    im.crop((max(xs.min() - pad, 0), max(ys.min() - pad, 0),
             min(xs.max() + pad, im.width), min(ys.max() + pad, im.height))).save(path)


def main():
    kind, src, dst, view = sys.argv[1:5]
    W, H = 2400, 1800
    parts = load_parts(kind, src)
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    tf = vtk.vtkTransform()
    tf.RotateX(90)  # GLB Y-up -> Z-up
    for name, mesh, m in parts:
        pts = vtk.vtkPoints()
        pts.SetData(numpy_support.numpy_to_vtk(np.asarray(m.vertices, dtype=float), deep=True))
        faces = np.asarray(m.faces)
        cells = vtk.vtkCellArray()
        arr = np.hstack([np.full((len(faces), 1), 3), faces]).astype(np.int64).ravel()
        cells.ImportLegacyFormat(numpy_support.numpy_to_vtkIdTypeArray(arr, deep=True))
        pd = vtk.vtkPolyData()
        pd.SetPoints(pts)
        pd.SetPolys(cells)
        nf = vtk.vtkPolyDataNormals()
        nf.SetInputData(pd)
        nf.SetFeatureAngle(40)
        nf.SplittingOn()
        mp = vtk.vtkPolyDataMapper()
        mp.SetInputConnection(nf.GetOutputPort())
        a = vtk.vtkActor()
        a.SetMapper(mp)
        a.SetUserTransform(tf)
        if kind == 'stl':
            col, alpha = STL_COLOUR, 1.0
        else:
            col, alpha = colour_for(name, mesh)
            if 'silkscreen' in name:
                alpha = 1.0  # exported silk is translucent and would vanish
        p = a.GetProperty()
        p.SetColor(*col)
        p.SetOpacity(alpha)
        if 'copper' in name or 'pad' in name or 'via' in name:
            p.SetSpecular(0.4)
            p.SetSpecularPower(30)
        else:
            p.SetSpecular(0.2)
            p.SetSpecularPower(25)
        p.SetAmbient(0.28)
        p.SetDiffuse(0.78)
        ren.AddActor(a)
    rw = vtk.vtkRenderWindow()
    rw.SetOffScreenRendering(1)
    rw.AddRenderer(ren)
    rw.SetSize(W, H)
    rw.SetMultiSamples(8)
    allb = np.array([m.bounds for _, _, m in parts])
    b = np.array([allb[:, 0].min(axis=0), allb[:, 1].max(axis=0)]) * 1000.0
    c = (b[0] + b[1]) / 2
    cen = np.array([c[0], -c[2], c[1]])
    d, up = VIEWS[view]
    d = np.array(d, float)
    d /= np.linalg.norm(d)
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(*cen)
    cam.SetPosition(*(cen + d * 300))
    cam.SetViewUp(*up)
    cam.ParallelProjectionOn()
    ren.ResetCamera()
    cam.SetParallelScale(cam.GetParallelScale() * 1.02)
    ren.SetUseDepthPeeling(1)
    ren.SetMaximumNumberOfPeels(8)
    ren.SetOcclusionRatio(0.0)
    rw.SetAlphaBitPlanes(1)
    rw.Render()
    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(rw)
    w2i.Update()
    wr = vtk.vtkPNGWriter()
    wr.SetFileName(dst)
    wr.SetInputConnection(w2i.GetOutputPort())
    wr.Write()
    crop(dst)


if __name__ == '__main__':
    main()
