import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sheet.py')).read())

def hline(y, x0=60, x1=W-60, w=3):
    line(x0, y, x1, y, w=w, cap="butt")

def header(y=70):
    text(90, y+70, "LOBETEK", size=44, anchor="start", weight="bold", spacing=8)
    text(90, y+175, "COMBINER", size=120, anchor="start", weight="bold", spacing=6)
    # heartbeat trace
    x0 = 90 + 720
    yy = y + 135
    poly([(x0, yy), (x0+60, yy), (x0+80, yy-30), (x0+105, yy+45), (x0+130, yy-70), (x0+155, yy+60), (x0+175, yy-20), (x0+195, yy), (x0+330, yy)], sw=7)
    text(90, y+225, "FOR FLATLINER · 3 INPUT · 3 MODE · REV 1.0", size=34, anchor="start")
    combiner(W-90-C_W*3.2, y+8, 3.0)
    return y + 270

def start_svg(H):
    S.clear()
    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    rect(0,0,W,H,sw=0,fill="white")

def screw(x, y, s=1.0):
    circle(x, y, 16*s, sw=3)
    line(x-10*s, y, x+10*s, y, w=3)
    line(x, y-10*s, x, y+10*s, w=3)
    rect(x-7*s, y+16*s, 14*s, 40*s, sw=3)
    for k in range(3):
        line(x-7*s, y+(24+9*k)*s, x+7*s, y+(28+9*k)*s, w=2)

def wire_coil(x, y, s=1.0):
    for k in range(3):
        add(f'<ellipse cx="{x}" cy="{y+k*14*s}" rx="{60*s}" ry="{22*s}" stroke="{BLACK}" stroke-width="3" fill="white"/>')
    path(f"M {x+60*s} {y+28*s} C {x+110*s} {y+30*s} {x+90*s} {y+80*s} {x+140*s} {y+80*s}", sw=5)

# ---------------- step 0 ----------------
def step0(y):
    stepnum(110, y+50, 0)
    base = y + 120
    # combiner
    combiner(170, base+40, 4.2)
    qty(170+C_W*4.2+30, base+40+C_H*4.2/2+16, "×1")
    # flatliner
    flatliner(760, base+120, 4.6)
    qty(760+74*4.6+25, base+120+35.8*4.6/2+16, "×3")
    # lipo
    lipo(1230, base+130, 5.0, "1S–4S")
    qty(1230+58*5+20, base+130+11*5+16, "×3")
    # shunts
    shunt(1660, base+120, 14, "blue")
    qty(1720, base+136, "×3")
    shunt(1660, base+270, 14, "red")
    qty(1720, base+286, "×3")
    # wire
    wire_coil(1980, base+150, 1.2)
    qty(2140, base+190, "×6")
    qty(2146, base+236, "×3", size=34)
    # screws (4x M3)
    screw(1860, base+330, 1.0)
    screw(1920, base+330, 1.0)
    screw(1980, base+330, 1.0)
    screw(2040, base+330, 1.0)
    qty(2090, base+355, "×4")
    return base + C_H*4.2 + 80

# ---------------- step 1 ----------------
def step1(y):
    stepnum(110, y+50, 1)
    qty(175, y+66, "×6", size=48)
    qty(250, y+66, "×3", size=40)
    yy = y + 40
    for i,(lab,col) in enumerate([("F1","IN1"),("F2","IN2"),("F3","IN3")]):
        b,_ = panel_power(0, yy, lab, col, pack_dx=300, out_load=(i==2), callout_12v=(i==0))
        yy = b + 70
    return yy

def page1():
    H = 4170
    start_svg(H)
    y = header()
    hline(y)
    y = step0(y+20)
    hline(y)
    y = step1(y+20)
    add('</svg>')
    return "\n".join(S), y

BLUECAPS = {"JP5":"blue","JP1":"blue","JP2":"blue"}
ALLCAPS = {"JP5":"blue","JP1":"blue","JP2":"blue","JP6":"red","JP3":"red","JP4":"red"}

def small_pack_flat(x, y, s=4.2, label=None, state=None):
    """lipo + flatliner mini; returns dict of anchor points. state: 'on','wait','off'"""
    lipo(x, y + (F_H*s - 22*3.6)/2, 3.6, "")
    fx = x + 58*3.6 + 40
    py = y + F_H*s/2
    plug_between(x + 58*3.6, fx + 2*s, py, h=30)
    flatliner(fx, y, s, labels=False, j3=False)
    if label:
        badge(fx + 38*s, y + 18*s, label, r=24)
    return {"fx": fx, "right": fx + F_W*s, "cy": y + F_H*s/2, "top": y, "bot": y + F_H*s}

def step2(y):
    stepnum(110, y+50, 2)
    qty(175, y+66, "×2", size=48)
    b = panel_inh(20, y)
    return b + 40

def mode_panel(x, y, w, caps, icon):
    # whole combiner small + jumper closeup
    cs = 5.2
    combiner(x + 40, y + 40, cs, caps=caps)
    jx = x + 40 + C_W*cs + 130
    jumper_closeup(jx + 80, y + 120, 13, caps)
    icon(jx + 80, y + 420)
    return y + 40 + C_H*cs

def icon_or(x, y):
    # three packs feeding together: three arrows merging into one
    for k in range(3):
        yy = y + k*50
        rect(x, yy, 70, 34, sw=3, rx=4)
        arrow(x+70, yy+17, x+150, y+50, w=4, head=14)
    arrow(x+150, y+50, x+230, y+50, w=5, head=18)
    rect(x+230, y+20, 60, 60, sw=3, rx=6)

def icon_chain(x, y, hold=False):
    for k in range(3):
        xx = x + k*120
        rect(xx, y+15, 80, 60, sw=3, rx=5)
        text(xx+40, y+56, str(k+1), size=34, weight="bold")
        if k < 2:
            arrow(xx+80, y+45, xx+118, y+45, w=4, head=14)
    if hold:
        # padlock
        lx = x + 380
        rect(lx, y+30, 56, 46, sw=4, rx=5)
        path(f"M {lx+12} {y+30} L {lx+12} {y+14} A 16 16 0 0 1 {lx+44} {y+14} L {lx+44} {y+30}", sw=4)
    else:
        # re-arm: circular arrow
        lx = x + 400
        path(f"M {lx+30} {y+14} A 32 32 0 1 1 {lx-2} {y+46}", sw=4)
        poly([(lx-2, y+46),(lx-16, y+30),(lx+12, y+30)], sw=2, fill=BLACK)

def step3(y):
    stepnum(110, y+50, 3)
    yy = y + 110
    h = C_H*5.2 + 80
    panels = [({}, icon_or), (BLUECAPS, lambda x,yy: icon_chain(x,yy,False)), (ALLCAPS, lambda x,yy: icon_chain(x,yy,True))]
    pw = W/3
    for i,(caps,ic) in enumerate(panels):
        x = i*pw
        if i: line(x, yy, x, yy+h, w=2)
        badge(x + 70, yy + 30, "ABC"[i], r=32)
        cs = 5.2
        combiner(x + 40, yy + 80, cs, caps=caps)
        jumper_closeup(x + 110, yy + 80 + C_H*cs + 70, 15, caps)
        ic(x + 90, yy + 80 + C_H*cs + 430)
    return yy + h + 200

def page2():
    H = 3600
    start_svg(H)
    y = 40
    y = step2(y)
    hline(y)
    y = step3(y+20)
    add('</svg>')
    return "\n".join(S), y

def mini_inputs(cx, cy, cs, labels, s_f=4.0):
    """three mini flatliners + packs to the left of combiner at (cx,cy,cs), outputs omitted"""
    C = lambda p: (cx + p[0]*cs, cy + p[1]*cs)
    anchors = []
    bh = F_H*s_f
    ys = [C((0,8))[1] - bh/2 - 20, C((0,24.5))[1] - bh/2, C((0,41))[1] - bh/2 + 20]
    fx = cx - F_W*s_f - 330
    for i in range(3):
        y = ys[i]
        flatliner(fx, y, s_f, labels=False, j3=True)
        px = fx - 58*2.6 - 30
        lipo(px, y + (bh - 22*2.6)/2, 2.6, "")
        plug_between(px + 58*2.6, fx + 2*s_f, y + bh/2, h=22)
        badge(fx + 40*s_f, y + 19*s_f, labels[i], r=22)
        # bundle: 6 power wires (+INH on inputs 2 and 3) from this flatliner into its input column.
        # enter from above the column, or from the left board edge at the 9V row for IN1.
        col = ["IN1", "IN2", "IN3"][i]
        bx0 = fx + F_W*s_f
        by0 = y + bh/2
        xm = cx - 250 + (2-i)*44
        px_ = C(CPAD[(col, "VBAT")])[0]
        yt = cy - 40 - i*34
        end = (px_, cy)
        bundle = [(bx0, by0), (xm, by0), (xm, yt), (px_, yt), end]
        wire(round_corners(bundle, 14), w=16)
        dot(*end, r=8)
        anchors.append((fx, y))
    return anchors

def step4(y):
    stepnum(110, y+50, 4)
    qty(175, y+66, "×2", size=48)
    cs = 8.0
    ax = 1000
    ay = y + 130
    by = ay + C_H*cs + 150
    combiner(ax, ay, cs)
    combiner(ax, by, cs)
    A = lambda p: (ax + p[0]*cs, ay + p[1]*cs)
    B = lambda p: (ax + p[0]*cs, by + p[1]*cs)
    badge_pos = {}
    for (yy0, labs) in ((ay, ["A1","A2","A3"]), (by, ["B1","B2","B3"])):
        anch = mini_inputs(ax, yy0, cs, labs)
        s_f = 4.0
        for i,(fx,fy) in enumerate(anch):
            badge_pos[labs[i]] = (fx + 40*s_f, fy + 19*s_f, fy, fy + F_H*s_f)
    # sequence arrows: A1 -> A2 -> A3 -> B1 -> B2 -> B3, in the gap right of the mini flatliners
    order = ["A1","A2","A3","B1","B2","B3"]
    s_f = 4.0
    for p_, q_ in zip(order, order[1:]):
        (bx, by_, _, bot) = badge_pos[p_]
        (bx2, by2, top2, _) = badge_pos[q_]
        fx_right = bx - 40*s_f + F_W*s_f
        xa = fx_right + 80
        y1 = bot + 4; y2 = top2 - 6
        if y2 - y1 > 24:
            arrow(xa, y1, xa, y2, w=4, head=16)
        else:
            ym = (y1 + y2)/2
            poly([(xa, ym + 11), (xa - 13, ym - 9), (xa + 13, ym - 9)], sw=2, fill=BLACK)
    # OUT tie: 6 wires, out to the right, down, back in
    right = ax + C_W*cs
    for k,row in enumerate(ROWS):
        pa = A(CPAD[("OUT",row)]); pb = B(CPAD[("OUT",row)])
        sa = (pa[0] + 2.1*cs, pa[1]); sb = (pb[0] + 2.1*cs, pb[1])
        xx = right + 28 + k*22
        wire(round_corners([sa, (xx, sa[1]), (xx, sb[1]), sb], 20), w=6)
        dot(*sa, r=6); dot(*sb, r=6)
    # LOAD taps off the shared OUT bus, to the right. CHAIN is routed outside the LOAD
    # so the six tap branches do not cross the chain wire.
    lanes = [right + 28 + k*22 for k in range(6)]
    gap_top = ay + C_H*cs
    gap_bot = by
    mid = (gap_top + gap_bot) / 2
    tap_pitch = 36
    tap_ys = [mid + (k - 2.5)*tap_pitch for k in range(6)]
    load_x = lanes[-1] + 78
    load_w = 200
    load_top = tap_ys[0] - 46
    load_bot = tap_ys[-1] + 46
    rows_lbl = {"VBAT":"VBAT","12V":"12V","9V":"9V","5V":"5V","3V3":"3.3V","GND":"GND"}
    for k, row in enumerate(ROWS):
        xk = lanes[k]
        yt = tap_ys[k]
        crosses = lanes[k+1:]
        hop = 9
        d = [f"M {xk:.1f} {yt:.1f}"]
        for cxr in crosses:
            d.append(f"L {cxr-hop:.1f} {yt:.1f}")
            d.append(f"A {hop:.1f} {hop:.1f} 0 0 1 {cxr+hop:.1f} {yt:.1f}")
        d.append(f"L {load_x:.1f} {yt:.1f}")
        path(" ".join(d), sw=6)
        dot(xk, yt, r=7)
        text(load_x - 10, yt - 8, rows_lbl[row], size=18, anchor="end")
    rect(load_x, load_top, load_w, load_bot-load_top, sw=4, rx=8)
    mx = load_x + load_w/2
    my = (load_top + load_bot)/2 - 18
    poly([(mx+15, my-52),(mx-22, my+6),(mx+2, my+6),(mx-18, my+52),(mx+28, my-10),(mx+3, my-10)], sw=3, fill=BLACK)
    text(mx, load_bot - 22, "LOAD", size=36, weight="bold")
    # CHAIN OUT (A) -> CHAIN IN (B): out right past the LOAD, down, left under board B
    pc = A(CPAD["CHAIN_OUT"]); pi = B(CPAD["CHAIN_IN"])
    sc = (pc[0] + 2.1*cs, pc[1])
    xr = load_x + load_w + 36
    yb = by + C_H*cs + 60
    xl = ax - 120
    si = (pi[0] - 2.1*cs, pi[1])
    wire(round_corners([sc, (xr, sc[1]), (xr, yb), (xl, yb), (xl, si[1]), si], 24), w=7, dash=None)
    dot(*sc, r=7); dot(*si, r=7)
    # sequence badges along inputs
    return yb + 50

def page3():
    H = 3520
    start_svg(H)
    y = 40
    y = step4(y)
    hline(y)
    y = step5(y+20)
    add('</svg>')
    return "\n".join(S), y


def hand_pull(x, y, s=1.0):
    """fist with wrist to the left, gripping; (x,y) = right side of fist"""
    group(f"translate({x:.1f} {y:.1f}) scale({s})")
    path("M 0 -34 C -30 -44 -70 -44 -84 -30 L -150 -30 L -150 30 L -84 30 C -70 44 -30 44 0 34 C 12 20 12 -20 0 -34 Z", sw=3.5, fill="white")
    path("M -84 -30 C -76 -12 -76 12 -84 30", sw=2.5)
    for k in range(3):
        line(-66, -22 + k*15, -8, -22 + k*15, w=2.5)
    endg()

def bundle_to(r0, yb, tgt, i, w=12):
    wire(round_corners([(r0, yb), (r0+50+i*25, yb), (r0+50+i*25, tgt[1]), (tgt[0], tgt[1])], 18), w=w)

def hot_panel(x, y, caps, rows, s_f=5.0, cs=6.0):
    """rows: list of dict(mark, pull, state) for 3 packs. returns bottom"""
    bh = F_H*s_f
    pitch = bh + 50
    fx = x + 250 + 58*3.6 + 60
    cx = fx + F_W*s_f + 300
    total = 3*pitch - 50
    cy = y + (total - C_H*cs)/2 + 30
    combiner(cx, cy, cs, caps=caps)
    C = lambda p: (cx + p[0]*cs, cy + p[1]*cs)
    for i,rw in enumerate(rows):
        fy = y + i*pitch
        flatliner(fx, fy, s_f, labels=False, j3=False)
        px = x + 250
        py = fy + (bh - 22*3.6)/2
        lipo(px, py, 3.6, "")
        plug_between(px + 58*3.6, fx + 2*s_f, py + 11*3.6, h=28)
        col = ["IN1","IN2","IN3"][i]
        bx0 = fx + F_W*s_f
        by0 = fy + bh/2
        xm = cx - 230 + (2-i)*42
        px_ = C(CPAD[(col, "VBAT")])[0]
        yt = cy - 36 - i*30
        end = (px_, cy)
        wire(round_corners([(bx0, by0), (xm, by0), (xm, yt), (px_, yt), end], 16), w=13)
        dot(*end, r=7)
        pcy = py + 11*3.6
        if rw.get("pull"):
            arrow(px - 15, pcy, px - 95, pcy, w=6, head=22)
            hand_pull(px - 110, pcy, s=0.8)
        m = rw.get("mark")
        if m == "ok":
            check(px + 65, fy - 14, s=1.4)
        elif m == "no":
            cross(px + 65, fy - 14, s=1.3)
    jx = cx + C_W*cs + 110
    jumper_closeup(jx + 90, cy + C_H*cs/2 - 70, 14, caps)
    if len(caps) == 6:
        jumper_closeup(jx + 90, cy + C_H*cs/2 + 170, 14, caps)
    return y + total


def step5(y):
    stepnum(110, y+50, 5)
    yy = y + 170
    badge(215, yy - 60, "A", r=30)
    jumper_closeup(345, yy - 150, 8, {})
    b1 = hot_panel(60, yy, {}, [dict(mark="ok", pull=True), dict(mark="ok"), dict(mark="ok")])
    yy = b1 + 150
    badge(200, yy - 60, "B", r=30)
    jumper_closeup(385, yy - 150, 8, BLUECAPS)
    text(385 + 28*8 + 52, yy - 88, "/", size=60)
    jumper_closeup(385 + 28*8 + 140, yy - 150, 8, ALLCAPS)
    b2 = hot_panel(60, yy, BLUECAPS, [dict(mark="no", pull=True, state="▶"), dict(mark="ok", pull=True), dict(mark="ok")])
    return b2 + 60

