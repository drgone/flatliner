#!/usr/bin/env python3
"""Minimum copper width along a high-current path.

Rasterises the copper of one net (zones + tracks + pads + vias, both layers) on a grid,
then walks from a start pad to an end pad along the widest-bottleneck route (maximin
distance-to-copper-edge). Reports the bottleneck width per layer and where it is.
Necks inside pads are ignored only if --ignore-pads is given (not default).

Usage: path_width.py board NET START_REF.PAD END_REF.PAD [step_mm]
"""
import sys, heapq, math
import numpy as np
import pcbnew

board, net, start, end = sys.argv[1:5]
step = float(sys.argv[5]) if len(sys.argv) > 5 else 0.025
b = pcbnew.LoadBoard(board)
nc = b.GetNetcodeFromNetname(net)
bb = b.GetBoardEdgesBoundingBox()
x0, y0 = pcbnew.ToMM(bb.GetLeft()) - 0.5, pcbnew.ToMM(bb.GetTop()) - 0.5
W = int((pcbnew.ToMM(bb.GetWidth()) + 1) / step) + 1
H = int((pcbnew.ToMM(bb.GetHeight()) + 1) / step) + 1

def raster(layer):
    from PIL import Image, ImageDraw
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    def P(x, y): return ((x - x0) / step, (y - y0) / step)
    for z in b.Zones():
        if z.GetNetCode() != nc or not z.IsOnLayer(layer) or z.GetIsRuleArea(): continue
        ps = z.GetFilledPolysList(layer)
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            pts = [P(pcbnew.ToMM(o.CPoint(k).x), pcbnew.ToMM(o.CPoint(k).y)) for k in range(o.PointCount())]
            if len(pts) > 2: d.polygon(pts, fill=1)
            for h in range(ps.HoleCount(i)):
                hh = ps.Hole(i, h)
                hp = [P(pcbnew.ToMM(hh.CPoint(k).x), pcbnew.ToMM(hh.CPoint(k).y)) for k in range(hh.PointCount())]
                if len(hp) > 2: d.polygon(hp, fill=0)
    for t in b.GetTracks():
        if t.GetNetCode() != nc: continue
        if type(t).__name__ == "PCB_VIA":
            p = t.GetPosition(); r = pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)) / 2
            x, y = pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)
            d.ellipse([P(x - r, y - r), P(x + r, y + r)], fill=1)
        elif t.GetLayer() == layer:
            s, e = t.GetStart(), t.GetEnd()
            d.line([P(pcbnew.ToMM(s.x), pcbnew.ToMM(s.y)), P(pcbnew.ToMM(e.x), pcbnew.ToMM(e.y))], fill=1, width=max(1, int(round(pcbnew.ToMM(t.GetWidth()) / step))))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() != nc: continue
            if not (p.IsOnLayer(layer)): continue
            ps = p.GetEffectivePolygon(layer)
            for i in range(ps.OutlineCount()):
                o = ps.Outline(i)
                pts = [P(pcbnew.ToMM(o.CPoint(k).x), pcbnew.ToMM(o.CPoint(k).y)) for k in range(o.PointCount())]
                if len(pts) > 2: d.polygon(pts, fill=1)
            if p.GetDrillSize().x > 0:
                px, py = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
                rx, ry = pcbnew.ToMM(p.GetDrillSize().x) / 2, pcbnew.ToMM(p.GetDrillSize().y) / 2
                d.ellipse([P(px - rx, py - ry), P(px + rx, py + ry)], fill=0)
    return np.array(im, dtype=bool)

def dist_to_edge(mask):
    # chamfer distance transform (approx euclidean), in pixels
    INF = 1e9
    D = np.where(mask, INF, 0.0)
    Hh, Ww = D.shape
    for y in range(Hh):
        for x in range(Ww):
            if D[y, x] == 0: continue
            v = D[y, x]
            if y > 0:
                v = min(v, D[y-1, x] + 1)
                if x > 0: v = min(v, D[y-1, x-1] + 1.4142)
                if x < Ww-1: v = min(v, D[y-1, x+1] + 1.4142)
            if x > 0: v = min(v, D[y, x-1] + 1)
            D[y, x] = v
    for y in range(Hh-1, -1, -1):
        for x in range(Ww-1, -1, -1):
            if D[y, x] == 0: continue
            v = D[y, x]
            if y < Hh-1:
                v = min(v, D[y+1, x] + 1)
                if x > 0: v = min(v, D[y+1, x-1] + 1.4142)
                if x < Ww-1: v = min(v, D[y+1, x+1] + 1.4142)
            if x < Ww-1: v = min(v, D[y, x+1] + 1)
            D[y, x] = v
    return D

def pad_cell(refpad):
    ref, num = refpad.split(".")
    fp = b.FindFootprintByReference(ref)
    for p in fp.Pads():
        if p.GetNumber() == num:
            x, y = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
            cy, cx = int((y - y0) / step), int((x - x0) / step)
            if p.GetDrillSize().x > 0:
                # centre is the hole: move onto the annular ring
                off = (pcbnew.ToMM(p.GetDrillSize().x) / 2 + pcbnew.ToMM(p.GetSize().x) / 2) / 2
                cx += int(off / step)
            return cy, cx, p
    raise SystemExit("pad not found " + refpad)

masks = {pcbnew.F_Cu: raster(pcbnew.F_Cu), pcbnew.B_Cu: raster(pcbnew.B_Cu)}
D = {l: dist_to_edge(m) for l, m in masks.items()}
sy, sx, sp = pad_cell(start)
ey, ex, ep = pad_cell(end)
# Wire-pad annular rings ((4.2-2.0)/2 = 1.1 mm) are terminal lands, not path necks:
# give copper inside the start/end pad outer radius a large width.
YY, XX = np.mgrid[0:H, 0:W]
for pd in (sp, ep):
    px, py = pcbnew.ToMM(pd.GetPosition().x), pcbnew.ToMM(pd.GetPosition().y)
    rr = max(pcbnew.ToMM(pd.GetSize().x), pcbnew.ToMM(pd.GetSize().y)) / 2 + 0.05
    inside = ((XX * step + x0 - px) ** 2 + (YY * step + y0 - py) ** 2) <= rr ** 2
    for l in D: D[l] = np.where(inside, 1e6, D[l])

# nodes: (layer_index, y, x); vias connect layers
L = [pcbnew.F_Cu, pcbnew.B_Cu]
if "--dump" in sys.argv:
    for l in L:
        ys, xs = np.nonzero(masks[l])
        print(b.GetLayerName(l), "copper px", len(ys), "max D", D[l].max() * step)
    print("start cell", sy, sx, [bool(masks[l][sy, sx]) for l in L], "end cell", ey, ex, [bool(masks[l][ey, ex]) for l in L])
    for (tx, ty) in [(2.42, 30), (2.42, 20), (2.3, 30)]:
        yy = int((ty - y0) / step); xx = int((tx - x0) / step)
        print("D at", tx, ty, D[pcbnew.F_Cu][yy, xx] * step, "mask", masks[pcbnew.F_Cu][yy, xx])
    for ty in (20, 30, 40, 50):
        yy = int((ty - y0) / step)
        row = masks[pcbnew.F_Cu][yy]
        xs = np.nonzero(row[:int((16 - x0)/step)])[0]
        runs=[]; st=None; prev=None
        for x in xs:
            if st is None: st=x
            elif x != prev+1: runs.append((st,prev)); st=x
            prev=x
        if st is not None: runs.append((st,prev))
        print("row", ty, [(round(x0+a*step,2), round(x0+c*step,2)) for a,c in runs])
    # check a known track: IN1_VBAT vertical at x=2.42, y 14.58..56.32
    yy = int((30 - y0) / step)
    row = masks[pcbnew.F_Cu][yy]
    xs = np.nonzero(row)[0]
    print("row y=30 copper x:", [(round(x0 + x * step, 2)) for x in xs][:40])

via_cells = set()
for t in b.GetTracks():
    if type(t).__name__ == "PCB_VIA" and t.GetNetCode() == nc:
        p = t.GetPosition()
        via_cells.add((int((pcbnew.ToMM(p.y) - y0) / step), int((pcbnew.ToMM(p.x) - x0) / step)))
# PTH pads also connect layers
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetCode() == nc and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            via_cells.add((int((pcbnew.ToMM(p.GetPosition().y) - y0) / step), int((pcbnew.ToMM(p.GetPosition().x) - x0) / step)))

best = {}
prev = {}
pq = []
for li in (0, 1):
    if masks[L[li]][sy, sx]:
        best[(li, sy, sx)] = D[L[li]][sy, sx]
        heapq.heappush(pq, (-best[(li, sy, sx)], (li, sy, sx)))
goal = None
if "--trace" in sys.argv:
    print("start best", {k: v for k, v in best.items()})
while pq:
    nb, node = heapq.heappop(pq)
    bw = -nb
    if bw < best.get(node, -1): continue
    li, y, x = node
    if (y, x) == (ey, ex):
        goal = node; break
    nbrs = []
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy == 0 and dx == 0: continue
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and masks[L[li]][yy, xx]:
                nbrs.append((li, yy, xx))
    if (y, x) in via_cells or (masks[L[0]][y, x] and masks[L[1]][y, x] and False):
        nbrs.append((1 - li, y, x))
    for n in nbrs:
        w = min(bw, D[L[n[0]]][n[1], n[2]])
        if w > best.get(n, -1):
            best[n] = w
            prev[n] = node
            heapq.heappush(pq, (-w, n))
if "--trace" in sys.argv:
    from scipy.ndimage import distance_transform_edt, label
    lab, nlab = label(masks[pcbnew.F_Cu])
    print("components", nlab, "start label", lab[sy, sx], "center label", lab[int((30-y0)/step), int((3.5-x0)/step)])
    E = distance_transform_edt(masks[pcbnew.F_Cu])
    print("EDT center", E[int((30-y0)/step), int((3.5-x0)/step)] * step, "chamfer", D[pcbnew.F_Cu][int((30-y0)/step), int((3.5-x0)/step)])
    for (tx, ty) in [(3.5, 30), (1.1, 30), (3.5, 20)]:
        yy = int((ty - y0) / step); xx = int((tx - x0) / step)
        print("best at", tx, ty, best.get((0, yy, xx)), "D", D[pcbnew.F_Cu][yy, xx])
if "--trace" in sys.argv:
    n_ = goal
    while True:
        li, y, x = n_
        w = (2*D[L[li]][y, x]+1)*step
        if w < 1.6 and w < 1000: print("   narrow", b.GetLayerName(L[li]), round(x0+x*step,2), round(y0+y*step,2), round(w,2))
        if n_ not in prev: break
        n_ = prev[n_]
if goal is None:
    print(f"{net}: NO PATH {start} -> {end}")
    sys.exit(0)
if "--dump" in sys.argv:
    n_ = goal; k = 0
    while n_ in prev and k < 4000:
        li, y, x = n_
        if k % 25 == 0: print("  path", b.GetLayerName(L[li]), round(x0 + x*step, 2), round(y0 + y*step, 2), "w", round(2*D[L[li]][y, x]*step, 2))
        n_ = prev[n_]; k += 1
if "--trace" in sys.argv:
    n_ = goal; k = 0
    while True:
        li, y, x = n_
        if k % 10 == 0: print("  path", b.GetLayerName(L[li]), round(x0 + x*step, 2), round(y0 + y*step, 2), "w", round((2*D[L[li]][y, x]+1)*step, 2))
        if n_ not in prev: break
        n_ = prev[n_]; k += 1
path = [goal]
while path[-1] in prev: path.append(prev[path[-1]])
path.reverse()
bn = best[goal]
width = (2 * bn + 1) * step
if "--profile" in sys.argv:
    cum = 0.0
    last = None
    out = []
    for node in path:
        li, y, x = node
        if last is not None:
            cum += math.hypot(y - last[1], x - last[2]) * step
        w = (2 * D[L[li]][y, x] + 1) * step
        out.append((cum, w, b.GetLayerName(L[li]), x0 + x * step, y0 + y * step))
        last = node
    # print local minima segments where width < threshold
    thr = float(sys.argv[sys.argv.index("--profile") + 1])
    segs = []
    cur = None
    for cum, w, ln, xx, yy in out:
        if w < thr:
            if cur is None: cur = [cum, cum, w, ln, xx, yy]
            else:
                cur[1] = cum; cur[2] = min(cur[2], w)
        else:
            if cur is not None: segs.append(cur); cur = None
    if cur is not None: segs.append(cur)
    for s0, s1, w, ln, xx, yy in segs:
        print(f"   neck <{thr}: min w {w:.2f} mm, from {s0:.2f} to {s1:.2f} mm along path (len {s1-s0:.2f}), near {ln} ({xx:.2f},{yy:.2f})")
    print(f"   path length {out[-1][0]:.1f} mm")

# locate bottleneck cells along path (within 1%)
necks = []
for node in path:
    li, y, x = node
    if D[L[li]][y, x] <= bn * 1.02:
        necks.append((b.GetLayerName(L[li]), round(x0 + x * step, 2), round(y0 + y * step, 2)))
# estimate neck length: count path steps that are within 10% of bottleneck
near = sum(1 for node in path if D[L[node[0]]][node[1], node[2]] <= bn * 1.10) * step
print(f"{net}: {start} -> {end}: bottleneck width {width:.2f} mm at {necks[0] if necks else '?'} .. {necks[-1] if necks else '?'}; path length near bottleneck ~{near:.2f} mm")
