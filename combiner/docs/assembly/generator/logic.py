
# page 4: step 6, mode logic as time sequences. exec'd after pages.py
LGRAY = "#cfcfcf"
MIDGRAY = "#6a6a6a"

def bolt(x, y, s=1.0, c=BLACK):
    pts = [(0.35,0),(0.0,0.58),(0.42,0.58),(0.22,1.0),(0.95,0.40),(0.50,0.40),(0.72,0)]
    poly([(x+px*60*s, y+py*60*s) for px,py in pts], sw=2.5, stroke=c, fill=c)

def padlock(x, y, s=1.0):
    """(x,y) top-left of lock body"""
    w, h = 52*s, 42*s
    rect(x, y, w, h, sw=4, rx=5, fill="white")
    path(f"M {x+w*0.22} {y} L {x+w*0.22} {y-h*0.42} A {w*0.28} {h*0.36} 0 0 1 {x+w*0.78} {y-h*0.42} L {x+w*0.78} {y}", sw=4)
    circle(x+w/2, y+h*0.45, 4.5*s, sw=2, fill=BLACK)

def pause_icon(x, y, s=1.0):
    circle(x, y, 30*s, sw=4, fill="white")
    rect(x-13*s, y-15*s, 8*s, 30*s, sw=2, fill=BLACK)
    rect(x+5*s, y-15*s, 8*s, 30*s, sw=2, fill=BLACK)

def zzz(x, y, s=1.0):
    for (dx,dy,sz) in ((0,0,18),(16,-16,24),(36,-36,30)):
        z = sz*s
        xx, yy = x+dx*s, y+dy*s
        poly([(xx,yy),(xx+z,yy),(xx,yy+z),(xx+z,yy+z)], sw=3.5, close=False)

def gauge(x, y, s=1.0, level=0.55):
    """rebounding gauge: semicircle dial, (x,y) = centre of the flat base"""
    R = 50*s
    path(f"M {x-R} {y} A {R} {R} 0 0 1 {x+R} {y}", sw=4)
    line(x-R-10*s, y, x+R+10*s, y, w=4)
    for a in (180, 135, 90, 45, 0):
        ar = math.radians(a)
        line(x+(R-3)*math.cos(ar), y-(R-3)*math.sin(ar), x+(R-13*s)*math.cos(ar), y-(R-13*s)*math.sin(ar), w=3)
    a = math.radians(180 - 180*level)
    line(x, y, x+(R-18*s)*math.cos(a), y-(R-18*s)*math.sin(a), w=5)
    circle(x, y, 6*s, sw=2, fill=BLACK)
    # rebound arrow over the dial, swinging back up toward full
    RR = R*1.35
    a0, a1 = math.radians(150), math.radians(35)
    p0 = (x+RR*math.cos(a0), y-RR*math.sin(a0)); p1 = (x+RR*math.cos(a1), y-RR*math.sin(a1))
    path(f"M {p0[0]:.1f} {p0[1]:.1f} A {RR:.1f} {RR:.1f} 0 0 1 {p1[0]:.1f} {p1[1]:.1f}", sw=3.5)
    t = a1 - math.pi/2  # tangent direction of travel at end (clockwise)
    dx, dy = math.cos(t), math.sin(t)
    nx, ny = -dy, dx
    L, Wd = 20*s, 9*s
    poly([(p1[0]+dx*L, p1[1]+dy*L), (p1[0]+nx*Wd, p1[1]+ny*Wd), (p1[0]-nx*Wd, p1[1]-ny*Wd)], sw=2, fill=BLACK)

def lbatt(x, y, w, h, level, state):
    nub_w = h*0.2
    rect(x, y, w, h, sw=4, rx=6, fill="white")
    rect(x+w, y+h*0.3, nub_w, h*0.4, sw=3, fill="white", rx=2)
    if state not in ("empty","lock") and level > 0.02:
        pad = 7
        fw = (w-2*pad)*level
        fill = {"run": BLACK, "on": MIDGRAY, "wait": LGRAY}[state]
        rect(x+pad, y+pad, max(fw, 4), h-2*pad, sw=0, fill=fill, rx=3)

BW, BH, RH = 170, 76, 112
FW = 500

def cell(x, y, label, level, state):
    lbatt(x, y, BW, BH, level, state)
    text(x+BW+30, y+BH/2+13, label, size=38, weight="bold", anchor="start")
    ix = x+BW+112
    icy = y+BH/2
    if state == "run":
        bolt(ix, icy-30, 1.0)
    elif state == "wait":
        pause_icon(ix+28, icy, 1.0)
        zzz(ix+68, icy-4, 0.85)
    elif state == "lock":
        padlock(ix+4, icy-12, 1.0)

def out_trace(x0, x1, y, blip=False):
    hi = y-26; lo = y+22
    if not blip:
        line(x0, hi, x1, hi, w=6)
    else:
        b = (x0+x1)/2
        poly([(x0,hi),(b-16,hi),(b-16,lo),(b+16,lo),(b+16,hi),(x1,hi)], sw=6, close=False)

def frame(x, y, cells, blip=False, box=False):
    if box:
        rect(x-6, y-26, FW+12, 3*RH + 110, sw=3, rx=14, dash="12 10")
    for i,(lab, lev, st) in enumerate(cells):
        cell(x+20, y + i*RH, lab, lev, st)
    oy = y + 3*RH + 26
    text(x+20, oy+12, "OUT", size=34, weight="bold", anchor="start")
    tx0 = x+110; tx1 = x+FW-80
    out_trace(tx0, tx1, oy, blip)
    bolt(tx1+18, oy-50, 0.75)
    return oy

def tarrow(x_from_right, x_to_left, y):
    arrow(x_from_right+14, y, x_to_left-14, y, w=5, head=22)

def mode_head(x, y, letter, caps, icon):
    badge(x+40, y+40, letter, r=36)
    jumper_closeup(x+190, y+56, 12, caps)
    icon(x+140, y+290)

def page4():
    H = 3700
    start_svg(H)
    stepnum(110, 90, 6)
    arrow(1120, 96, 2280, 96, w=5, head=24)
    L = ["F1","F2","F3"]
    y = 170
    GAPF = 70
    xs = [640 + k*(FW+GAPF) for k in range(3)]
    mids = lambda k: xs[k] + FW/2

    # ================= A: plain OR =================
    ya = y + 50
    mode_head(60, ya, "A", {}, icon_or)
    A = [
        [(L[0],1.0,"run"), (L[1],0.9,"on"), (L[2],0.85,"on")],
        [(L[0],0.45,"on"), (L[1],0.75,"run"), (L[2],0.7,"on")],
        [(L[0],0.0,"empty"), (L[1],0.35,"on"), (L[2],0.55,"run")],
    ]
    for k,fr in enumerate(A):
        frame(xs[k], ya+40, fr)
        if k < 2: tarrow(xs[k]+FW, xs[k+1], ya+40+RH*1.5-BH/2)
    # hot swap any pack: hand pulling a pack + check
    hy = ya + 40 + 3*RH + 130
    lbatt(250, hy, BW, BH, 0.6, "on")
    arrow(232, hy+BH/2, 170, hy+BH/2, w=6, head=22)
    hand_pull(160, hy+BH/2, s=0.75)
    check(470, hy+BH/2, s=1.6)
    qty(540, hy+BH/2+16, "×3", size=44)
    yb = hy + BH + 70
    hline(yb)

    # ================= B: chain, re-arms =================
    yb0 = yb + 50
    mode_head(60, yb0, "B", BLUECAPS, lambda x,yy: icon_chain(x,yy,False))
    B = [
        ([(L[0],0.9,"run"), (L[1],1.0,"wait"), (L[2],1.0,"wait")], False),
        ([(L[0],0.0,"empty"), (L[1],0.95,"run"), (L[2],1.0,"wait")], True),
        ([(L[0],0.0,"empty"), (L[1],0.0,"empty"), (L[2],0.9,"run")], True),
    ]
    for k,(fr,bl) in enumerate(B):
        frame(xs[k], yb0+40, fr, blip=bl)
        if k < 2: tarrow(xs[k]+FW, xs[k+1], yb0+40+RH*1.5-BH/2)
    # re-arm frame under frame 3
    fb = yb0 + 40
    rtop = fb + 3*RH + 150
    rx = xs[2]
    # arrow down from frame 3 OUT into re-arm frame
    arrow(mids(2)+40, fb + 3*RH + 80, mids(2)+40, rtop - 34, w=5, head=22)
    frame(rx, rtop, [(L[0],0.45,"run"), (L[1],0.0,"empty"), (L[2],0.55,"wait")], box=True)
    gauge(rx - 120, rtop + BH/2 + 30, 1.0, 0.5)
    # loop arrow back to frame 1: left from re-arm frame, up to frame 1
    ly = rtop + RH*1.5 - BH/2
    lx_end = mids(0)
    path(f"M {rx-10} {ly} L {lx_end+40} {ly} Q {lx_end} {ly} {lx_end} {ly-40} L {lx_end} {fb + 3*RH + 96}", sw=5)
    arrow(lx_end, fb + 3*RH + 110, lx_end, fb + 3*RH + 84, w=5, head=22)
    yc = rtop + 3*RH + 130
    hline(yc)

    # ================= C: chain, holds =================
    yc0 = yc + 50
    mode_head(60, yc0, "C", ALLCAPS, lambda x,yy: icon_chain(x,yy,True))
    C = [
        ([(L[0],0.9,"run"), (L[1],1.0,"wait"), (L[2],1.0,"wait")], False),
        ([(L[0],0.0,"lock"), (L[1],0.95,"run"), (L[2],1.0,"wait")], True),
        ([(L[0],0.0,"lock"), (L[1],0.0,"lock"), (L[2],0.9,"run")], True),
    ]
    for k,(fr,bl) in enumerate(C):
        frame(xs[k], yc0+40, fr, blip=bl)
        if k < 2: tarrow(xs[k]+FW, xs[k+1], yc0+40+RH*1.5-BH/2)
    yd = yc0 + 40 + 3*RH + 130
    hline(yd)

    # ================= 6-pack strip =================
    ys = yd + 50
    jumper_closeup(330, ys+30, 10, BLUECAPS)
    order = ["A1","A2","A3","B1","B2","B3"]
    states = ["run","wait","wait","wait","wait","wait"]
    levels = [0.9,1.0,1.0,1.0,1.0,1.0]
    sx0 = 640
    sw_, sh_ = 130, 62
    pitch = 290
    sy = ys + 150
    # board brackets
    for (i0,i1,lab,bx) in ((0,2,"A",None),(3,5,"B",None)):
        x0 = sx0 + i0*pitch - 24; x1 = sx0 + i1*pitch + sw_ + 24
        byy = sy - 36
        path(f"M {x0} {byy+22} L {x0} {byy} L {x1} {byy} L {x1} {byy+22}", sw=3)
        badge((x0+x1)/2, byy - 34, lab, r=28)
    for i,lab in enumerate(order):
        x = sx0 + i*pitch
        lbatt(x, sy, sw_, sh_, levels[i], states[i])
        text(x + sw_/2, sy + sh_ + 46, lab, size=36, weight="bold")
        icy = sy + sh_/2
        if states[i] == "run":
            bolt(x + sw_ + 22, sy - 78, 0.7)
        if i < 5:
            if i == 2:
                arrow(x + sw_ + 30, icy, x + pitch - 16, icy, w=5, head=20)
            else:
                arrow(x + sw_ + 26, icy, x + pitch - 14, icy, w=5, head=20)
    return sy + sh_ + 100
