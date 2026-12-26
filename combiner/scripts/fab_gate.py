#!/usr/bin/env python3
"""Honest pre-fab gate runner for Flatliner OR Combiner (4-layer 1 oz, <=100x100 mm, rounded corners + internal slots)."""
import sys, os, re, json, math, subprocess
from collections import Counter, defaultdict
import pcbnew

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB  = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "flatliner-or-combiner.kicad_pcb")
SCH  = os.path.splitext(PCB)[0] + ".kicad_sch"
to_mm = pcbnew.ToMM

results = []
def gate(name, ok, detail):
    results.append((name, ok, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")

b = pcbnew.LoadBoard(PCB)

# --- GATE 1 & 2: Edge.Cuts closed loops (outer + internal cutouts) & <= 100 x 100 mm bounding box ---
edge_shapes = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
adj = defaultdict(list)
xs, ys = [], []
def qpt(pt): return (round(to_mm(pt.x), 2), round(to_mm(pt.y), 2))
for d in edge_shapes:
    p1, p2 = qpt(d.GetStart()), qpt(d.GetEnd())
    adj[p1].append(p2); adj[p2].append(p1)
    xs.extend([p1[0], p2[0]]); ys.extend([p1[1], p2[1]])
    if d.GetShape() == pcbnew.SHAPE_T_ARC:
        pm = qpt(d.GetArcMid()); xs.append(pm[0]); ys.append(pm[1])
# Count connected closed loops (every vertex degree == 2)
bad_verts = [v for v, nb in adj.items() if len(nb) != 2]
visited = set(); loops = 0
for v in adj:
    if v in visited: continue
    loops += 1; stack = [v]
    while stack:
        u = stack.pop()
        if u in visited: continue
        visited.add(u)
        for w in adj[u]:
            if w not in visited: stack.append(w)
bw = max(xs) - min(xs) if xs else 0.0
bh = max(ys) - min(ys) if ys else 0.0
gate("Outline closed (outer + cutouts)", len(bad_verts) == 0 and loops >= 1,
     f"{loops} closed loop(s) (1 outer + {loops-1} internal cutouts), {len(bad_verts)} open vertices")
gate("Board size <= 100 x 100 mm", bw <= 100.0 and bh <= 100.0 and bw > 0 and bh > 0,
     f"{bw:.2f} x {bh:.2f} mm (PCBWay <=100x100 mm band)")

# --- GATE 3: 4-layer 1 oz stackup & single-sided SMD (F.Cu only) ---
cu_count = b.GetCopperLayerCount()
b_smds = [fp.GetReference() for fp in b.GetFootprints() if (fp.GetAttributes() & pcbnew.FP_SMD) and fp.IsFlipped()]
f_smds = [fp.GetReference() for fp in b.GetFootprints() if (fp.GetAttributes() & pcbnew.FP_SMD) and not fp.IsFlipped()]
pcb_txt = open(PCB).read()
cu_thks = re.findall(r"\(layer \"(?:F|In1|In2|B)\.Cu\"\s*\(type \"copper\"\)\s*\(thickness ([0-9.]+)\)", pcb_txt)
all_1oz = len(cu_thks) == 4 and all(abs(float(x) - 0.035) < 0.002 for x in cu_thks)
gate("4-layer 1oz stackup & F.Cu-only SMD", cu_count == 4 and all_1oz and len(b_smds) == 0,
     f"layers={cu_count}, cu_thks={cu_thks}, F.Cu SMDs={len(f_smds)}, B.Cu SMDs={len(b_smds)}")

# --- GATE 4: Fitted placement count <= 99 (6 boards < 600) & THT joints <= 16/board (6 boards <= 100 PCBWay tier) ---
NON_PLACED_PREFIXES = ("H", "Z", "LOGO")
fitted = []
tht_joints = 0
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if any(ref.startswith(p) for p in NON_PLACED_PREFIXES): continue
    if re.match(r"^J\d+$", ref): continue  # Wire pads J1-J29 (not placed)
    if fp.IsDNP(): continue  # DNP parts are not placed
    if fp.IsExcludedFromBOM(): continue  # copper solder jumper JP7 is not a fitted part
    fitted.append(ref)
    if not (fp.GetAttributes() & pcbnew.FP_SMD):
        tht_joints += sum(1 for p in fp.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH)
smd_fitted = sum(1 for ref in fitted if (b.FindFootprintByReference(ref).GetAttributes() & pcbnew.FP_SMD))
gate("Fitted placements & THT tier (6 boards)", len(fitted) <= 99 and 6 * len(fitted) <= 600 and 6 * tht_joints <= 100,
     f"{len(fitted)} fitted ({smd_fitted} SMD + {len(fitted)-smd_fitted} THT; 6 boards = {6*len(fitted)} <= 600), {tht_joints} THT joints/board (6 boards = {6*tht_joints} <= 100)")

# --- GATE 5: KiCad ERC (0 errors) ---
erc_rpt = "/tmp/fab_gate_erc.rpt"
subprocess.run(["kicad-cli", "sch", "erc", "--severity-all", "-o", erc_rpt, SCH], capture_output=True)
erc_txt = open(erc_rpt).read() if os.path.exists(erc_rpt) else ""
erc_m = re.search(r"ERC messages:\s*(\d+)\s*Errors\s*(\d+)\s*Warnings\s*(\d+)", erc_txt)
erc_err = int(erc_m.group(2)) if erc_m else -1
erc_warn = int(erc_m.group(3)) if erc_m else -1
gate("KiCad ERC", erc_err == 0, f"errors={erc_err}, warnings={erc_warn}")

# --- GATE 6: KiCad DRC (--schematic-parity: 0 errors, 0 unconnected, 0 dangling, 0 isolated, 0 silk warnings) ---
drc_rpt = "/tmp/fab_gate_drc.rpt"
subprocess.run(["kicad-cli", "pcb", "drc", "--schematic-parity", "-o", drc_rpt, PCB], capture_output=True)
drc_txt = open(drc_rpt).read()
drc_cats = Counter(l.split("]")[0]+"]" for l in drc_txt.splitlines() if l.startswith("["))
err_lines = [l for l in drc_txt.splitlines() if "; error" in l]
unconn_m = re.search(r"Found (\d+) unconnected pads", drc_txt)
unconn = int(unconn_m.group(1)) if unconn_m else -1
dangling = drc_cats["[track_dangling]"] + drc_cats["[via_dangling]"]
silk_w = drc_cats["[silk_over_copper]"] + drc_cats["[silk_overlap]"] + drc_cats["[silk_edge_clearance]"] + drc_cats["[text_height]"]
iso = drc_cats["[isolated_copper]"]
drc_ok = (len(err_lines) == 0 and unconn == 0 and dangling == 0 and iso == 0 and silk_w == 0)
gate("KiCad DRC + schematic parity", drc_ok,
     f"errors={len(err_lines)}, unconnected={unconn}, dangling={dangling}, isolated={iso}, silk_warnings={silk_w}, lib_fp_mismatch={drc_cats['[lib_footprint_mismatch]']}")

# --- GATE 7: IPC-2221 10C rise power copper check (1 oz outer/inner) ---
# Check that every locked outer VBAT bus >= 2.40 mm, outer 5V bus >= 2.04 mm, and In1/In2 planes are intact single-island pours
in1_polys = [z.GetFilledPolysList(pcbnew.In1_Cu).OutlineCount() for z in b.Zones() if z.GetLayer()==pcbnew.In1_Cu and not z.GetIsRuleArea()]
in2_info = {z.GetNetname(): (z.GetFilledPolysList(pcbnew.In2_Cu).OutlineCount(), round(z.GetFilledPolysList(pcbnew.In2_Cu).Area()/1e12,1)) for z in b.Zones() if z.GetLayer()==pcbnew.In2_Cu and not z.GetIsRuleArea()}
in_trks = Counter(b.GetLayerName(t.GetLayer()) for t in b.GetTracks() if not isinstance(t, pcbnew.PCB_VIA))
vbat_min = min((to_mm(t.GetWidth()) for t in b.GetTracks() if not isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() in ("IN2_VBAT","IN3_VBAT")), default=0.0)
five_bus_max = {n: max((to_mm(t.GetWidth()) for t in b.GetTracks() if not isinstance(t, pcbnew.PCB_VIA) and t.GetNetname()==n), default=0.0) for n in ("IN1_5V","IN2_5V","IN3_5V")}
pwr_ok = (in1_polys == [1] and all(v[0]==1 for v in in2_info.values()) and in_trks["In1.Cu"]==0 and in_trks["In2.Cu"]==0 and vbat_min >= 2.40 and all(w >= 2.04 for w in five_bus_max.values()))
gate("IPC-2221 4L 1oz power copper", pwr_ok,
     f"In1_tracks={in_trks['In1.Cu']}, In2_tracks={in_trks['In2.Cu']}, VBAT_bus_min={vbat_min:.2f}mm, 5V_bus={five_bus_max}, In2_planes={in2_info}")

# --- GATE 8: BOM / MPN completeness (checks fab-files/combiner-rev1.0-bom.csv against fitted parts) ---
import csv
bom_path = os.path.join(BASE, "fab-files", "combiner-rev1.0-bom.csv")
mpn_by_ref = {}
if os.path.exists(bom_path):
    with open(bom_path) as f:
        for row in csv.DictReader(f):
            refs = [r.strip() for r in (row.get("Designator") or row.get("Reference") or "").split(",") if r.strip()]
            mpn = (row.get("MPN") or row.get("Manufacturer Part Number") or row.get("Part") or "").strip()
            for r in refs: mpn_by_ref[r] = mpn
missing_mpn = sorted(r for r in fitted if not mpn_by_ref.get(r) or any(k in mpn_by_ref.get(r,"").upper() for k in ("TBD","NONE","N/A","MISSING","CHOOSE")))
gate("BOM / MPN completeness", len(missing_mpn) == 0,
     f"all {len(fitted)} fitted parts have MPN" if not missing_mpn else f"missing/TBD MPN on: {missing_mpn}")
passed = sum(1 for _, ok, _ in results if ok)
print(f"\nSUMMARY: {passed}/{len(results)} gates PASS")
sys.exit(0 if passed == len(results) else 1)