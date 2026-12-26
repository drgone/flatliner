#!/usr/bin/env python3
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'geom_part.py')).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sheet_part.py')).read())

def halo_on():
    global HALO; HALO = True
def halo_off():
    global HALO; HALO = False

def plug_between(x0, x1, yc, h=52):
    rect(x0, yc-h/2, x1-x0, h, sw=3, fill="white", rx=4)

def lipo_at(ox, py, s, cells):
    lipo(ox, py, s, cells)

# ---------- one flatliner -> one combiner column (top-routed) ----------
GAP = {"IN1": 4.6, "IN2": 12.5, "IN3": 19.5}
def panel_power(ox, oy, label, col, s_f=8.0, s_c=9.0, out_load=False, callout_12v=False, pack_dx=330):
    fx = ox + pack_dx
    fy = oy + 200
    cx = fx + F_W*s_f + 330
    cy = oy + 200
    py = fy + (F_H*s_f - 22*5.5)/2
    lipo(ox, py, 5.5, "1S–4S")
    plug_between(ox + 58*5.5, fx + 3*s_f, py + 11*5.5)
    flatliner(fx, fy, s_f)
    combiner(cx, cy, s_c)
    badge(fx + 38*s_f, fy + 15*s_f, label, r=28)
    F = lambda p: (fx + p[0]*s_f, fy + p[1]*s_f)
    C = lambda p: (cx + p[0]*s_c, cy + p[1]*s_c)
    ex = F((F_W,0))[0]
    top = cy
    gx = C((GAP[col],0))[0]
    mid12 = None
    h = 1.25*s_f
    ytop_lbl = F((0, 6.0))[1]
    ybot_lbl = F((0, 30.6))[1]
    for k,row in enumerate(ROWS):
        p0 = F(FROW[row]); p1 = C(CPAD[(col,row)])
        lx = ex + 40 + k*34
        hy = top - 160 + k*24
        end = (p1[0] - 2.1*s_c, p1[1])
        tail = [(lx,hy), (gx,hy), (gx,p1[1]), end]
        if row in ("VBAT", "5V"):
            start = (p0[0], p0[1] - h)
            pts = [start, (p0[0], ytop_lbl)] + ([(lx, ytop_lbl)] if lx > p0[0] else []) + tail
        elif row == "9V":
            start = (p0[0], p0[1] + h)
            pts = [start, (p0[0], ybot_lbl), (lx, ybot_lbl)] + tail
        else:
            start = (p0[0] + h, p0[1])
            pts = [start, (lx, p0[1])] + tail
        wire(round_corners(pts, 18), w=6)
        dot(*start, r=6); dot(*end, r=6)
        if row == "12V":
            mid12 = ((lx + gx)/2, hy)
    # redraw labels with halo over wires
    halo_on()
    flatliner(fx, fy, s_f)
    combiner(cx, cy, s_c)
    halo_off()
    badge(fx + 38*s_f, fy + 15*s_f, label, r=28)
    if callout_12v and mid12:
        callout(mid12[0], mid12[1] - 34, "12V = 4S", size=28)
    right = cx + C_W*s_c
    if out_load:
        # outputs to load: each OUT pad goes right, down a lane, into the load box
        load_x = right + 80
        ltop = cy + 2.5*s_c
        lanes_end = []
        for k,row in enumerate(ROWS):
            p = C(CPAD[("OUT",row)])
            st = (p[0] + 2.1*s_c, p[1])
            xx = right + 25 + k*22
            yy = ltop + 40 + k*50
            wire(round_corners([st, (xx, st[1]), (xx, yy), (load_x, yy)], 18), w=6)
            dot(*st, r=6)
            if row == "12V":
                callout(xx + 60, yy - 30, "12V = 4S", size=24) if False else None
        lbot = ltop + 40 + 5*50 + 40
        rect(load_x, ltop, 150, lbot-ltop, sw=4, rx=8)
        mx = load_x + 75; my = (ltop+lbot)/2
        poly([(mx+15, my-70),(mx-22, my+8),(mx+2, my+8),(mx-18, my+70),(mx+28, my-14),(mx+3, my-14)], sw=3, fill=BLACK)
        right = load_x + 150
    return (max(fy + F_H*s_f, cy + C_H*s_c), right)

# ---------- INH wiring panel ----------
def panel_inh(ox, oy, s_f=8.0, s_c=9.0):
    fx = ox + 60
    pitch = F_H*s_f + 60
    cx = fx + F_W*s_f + 420
    top0 = oy + 260
    total = 3*pitch - 60
    cy = top0 + (total - C_H*s_c)/2
    fys = [top0 + i*pitch for i in range(3)]
    for i,fy in enumerate(fys):
        flatliner(fx, fy, s_f)
    combiner(cx, cy, s_c)
    F = lambda i,p: (fx + p[0]*s_f, fys[i] + p[1]*s_f)
    C = lambda p: (cx + p[0]*s_c, cy + p[1]*s_c)
    targets = {1: "IN2_INH", 2: "IN3_INH"}
    ex = F(0,(F_W,0))[0]
    gap_above = {1: fys[1] - 30, 2: fys[2] - 30}
    for n,i in enumerate((1,2)):
        tgt = targets[i]
        p0 = F(i, FJ3[2])
        start = (p0[0], p0[1] + 0.85*s_f)
        p1 = C(CPAD[tgt])
        col = "IN2" if i == 1 else "IN3"
        gx = C((GAP[col],0))[0]
        # down from J3.3, out through the bottom edge, right, up the gap, across above next board, over the top
        yb = F(i,(0,F_H))[1] + 30
        xr = p0[0] + 12*s_f
        lx = ex + 70 + n*50
        hy = cy - 130 - n*26
        end = (p1[0] - 2.1*s_c, p1[1])
        pts = [start, (p0[0], yb), (lx, yb), (lx, hy), (gx, hy), (gx, p1[1]), end]
        wire(round_corners(pts, 22), w=7)
        dot(*start, r=7); dot(*end, r=7)
    halo_on()
    for i,fy in enumerate(fys):
        flatliner(fx, fy, s_f)
    combiner(cx, cy, s_c)
    halo_off()
    for i,fy in enumerate(fys):
        badge(fx + 40*s_f, fy + 20*s_f, f"F{i+1}", r=28)
    for i in (1,2):
        x,y = F(i, FJ3[2]); circle(x, y, 2.4*s_f, sw=4)
        badge(x - 5.5*s_f, y - 4.2*s_f, "3", r=20)
    x,y = F(0, FJ3[2]); circle(x, y, 2.4*s_f, sw=3, stroke="#777")
    return fys[2] + F_H*s_f + 40

# ---------- jumper close-up ----------
def jumper_closeup(ox, oy, s, caps):
    """standalone close-up of the jumper block, same left-to-right order as the board:
    CHAIN row JP5 JP1 JP2, LATCH row JP6 JP3 JP4.
    ox,oy = top-left of the silk box around both rows (board 25.72, 41.42)."""
    bx0, by0 = 25.72, 41.42
    X = lambda bx: ox + (bx - bx0)*s
    Y = lambda by: oy + (by - by0)*s
    rect(X(25.72), Y(41.42), (42.28-25.72)*s, (57.48-41.42)*s, sw=3)
    fs = 1.7*s
    text(X(24.9), Y(47.55)+fs*0.36, "CHAIN", size=fs, anchor="end")
    text(X(24.9), Y(53.90)+fs*0.36, "LATCH", size=fs, anchor="end")
    for ref,(p1,p2) in CJUMP.items():
        for (x,y) in (p1,p2):
            rect(X(x-0.85), Y(y-0.85), 1.7*s, 1.7*s, sw=2.5, fill="white")
        xa = X(min(p1[0],p2[0]) - 1.3); xb = X(max(p1[0],p2[0]) + 1.3)
        ya = min(p1[1], p2[1]) - 1.45
        yb = max(p1[1], p2[1]) + 1.45
        rect(xa, Y(ya), xb-xa, (yb-ya)*s, sw=2.5, rx=0.3*s)
        cx = (X(p1[0]) + X(p2[0]))/2
        if p1[1] < 50:
            text(cx, Y(40.15), ref, size=fs*0.95)
        else:
            text(cx, Y(60.15), ref, size=fs*0.95)
        c = caps.get(ref)
        if c:
            x1 = X(min(p1[0],p2[0]) - 1.6); x2 = X(max(p1[0],p2[0]) + 1.6)
            ytop = min(p1[1], p2[1]) - 1.7
            ybot = max(p1[1], p2[1]) + 1.7
            rect(x1, Y(ytop), x2-x1, (ybot-ytop)*s, sw=3, fill=BLUE if c=="blue" else RED, rx=0.5*s)
    return (X(42.28), Y(60.15)+fs)

# ================= compose =================
pages = []
