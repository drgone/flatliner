#!/usr/bin/env python3
"""Illustrated wordless wiring sheet for the Lobetek COMBINER.
Board geometry is read from KiCad copies in ./src (read-only copies of the originals)."""
import pcbnew, math, os
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))  # this generator dir; board copies live in ./src
MM = 1e6
def mm(v): return v / MM

# ---------------- geometry extraction ----------------
def load(path):
    b = pcbnew.LoadBoard(path)
    fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
    return b, fps

cb, cfps = load(os.path.join(HERE, "src/flatliner-or-combiner.kicad_pcb"))
fb, ffps = load(os.path.join(HERE, "src/flatliner.kicad_pcb"))

def padpos(fps, ref, num=None):
    fp = fps[ref]
    for p in fp.Pads():
        if num is None or p.GetNumber() == num:
            return (mm(p.GetPosition().x), mm(p.GetPosition().y))
    raise KeyError((ref, num))

# COMBINER: outline 0..98 x 0..98
C_W, C_H = 94.0, 88.0
ROWS = ["VBAT", "12V", "9V", "5V", "3V3", "GND"]
col_refs = {"IN1": ["J1","J2","J3","J4","J5","J6"],
            "IN2": ["J7","J8","J9","J10","J11","J12"],
            "IN3": ["J14","J15","J16","J17","J18","J19"],
            "OUT": ["J21","J22","J23","J24","J25","J26"]}
CPAD = {}   # (col,row) -> (x,y)
CNET = {}
for col, refs in col_refs.items():
    for row, ref in zip(ROWS, refs):
        CPAD[(col, row)] = padpos(cfps, ref)
        CNET[(col, row)] = cfps[ref].Pads()[0].GetNetname()
for ref, name in [("J28","IN1_INH"),("J13","IN2_INH"),("J20","IN3_INH"),("J27","CHAIN_IN"),("J29","CHAIN_OUT")]:
    CPAD[name] = padpos(cfps, ref)
    CNET[name] = cfps[ref].Pads()[0].GetNetname()
CJUMP = {}
for ref in ["JP1","JP2","JP3","JP4","JP5","JP6"]:
    CJUMP[ref] = (padpos(cfps, ref, "1"), padpos(cfps, ref, "2"))
CHOLES = [(mm(cfps[r].GetPosition().x), mm(cfps[r].GetPosition().y), 3.2) for r in ("H1","H2","H3","H4")]
# Strap / zip-tie slots are internal Edge.Cuts cutouts (x0, y0, x1, y1), read from the board
def slot_boxes(b):
    # group Edge.Cuts segments into loops by connectivity, skip the outer outline (largest loop)
    segs = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
    parent = list(range(len(segs)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    ends = []
    for d in segs:
        pts = [d.GetStart(), d.GetEnd()]
        ends.append([(round(mm(p.x),2), round(mm(p.y),2)) for p in pts])
    for i in range(len(segs)):
        for j in range(i+1, len(segs)):
            if set(ends[i]) & set(ends[j]):
                parent[find(i)] = find(j)
    groups = {}
    for i, d in enumerate(segs):
        groups.setdefault(find(i), []).append(d)
    boxes = []
    for g in groups.values():
        xs0 = min(mm(d.GetBoundingBox().GetLeft()) for d in g); ys0 = min(mm(d.GetBoundingBox().GetTop()) for d in g)
        xs1 = max(mm(d.GetBoundingBox().GetRight()) for d in g); ys1 = max(mm(d.GetBoundingBox().GetBottom()) for d in g)
        boxes.append((xs0, ys0, xs1, ys1))
    boxes.sort(key=lambda b_: (b_[2]-b_[0])*(b_[3]-b_[1]))
    return boxes[:-1]  # drop outer outline
CSLOTS = slot_boxes(cb)
# C10 is the single Eaton PHV-5R4H505-R horizontal supercap; body from its F.Fab outline, leads to pads 1 (+) and 2 (-)
def _fab_box(fp):
    xs0=ys0=1e9; xs1=ys1=-1e9
    for it in fp.GraphicalItems():
        if it.GetLayer() == pcbnew.F_Fab and not isinstance(it, pcbnew.PCB_TEXT):
            bb = it.GetBoundingBox()
            xs0=min(xs0, mm(bb.GetLeft())); ys0=min(ys0, mm(bb.GetTop()))
            xs1=max(xs1, mm(bb.GetRight())); ys1=max(ys1, mm(bb.GetBottom()))
    return (xs0, ys0, xs1-xs0, ys1-ys0)
CC10 = _fab_box(cfps["C10"])
CC10P = {p.GetNumber(): (mm(p.GetPosition().x), mm(p.GetPosition().y)) for p in cfps["C10"].Pads()}
CBIG = []  # big SMD parts outlines for a hint of realism
for ref in ["D1","D2","D3","D4","D5","D6"]:
    fp = cfps[ref]; x, y = mm(fp.GetPosition().x), mm(fp.GetPosition().y)
    CBIG.append((x-3.9, y-3.6, 7.8, 7.2))
CLED = [(mm(cfps[f"D{i}"].GetPosition().x), mm(cfps[f"D{i}"].GetPosition().y)) for i in list(range(7,12))+[16,17,18]]
CJP7 = (mm(cfps["JP7"].GetPosition().x), mm(cfps["JP7"].GetPosition().y))
CSILKBOX = [(25.72,45.42,42.28,60.93)]  # jumper block silk box

# FLATLINER: outline x 100..174, y 105.6..141.4 (chamfered corners), normalize
FX0, FY0 = 100.0, 105.6
F_W, F_H, F_CH = 74.0, 35.8, 3.0
def fn(p): return (p[0]-FX0, p[1]-FY0)
FPAD = {}
for ref, name in [("TP1","VBAT"),("TP2","12V"),("TP5","5V"),("TP3","9V"),("TP6","3V3")]:
    FPAD[name] = fn(padpos(ffps, ref))
for ref in ["TPG1","TPG2","TPG3","TPG5","TPG6"]:
    FPAD[ref] = fn(padpos(ffps, ref))
FJ3 = [fn(padpos(ffps, "J3", str(i))) for i in (1,2,3,4)]
FHOLES = []
for r in ("H1","H2","H3","H4"):
    fp = ffps[r]; FHOLES.append((fn((mm(fp.GetPosition().x), mm(fp.GetPosition().y)))))
FXT = fn((mm(ffps["J1"].GetPosition().x), mm(ffps["J1"].GetPosition().y)))

# ---------------- SVG helpers ----------------
S = []
def add(s): S.append(s)
BLACK = "#111"
BLUE = "#1f5fd1"
RED = "#d5261f"
FONT = "Noto Sans, DejaVu Sans, sans-serif"

def line(x1,y1,x2,y2,w=3,c=BLACK,dash=None,cap="round"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="{cap}"{d}/>')
def rect(x,y,w,h,sw=3,stroke=BLACK,fill="none",rx=0,dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}"{d}/>')
def circle(x,y,r,sw=3,stroke=BLACK,fill="none"):
    add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}"/>')
def poly(pts,sw=3,stroke=BLACK,fill="none",close=True,dash=None):
    p = " ".join(f"{x:.1f},{y:.1f}" for x,y in pts)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    tag = "polygon" if close else "polyline"
    add(f'<{tag} points="{p}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round"{d}/>')
def path(d,sw=3,stroke=BLACK,fill="none",dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round"{ds}/>')
def text(x,y,t,size=28,anchor="middle",weight="normal",c=BLACK,rot=None,spacing=None):
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
    sp = f' letter-spacing="{spacing}"' if spacing else ""
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{c}"{tr}{sp}>{escape(t)}</text>')
HALO = False
_text_orig = text
def text(x,y,t,size=28,anchor="middle",weight="normal",c=BLACK,rot=None,spacing=None):
    if HALO:
        tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
        sp = f' letter-spacing="{spacing}"' if spacing else ""
        add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="white" stroke="white" stroke-width="{size*0.32:.2f}" stroke-linejoin="round"{tr}{sp}>{escape(t)}</text>')
    _text_orig(x,y,t,size,anchor,weight,c,rot,spacing)
def group(transform): add(f'<g transform="{transform}">')
def endg(): add("</g>")

def stepnum(x,y,n,r=46):
    circle(x,y,r,sw=6,fill="white")
    text(x, y + r*0.38, str(n), size=r*1.15, weight="bold")

def check(x,y,s=1.0,c="#1a8a2e"):
    # checks are drawn black
    path(f"M {x-22*s} {y+2*s} L {x-6*s} {y+20*s} L {x+26*s} {y-22*s}", sw=9*s, stroke=BLACK)
def cross(x,y,s=1.0):
    line(x-22*s,y-22*s,x+22*s,y+22*s,w=9*s)
    line(x-22*s,y+22*s,x+22*s,y-22*s,w=9*s)

def hand(x,y,s=1.0,rot=0,mirror=False):
    """small stick-figure hand, index finger pointing up-leftish; (x,y) = fingertip"""
    m = -1 if mirror else 1
    group(f"translate({x:.1f} {y:.1f}) rotate({rot}) scale({s*m} {s})")
    path("M 0 0 C -6 10 -4 26 2 40 L 0 62 C -2 80 14 92 34 90 L 62 86 C 78 84 84 70 80 56 L 74 34 "
         "C 72 26 62 26 60 34 L 58 30 C 56 22 46 22 44 30 L 42 26 C 40 18 30 20 30 28 L 22 8 C 18 -2 4 -6 0 0 Z", sw=3.5, fill="white")
    path("M 30 28 L 32 52 M 44 30 L 46 54 M 58 34 L 60 56", sw=2.5)
    endg()

def arrow(x1,y1,x2,y2,w=4,head=18):
    line(x1,y1,x2,y2,w=w)
    a = math.atan2(y2-y1, x2-x1)
    p1 = (x2 - head*math.cos(a-0.45), y2 - head*math.sin(a-0.45))
    p2 = (x2 - head*math.cos(a+0.45), y2 - head*math.sin(a+0.45))
    poly([(x2,y2), p1, p2], sw=1, fill=BLACK)

# ---------------- board drawings (local coords in board mm) ----------------
def combiner(ox, oy, s, caps=None, labels=True, detail=True, hl=None, faint_caps=False):
    """caps: dict ref->'blue'/'red'. hl: set of pad keys to ring."""
    caps = caps or {}
    group(f"translate({ox:.1f} {oy:.1f}) scale({s})")
    rect(0,0,C_W,C_H, sw=4/s*1.0 if s>0 else 3, rx=3.0)
    for (x,y,d) in CHOLES:
        circle(x,y,d/2, sw=2.5/s)
    # strap / zip-tie slots (obround cutouts)
    for (x0,y0,x1,y1) in CSLOTS:
        rect(x0, y0, x1-x0, y1-y0, sw=2.2/s, rx=min(x1-x0, y1-y0)/2)
    # single hold-up supercap C10 (Eaton PHV-5R4H505-R) with its two leads
    bx, by, bw, bh = CC10
    for num, (px, py) in CC10P.items():
        line(bx+bw, py, px, py, w=2.2/s)
        circle(px, py, 0.75, sw=1.6/s, fill="white")
    rect(bx, by, bw, bh, sw=2.5/s, rx=0.6, fill="white")
    text(bx+bw/2, by+bh/2 + 0.8, "C10", size=2.2, anchor="middle")
    if CC10P:
        text(CC10P["1"][0] + 1.6, CC10P["1"][1] - 1.4, "+", size=2.0)
        text(CC10P["2"][0] + 1.6, CC10P["2"][1] + 2.6, "−", size=2.0)
    if detail:
        for (x,y,w,h) in CBIG: rect(x,y,w,h, sw=2/s)
        for (x,y) in CLED: rect(x-0.8,y-0.4,1.6,0.8, sw=1.5/s)
        rect(CJP7[0]-1.15, CJP7[1]-0.75, 2.3, 1.5, sw=1.5/s)
        text(CJP7[0], CJP7[1]-1.6, "LED EN", size=1.6, anchor="middle")
    for b in CSILKBOX: rect(b[0],b[1],b[2]-b[0],b[3]-b[1], sw=1.8/s)
    # pads
    pr = 2.1
    for k,p in CPAD.items():
        x,y = p
        circle(x,y,pr, sw=2.5/s, fill="#f2f2f2")
        circle(x,y,1.0, sw=1.5/s, fill="white")
    # jumpers
    for ref,(p1,p2) in CJUMP.items():
        for (x,y) in (p1,p2):
            rect(x-0.85,y-0.85,1.7,1.7, sw=1.8/s, fill="white")
        c = caps.get(ref)
        if c:
            x1 = min(p1[0],p2[0]) - 1.6; x2 = max(p1[0],p2[0]) + 1.6
            y = p1[1]
            rect(x1, y-1.9, x2-x1, 3.8, sw=2.2/s, fill=BLUE if c=="blue" else RED, rx=0.5)
            # bridge line hint
    if labels:
        # Anchors follow the 94 x 88 mm silk: left-column rails are rotated in the
        # strip between the board edge and the outer pads; inner-column rails sit
        # just right of the inner pads; IN1/IN2/IN3 sit above each input group.
        fs = 2.05
        rows_lbl = {"VBAT":"VBAT","12V":"12V","9V":"9V","5V":"5V","3V3":"3.3V","GND":"GND"}
        for col in ("IN1", "IN2", "IN3"):
            for row in ("VBAT", "12V", "9V", "5V"):
                x, y = CPAD[(col, row)]
                text(-0.7, y + fs*0.36, rows_lbl[row], size=2.15, anchor="end")
            for row in ("GND", "3V3"):
                x, y = CPAD[(col, row)]
                text(14.35, y + fs*0.36, rows_lbl[row], size=fs, anchor="start")
            ix, iy = CPAD[col + "_INH"]
            text(14.35, iy + fs*0.36, "INH", size=fs, anchor="start")
        # IN1/IN2/IN3 titles sit at the top-left inside each input silk box (silk centres)
        for col, yy in (("IN1", 9.05), ("IN2", 33.3), ("IN3", 58.3)):
            text(5.5, yy, col, size=1.7, weight="bold")
        for row in ROWS:
            x, y = CPAD[("OUT", row)]
            text(79.6, y + fs*0.36, rows_lbl[row], size=fs, anchor="end")
        text(88.7, 6.55, "OUT", size=2.35, weight="bold")
        text(22.6, 55.6, "CHAIN IN", size=1.25)  # above the CHAIN IN pad (22.6, 58.0), left of the jumper box
        text(88.5, 59.5, "CHAIN", size=1.55)  # silk "CHAIN" below the CHAIN OUT pad (88.5, 55.5)
        # Jumper block silk box is x 25.72-42.28, y 45.42-60.93. C10 starts at y 61.15.
        text(34.0, 47.6, "CHAIN", size=1.35)
        text(43.05, 48.15, "LATCH", size=1.55, anchor="start")
        for ref, (p1, p2) in CJUMP.items():
            cx = (p1[0] + p2[0]) / 2
            if p1[1] < 54:
                text(cx, 44.3, ref, size=1.45)
        # LATCH-row refs sit in the gap between the CHAIN row and the LATCH row, one per column
        for ref, (p1, p2) in CJUMP.items():
            if p1[1] >= 50:
                text((p1[0] + p2[0]) / 2, 55.35, ref, size=1.2)
    if hl:
        for k in hl:
            x,y = CPAD[k]
            circle(x,y,3.4, sw=3.5/s, stroke=BLACK, fill="none")
    endg()
    return lambda p: (ox + p[0]*s, oy + p[1]*s)

def flatliner(ox, oy, s, labels=True, j3=True):
    group(f"translate({ox:.1f} {oy:.1f}) scale({s})")
    c = F_CH
    poly([(c,0),(F_W-c,0),(F_W,c),(F_W,F_H-c),(F_W-c,F_H),(c,F_H),(0,F_H-c),(0,c)], sw=3.5/s)
    for (x,y) in FHOLES:
        rect(x-3.0, y-1.6, 6.0, 3.2, sw=2.2/s, rx=1.6)
    # XT60 connector at left edge (body + two sockets), drawn from pad positions
    rect(-1.0, 9.0, 17.5, 18.0, sw=2.5/s, rx=0.8)
    circle(13.46, 120.5-FY0, 2.6, sw=2.2/s)
    circle(13.46, 125.5-FY0, 2.6, sw=2.2/s)
    if labels:
        text(8.0, 114.0-FY0+0.9, "+", size=2.6)
        text(8.0, 131.8-FY0+0.9, "−", size=2.6)
    # J3 header (DNP) vertical 1x4
    if j3:
        x = FJ3[0][0]
        rect(x-1.27, FJ3[0][1]-1.27, 2.54, 2.54*4, sw=2.2/s)
        for i,(px,py) in enumerate(FJ3):
            rect(px-0.85, py-0.85, 1.7, 1.7, sw=1.6/s, fill="#333" if i==2 else "white")
        if labels:
            for i,nm in enumerate(["SENSE","ON/OFF","INH","GND"]):
                text(x+2.2, FJ3[i][1]+0.75, nm, size=1.9, anchor="start")
    # output pads (squares)
    for name in ["VBAT","12V","5V","9V","3V3"]:
        x,y = FPAD[name]
        rect(x-1.25,y-1.25,2.5,2.5, sw=2.2/s, fill="#f2f2f2")
    for ref in ["TPG1","TPG2","TPG3","TPG5","TPG6"]:
        x,y = FPAD[ref]
        rect(x-1.25,y-1.25,2.5,2.5, sw=2.2/s, fill="#f2f2f2")
    if labels:
        fs = 1.7
        for name,lab in [("VBAT","VBAT"),("12V","12V"),("5V","5V")]:
            x,y = FPAD[name]; text(x, 112.9-FY0+fs*0.36, lab, size=fs)
        for name,lab in [("9V","9V"),("3V3","3.3V")]:
            x,y = FPAD[name]; text(x, 125.9-FY0+fs*0.36, lab, size=fs)
        x,y = FPAD["TPG2"]; text(167.25-FX0, 122.7-FY0+fs*0.36, "GND", size=fs)
        x,y = FPAD["TPG6"]; text(168.70-FX0, 135.0-FY0+fs*0.36, "GND", size=fs)
    # wordmark hint
    text(36.7, 6.0, "FLATLINER", size=2.6, weight="bold", spacing=0.3)
    endg()
    return lambda p: (ox + p[0]*s, oy + p[1]*s)

def lipo(ox, oy, s, cells=""):
    """simple LiPo pack with XT60 lead; (ox,oy) top-left, size 40x22 mm-ish units"""
    group(f"translate({ox:.1f} {oy:.1f}) scale({s})")
    rect(0,0,40,22, sw=3.5/s, rx=2.5)
    rect(3,3,34,16, sw=1.8/s, rx=1.5)
    # lead to XT60 plug on right
    path(f"M 40 8 C 46 8 46 6 50 6 M 40 14 C 46 14 46 16 50 16", sw=2.5/s)
    rect(50,3.5,8,15, sw=3/s, rx=1)
    if cells: text(20, 13.2, cells, size=6, weight="bold")
    endg()

def shunt(x, y, s, color):
    group(f"translate({x:.1f} {y:.1f}) scale({s})")
    rect(-3.0,-2.0,6.0,4.0, sw=2.5/s, fill=BLUE if color=="blue" else RED, rx=0.5)
    rect(-2.0,2.0,1.2,3.0, sw=1.8/s, fill="white")
    rect(0.8,2.0,1.2,3.0, sw=1.8/s, fill="white")
    endg()
