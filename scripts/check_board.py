#!/usr/bin/env python3
"""Automated engineering & DFM gate for Flatliner, the LTC4368-1 1S-4S LiPo cutoff board, Rev 8.3 (.kicad_pcb + .kicad_sch + mfg).
Performs a FRESH zone refill, runs KiCad ERC + DRC, verifies schematic-to-PCB netlist parity,
Top-only SMD assembly, jumper silkscreen/nets, XT60 polarity, Kelvin sense, BOM/CPL parity, and Gerbers.
"""
import csv, json, math, os, re, shutil, subprocess, sys, tempfile, zipfile
import pcbnew

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB_PATH = os.path.join(REPO, "hardware", "flatliner.kicad_pcb")
SCH_PATH = os.path.join(REPO, "hardware", "flatliner.kicad_sch")
BOM_PATH = os.path.join(REPO, "manufacturing", "flatliner-bom.csv")
CPL_PATH = os.path.join(REPO, "manufacturing", "flatliner-cpl.csv")
ZIP_PATH = os.path.join(REPO, "manufacturing", "flatliner-gerbers.zip")

FAILS = []
def check(cond, msg):
    print(f"[{'PASS' if cond else 'FAIL'}] {msg}")
    if not cond:
        FAILS.append(msg)

def mm(nm):
    return nm / 1e6

# 0. Fresh zone refill in temp dir
tmp_dir = tempfile.mkdtemp(prefix="check_board_v8_")
for fn in ("flatliner.kicad_pro", "flatliner.kicad_sch", "flatliner.kicad_dru", "fp-lib-table"):
    src = os.path.join(REPO, "hardware", fn)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(tmp_dir, fn))
shutil.copytree(os.path.join(REPO, "hardware", "ltc4368.pretty"), os.path.join(tmp_dir, "ltc4368.pretty"))
refill_pcb = os.path.join(tmp_dir, "flatliner.kicad_pcb")
board = pcbnew.LoadBoard(PCB_PATH)
filler = pcbnew.ZONE_FILLER(board)
filler.Fill(board.Zones())
pcbnew.SaveBoard(refill_pcb, board)
board = pcbnew.LoadBoard(refill_pcb)

bbox = board.GetBoardEdgesBoundingBox()
bw, bh = mm(bbox.GetWidth()), mm(bbox.GetHeight())
check(70.0 <= bw <= 80.0 and 34.0 <= bh <= 50.0, f"Board size: {bw:.2f} x {bh:.2f} mm = {bw*bh:.0f} mm^2 (under 100x100mm tier)")

# Check 2-layer stackup
cu_count = board.GetCopperLayerCount()
check(cu_count == 2, f"2-layer PCB stackup (copper layers = {cu_count})")

# 1. KiCad ERC & DRC
erc_json = os.path.join(tmp_dir, "erc.json")
subprocess.run(["kicad-cli", "sch", "erc", "--severity-error", "--format", "json", "-o", erc_json, SCH_PATH], check=False)
erc_d = json.load(open(erc_json))
erc_errs = sum(len([v for v in sh.get("violations", []) if v.get("severity") == "error"]) for sh in erc_d.get("sheets", []))
check(erc_errs == 0, f"KiCad ERC errors = {erc_errs}")

drc_json = os.path.join(tmp_dir, "drc.json")
subprocess.run(["kicad-cli", "pcb", "drc", "--severity-all", "--format", "json", "-o", drc_json, refill_pcb], check=False)
drc_d = json.load(open(drc_json))
drc_viols = drc_d.get("violations", [])
drc_unconn = drc_d.get("unconnected_items", [])
check(len(drc_viols) == 0 and len(drc_unconn) == 0, f"KiCad DRC violations = {len(drc_viols)}, unconnected = {len(drc_unconn)}")

fps = {fp.GetReference(): fp for fp in board.GetFootprints()}

# 2. One-sided Top SMD check (0 footprints on B.Cu!)
bot_fps = [ref for ref, fp in fps.items() if board.GetLayerName(fp.GetLayer()) != "F.Cu" and not fp.IsBoardOnly()]
check(len(bot_fps) == 0, f"100% one-sided Top placement (bottom footprints = {bot_fps})")

# 3. XT60/XT30 input polarity (+ on TOP, i.e. lower Y)
j1_pads = {p.GetNumber(): (mm(p.GetPosition().x), mm(p.GetPosition().y), p.GetNetname()) for p in fps["J1"].Pads()}
check(j1_pads["2"][2] == "/VIN" and j1_pads["1"][2] == "GND" and j1_pads["2"][1] < j1_pads["1"][1],
      f"J1 XT60/XT30 polarity: pad 2 (/VIN) at Y={j1_pads['2'][1]:.2f} ABOVE pad 1 (GND) at Y={j1_pads['1'][1]:.2f}")

# 4. Top-side UV Jumpers (JPU3=3S, JPU2=2S, JPU1=1S) + silkscreen labels
f_silks = [d for d in board.GetDrawings() if d.GetClass() == "PCB_TEXT" and board.GetLayerName(d.GetLayer()) == "F.Silkscreen"]
b_silks = [d for d in board.GetDrawings() if d.GetClass() == "PCB_TEXT" and board.GetLayerName(d.GetLayer()) == "B.Silkscreen"]
for jref, lbl, exp_net in [("JPU3", "3S", "Net-(JPU3-A)"), ("JPU2", "2S", "Net-(JPU2-A)"), ("JPU1", "1S", "Net-(JPU1-A)")]:
    pns = {p.GetNumber(): p.GetNetname() for p in fps[jref].Pads()}
    check(pns.get("1") == exp_net and pns.get("2") == "/SHDN", f"{jref} ({lbl}): pad1={pns.get('1')}, pad2={pns.get('2')}")
    has_lbl = any(t.GetText().strip() == lbl for t in f_silks)
    check(has_lbl, f"F.Silkscreen has jumper label '{lbl}'")

# Check CERN-OHL-S v2 license notice on B.Silkscreen
b_txt = " ".join(t.GetText() for t in b_silks)
check("CERN-OHL-S v2" in b_txt and "github.com" in b_txt,
      "B.Silkscreen contains CERN-OHL-S v2 license, and source URL")

# 5. Schematic-to-PCB full netlist parity
net_file = os.path.join(tmp_dir, "sch.net")
subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", net_file, SCH_PATH], check=True)
net_txt = open(net_file).read()
# Parse schematic nets: (net (code ...) (name "...") (node (ref "...") (pin "...") ...))
sch_pin_net = {}
nets_sec = net_txt[net_txt.index("(nets"):]
for blk in nets_sec.split("(net (code ")[1:]:
    m = re.search(r'\(name\s+"([^"]+)"\)', blk)
    if not m: continue
    nname = m.group(1)
    for nm in re.finditer(r'\(node\s+\(ref\s+"([^"]+)"\)\s+\(pin\s+"([^"]+)"\)', blk):
        if nm.group(1).startswith("#"): continue
        sch_pin_net[(nm.group(1), nm.group(2))] = nname

pcb_pin_net = {}
for ref, fp in fps.items():
    if ref.startswith("H"):
        continue
    for p in fp.Pads():
        if p.GetNumber():
            pcb_pin_net[(ref, p.GetNumber())] = p.GetNetname()

# Compare connectivity equivalence (same net partitions!)
def partitions(pmap):
    groups = {}
    for k, v in pmap.items():
        if v.startswith("unconnected-"):
            continue
        groups.setdefault(v, set()).add(k)
    return {frozenset(g) for g in groups.values() if len(g) > 1}

sch_parts = partitions(sch_pin_net)
pcb_parts = partitions(pcb_pin_net)
check(sch_parts == pcb_parts, f"Schematic-to-PCB netlist parity ({len(sch_parts)} schematic nets == {len(pcb_parts)} PCB nets)")
if sch_parts != pcb_parts:
    print("  ONLY IN SCH:", sch_parts - pcb_parts)
    print("  ONLY IN PCB:", pcb_parts - sch_parts)

# 6. BOM & CPL parity against PCB
bom_refs = set()
with open(BOM_PATH, newline="") as f:
    for r in csv.DictReader(f):
        if int(r["Qty"]) == 0:
            continue
        for ref in [x.strip() for x in r["Designator"].split(",") if x.strip()]:
            bom_refs.add(ref)
cpl_refs = set()
cpl_bot = 0
with open(CPL_PATH, newline="") as f:
    for r in csv.DictReader(f):
        cpl_refs.add(r["Designator"].strip())
        if r["Layer"].strip() != "Top":
            cpl_bot += 1

pcb_pop_refs = {ref for ref in fps if not ref.startswith(("H", "TP", "JPU", "JPOFF")) and ref != "J3" and not fps[ref].IsBoardOnly()}
check(bom_refs == pcb_pop_refs, f"BOM matches PCB populated refs ({len(bom_refs)} == {len(pcb_pop_refs)})")
check(cpl_refs == (pcb_pop_refs - {"J1"}) and cpl_bot == 0, f"CPL matches Top SMD refs ({len(cpl_refs)} Top, {cpl_bot} Bottom)")

# 7. Gerber ZIP completeness (2-layer + separate PTH/NPTH drills)
with zipfile.ZipFile(ZIP_PATH) as zf:
    znames = set(zf.namelist())
req_exts = ["F_Cu.gtl", "B_Cu.gbl", "F_Mask.gts", "B_Mask.gbs", "F_Paste.gtp", "F_Silkscreen.gto", "B_Silkscreen.gbo", "Edge_Cuts.gm1", "-PTH.drl", "-NPTH.drl"]
missing = [e for e in req_exts if not any(n.endswith(e) for n in znames)]
check(len(missing) == 0, f"Gerber ZIP contains all 2-layer files + PTH/NPTH drills (missing={missing})")


# 8. Rev 8.2 on/off input: pin nets against datasheet pinouts, J3 pin 2 = ON, silkscreen labels
def pads(ref):
    return {p.GetNumber(): p.GetNetname() for p in fps[ref].Pads()}
exp = {
    "Q4": {"1": "/ONB", "2": "GND", "3": "/QG"},      # MMBT3904 SOT-23: 1=B, 2=E, 3=C
    "Q5": {"1": "/QG", "2": "GND", "3": "/SHDN"},     # 2N7002 SOT-23: 1=G, 2=S, 3=D
    "D3": {"1": "/ON", "2": "GND"},                   # 1N4148WS: 1=cathode to ON, 2=anode to GND
    "D4": {"1": "/QG", "2": "GND"},                   # MM3Z12V: 1=cathode to Q5 gate, 2=anode to GND
    "R15": {"1": "/VIN", "2": "/ONB"},
    "R16": {"1": "/ON", "2": "/ONB"},
    "R17": {"1": "/JPOFF", "2": "GND"},
    "R18": {"1": "/VIN", "2": "/QG"},
    "JPOFF": {"1": "/ONB", "2": "/JPOFF"},
    "Q6": {"1": "/INH", "2": "GND", "3": "/ONB"},      # 2N7002 SOT-23: 1=G (INH), 2=S (GND), 3=D (ONB)
    "R19": {"1": "/INH", "2": "GND"},                 # 22k gate pull-down on INH
    "J3": {"1": "/VOUT_TEL", "2": "/ON", "3": "/INH", "4": "GND"},
}
for ref, want in exp.items():
    got = pads(ref)
    check(all(got.get(k) == v for k, v in want.items()), f"Rev 8.2 {ref} pad nets {got} (expected {want})")
shdn_nodes = {k for k, v in pcb_pin_net.items() if v == "/SHDN"}
check(("J3", "2") not in shdn_nodes and ("Q5", "3") in shdn_nodes and ("U1", "6") in shdn_nodes,
      "J3 pin 2 is no longer SHDN; Q5 drain is the only added connection to SHDN")
f_txt = " ".join(t.GetText() for t in f_silks)
check(all(s in f_txt for s in ("SENSE", "ON/OFF", "INH", "GND")) and "TEL ON G" not in f_txt,
      "F.Silkscreen labels J3 pins as 'SENSE' (pin 1), 'ON/OFF' (pin 2), 'INH' (pin 3), 'GND' (pin 4)")
check("J3.2 ON/OFF" in b_txt and "J3.3 INH" in b_txt and "SENSE = BATTERY VOLTAGE VIA 1K" in b_txt and "JPOFF START STATE" in b_txt and "REV 8.4" in b_txt,
      "B.Silkscreen labels ON/OFF, INH, JPOFF start state, and REV 8.4")
all_txt = f_txt + " " + b_txt
check("OPEN-DRAIN" not in all_txt and "REV 8.1" not in all_txt and "REV 8.2" not in all_txt and "REV 8.3" not in all_txt and "FORK:" not in all_txt,
      "No stale open-drain SHDN, Rev 8.1/8.2/8.3, or FORK: silkscreen text")

# 9. Rev 8.2 mounting slots: H1..H4 non-plated 3.2 x 6.0 mm slots, long axis horizontal, one near each corner
slot_expect = {"H1": (105.0, 109.2), "H2": (105.0, 137.8), "H3": (169.0, 109.2), "H4": (169.0, 137.8)}
for fp in board.GetFootprints():
    ref = fp.GetReference()
    if ref in slot_expect:
        pads = list(fp.Pads())
        p = pads[0]
        bb = p.GetBoundingBox()
        cx, cy = fp.GetPosition().x / 1e6, fp.GetPosition().y / 1e6
        ex, ey = slot_expect[ref]
        ok = (len(pads) == 1 and p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
              and p.GetDrillShape() == pcbnew.PAD_DRILL_SHAPE_OBLONG
              and abs(bb.GetWidth() / 1e6 - 6.0) < 0.01 and abs(bb.GetHeight() / 1e6 - 3.2) < 0.01
              and abs(cx - ex) < 0.01 and abs(cy - ey) < 0.01)
        check(ok, f"{ref} is a non-plated 3.2 x 6.0 mm horizontal slot at ({cx:.2f}, {cy:.2f}), outline {bb.GetWidth()/1e6:.2f} x {bb.GetHeight()/1e6:.2f}")
        slot_expect.pop(ref)
check(not slot_expect, "All four mounting slots H1..H4 present")
slot_refs = sorted(fp.GetReference() for fp in board.GetFootprints() if "MountingSlot" in fp.GetFPIDAsString())
check(slot_refs == ["H1", "H2", "H3", "H4"], f"Exactly four slot footprints on the PCB ({slot_refs})")


# 10. Rev 8.3 PCBWay limits: via annular ring >= 0.15 mm, silkscreen strokes >= 0.15 mm,
#     silkscreen graphics >= 0.15 mm from every pad (same side), library footprints match the board.
import math
from shapely.geometry import LineString, Polygon
def _padpoly(p):
    o = p.GetEffectivePolygon(pcbnew.F_Cu).Outline(0)
    return Polygon([(o.CPoint(i).x / 1e6, o.CPoint(i).y / 1e6) for i in range(o.PointCount())])
def _arcpts(g, n=120):
    c = g.GetCenter(); r = g.GetRadius() / 1e6
    a0 = math.atan2(g.GetStart().y - c.y, g.GetStart().x - c.x)
    am = math.atan2(g.GetArcMid().y - c.y, g.GetArcMid().x - c.x)
    a1 = math.atan2(g.GetEnd().y - c.y, g.GetEnd().x - c.x)
    nrm = lambda a: a % (2 * math.pi)
    sweep = nrm(a1 - a0) if nrm(am - a0) <= nrm(a1 - a0) else -nrm(a0 - a1)
    return [(c.x / 1e6 + r * math.cos(a0 + sweep * i / n), c.y / 1e6 + r * math.sin(a0 + sweep * i / n)) for i in range(n + 1)]
def _silkgeom(g):
    if g.GetShape() == pcbnew.SHAPE_T_ARC:
        pts = _arcpts(g)
    elif g.GetShape() == pcbnew.SHAPE_T_CIRCLE:
        c = g.GetCenter(); r = g.GetRadius() / 1e6
        pts = [(c.x / 1e6 + r * math.cos(2 * math.pi * i / 100), c.y / 1e6 + r * math.sin(2 * math.pi * i / 100)) for i in range(101)]
    elif g.GetShape() == pcbnew.SHAPE_T_POLY:
        o = g.GetPolyShape().Outline(0); pts = [(o.CPoint(i).x / 1e6, o.CPoint(i).y / 1e6) for i in range(o.PointCount())]; pts.append(pts[0])
    else:
        pts = [(g.GetStart().x / 1e6, g.GetStart().y / 1e6), (g.GetEnd().x / 1e6, g.GetEnd().y / 1e6)]
    return LineString(pts).buffer(g.GetWidth() / 2e6)
vias = [t for t in board.GetTracks() if t.GetClass() == 'PCB_VIA']
thin = [v for v in vias if (v.GetWidth(pcbnew.F_Cu) - v.GetDrillValue()) / 2 < pcbnew.FromMM(0.15) - 100]
check(len(thin) == 0, f"Rev 8.3 via annular ring >= 0.15 mm on all {len(vias)} vias (violations = {len(thin)})")
silks = [d for d in board.GetDrawings() if 'Silk' in d.GetLayerName() and d.GetClass() == 'PCB_SHAPE']
for fp in board.GetFootprints():
    silks += [g for g in fp.GraphicalItems() if 'Silk' in g.GetLayerName() and g.GetClass() == 'PCB_SHAPE']
# filled silkscreen polygons (logo artwork) have no stroke; they are checked by feature size below
narrow = [g for g in silks if g.GetWidth() < pcbnew.FromMM(0.15) - 100
          and not (g.GetShape() == pcbnew.SHAPE_T_POLY and g.IsFilled() and g.GetWidth() == 0)]
check(len(narrow) == 0, f"Rev 8.3 silkscreen graphic strokes >= 0.15 mm on all {len(silks)} silk graphics (violations = {len(narrow)})")
pads_f = [_padpoly(p) for fp in board.GetFootprints() for p in fp.Pads() if p.IsOnLayer(pcbnew.F_Cu)]
pads_b = [_padpoly(p) for fp in board.GetFootprints() for p in fp.Pads() if p.IsOnLayer(pcbnew.B_Cu)]
close = []
for g in silks:
    sg = _silkgeom(g)
    dmin = min(sg.distance(pp) for pp in (pads_f if g.GetLayerName().startswith('F.') else pads_b))
    if dmin < 0.15 - 0.0005:
        close.append(round(dmin, 4))
check(len(close) == 0, f"Rev 8.3 silkscreen graphics >= 0.15 mm from pads on the same side (violations = {len(close)} {close[:5]})")
# filled logo polygons: every filled feature and every gap must be >= 0.15 mm
from shapely.geometry import Polygon as _Pg
def _filled(g):
    ps = pcbnew.SHAPE_POLY_SET(); g.TransformShapeToPolygon(ps, g.GetLayer(), 0, 1000, pcbnew.ERROR_INSIDE)
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.COutline(i)
        ext = [(o.CPoint(j).x / 1e6, o.CPoint(j).y / 1e6) for j in range(o.PointCount())]
        hs = []
        for h in range(ps.HoleCount(i)):
            hh = ps.CHole(i, h); hs.append([(hh.CPoint(j).x / 1e6, hh.CPoint(j).y / 1e6) for j in range(hh.PointCount())])
        out.append(_Pg(ext, hs).buffer(0))
    return out
filled = [g for g in silks if g.GetShape() == pcbnew.SHAPE_T_POLY and g.IsFilled()]
thin_feat = []
for g in filled:
    for poly in _filled(g):
        lost = poly.area - poly.buffer(-0.075).buffer(0.075).area
        gaps = poly.buffer(0.075).buffer(-0.075).area - poly.area
        if lost > 0.01 * poly.area or gaps > 0.01 * poly.area:
            thin_feat.append((round(lost, 3), round(gaps, 3)))
check(len(thin_feat) == 0, f"Rev 8.3 filled silkscreen artwork features and gaps >= 0.15 mm on {len(filled)} filled polygons (violations = {thin_feat})")
mm_lib = [v for v in drc_viols if v.get('type') == 'lib_footprint_mismatch']
check(len(mm_lib) == 0, f"Board footprints match their libraries (lib_footprint_mismatch = {len(mm_lib)})")

shutil.rmtree(tmp_dir)
print(f"\nSUMMARY: {len(FAILS)} failures")
sys.exit(1 if FAILS else 0)
