
# ======================= sheet =======================
W = 2400
BLUE_W = "#1f5fd1"

def bez(p0,p1,p2,p3,n=40):
    pts=[]
    for i in range(n+1):
        t=i/n; u=1-t
        x=u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0]
        y=u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]
        pts.append((x,y))
    return pts

def wire(pts, w=7, halo=True, dash=None, color=BLACK):
    p = " ".join(f"{x:.1f},{y:.1f}" for x,y in pts)
    if halo:
        add(f'<polyline points="{p}" stroke="white" stroke-width="{w+9}" fill="none" stroke-linejoin="round" stroke-linecap="round"/>')
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<polyline points="{p}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linejoin="round" stroke-linecap="round"{d}/>')

def dot(x,y,r=9):
    circle(x,y,r,sw=2,fill=BLACK)

def badge(x,y,t,r=30,size=None):
    circle(x,y,r,sw=5,fill="white")
    text(x,y+r*0.36,t,size=size or r*1.05,weight="bold")

def qty(x,y,t,size=44):
    text(x,y,t,size=size,weight="bold",anchor="start")

def callout(x,y,t,size=30):
    """small boxed label"""
    w = len(t)*size*0.62 + 22
    rect(x-w/2, y-size*0.8, w, size*1.2, sw=3, fill="white", rx=6)
    text(x, y+size*0.12, t, size=size, weight="bold")

# ---------- geometry of the assembly used in steps 1, 2, 5 ----------
FS = 9.0     # flatliner scale px/mm
CS = 11.0    # combiner scale px/mm

class Assembly:
    def __init__(s, top, with_packs=True, ncols_gap=150):
        s.top = top
        s.with_packs = with_packs
        s.pack_x = 90
        s.fx = 560 if with_packs else 200
        s.pitch = F_H*FS + 70
        s.flat = []
        for i in range(3):
            oy = top + i*s.pitch
            s.flat.append((s.fx, oy))
        s.cx = s.fx + F_W*FS + 330
        total_h = 3*s.pitch - 70
        s.cy = top + (total_h - C_H*CS)/2
    def F(s, i, p):
        ox, oy = s.flat[i]; return (ox + p[0]*FS, oy + p[1]*FS)
    def C(s, p):
        return (s.cx + p[0]*CS, s.cy + p[1]*CS)
    def height(s):
        return 3*s.pitch - 70
    def draw_boards(s, caps=None, packs_cells=""):
        for i,(ox,oy) in enumerate(s.flat):
            flatliner(ox, oy, FS)
            badge(ox + 38*FS, oy + 17*FS, f"F{i+1}", r=30)
            if s.with_packs:
                py = oy + (F_H*FS - 22*6.5)/2
                lipo(s.pack_x, py, 6.5, packs_cells)
                # XT60 plug into the board connector
                x0 = s.pack_x + 58*6.5
                y0 = py + 11*6.5
                rect(x0, y0-7.5*6.5/1.3, s.fx+4*FS - x0 + 10, 11.5*6.5/1.3, sw=3, fill="white", rx=4)
        combiner(s.cx, s.cy, CS, caps=caps)

FGND = FPAD["TPG1"]
FROW = {"VBAT":FPAD["VBAT"], "12V":FPAD["12V"], "9V":FPAD["9V"], "5V":FPAD["5V"], "3V3":FPAD["3V3"], "GND":FGND}

def power_wires(A, i, col, w=7, only=None):
    """6 wires from flatliner i outputs to combiner column col"""
    for k,row in enumerate(ROWS):
        if only and row not in only: continue
        p0 = A.F(i, FROW[row])
        p1 = A.C(CPAD[(col,row)])
        # exit to the right edge of flatliner, enter combiner pad from the left
        ex = A.F(i,(F_W,0))[0]
        lx = ex + 40 + k*38 + (i*8)
        start = (p0[0] + 1.25*FS, p0[1])
        pts = [start, (lx, p0[1])]
        # vertical lane then to pad
        end = (p1[0] - 2.1*CS, p1[1])
        pts += [(lx, p1[1]), end]
        # rounded corners
        wire(round_corners(pts, 26), w=w)
        dot(*start, r=7); dot(*end, r=7)

def round_corners(pts, r):
    if len(pts) < 3: return pts
    out=[pts[0]]
    for j in range(1,len(pts)-1):
        a,b,c = pts[j-1],pts[j],pts[j+1]
        def toward(p,q,d):
            L=math.hypot(q[0]-p[0],q[1]-p[1])
            if L==0: return p
            d=min(d,L/2)
            return (p[0]+(q[0]-p[0])*d/L, p[1]+(q[1]-p[1])*d/L)
        p_in = toward(b,a,r); p_out = toward(b,c,r)
        out += bez(p_in,b,b,p_out,8)
    out.append(pts[-1])
    return out
