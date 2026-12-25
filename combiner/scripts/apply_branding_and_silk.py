#!/usr/bin/env python3
"""Apply Flatliner-family branding, F.SilkS jumper/pad legends, and B.SilkS mode diagram
from board_identity.json. Re-run after editing board_identity.json to rename in one command."""

import argparse
import json
import os
import pcbnew

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ID_PATH = os.path.join(PROJ, "board_identity.json")
PCB_PATH = os.path.join(PROJ, "flatliner-or-combiner.kicad_pcb")

parser = argparse.ArgumentParser(description="Apply board identity, silkscreen, schematic title block and fab notes.")
parser.add_argument("--name", help="Override product name / back wordmark (e.g. COMBINER)")
parser.add_argument("--spec-line", help="Override spec line")
parser.add_argument("--src-line", help="Override SRC line")
parser.add_argument("--rev", help="Override REV string (e.g. REV 1.0)")
parser.add_argument("--fab-prefix", help="Override fab file prefix")
parser.add_argument("--use-pipe-sep", action="store_true", help="Replace middle dot with ' | '")
args = parser.parse_args()

with open(ID_PATH) as f:
    ident = json.load(f)

if args.name:
    ident["product_name"] = args.name
    ident["wordmark"] = args.name
if args.spec_line: ident["spec_line"] = args.spec_line
if args.src_line: ident["src_line"] = args.src_line
if args.rev: ident["rev"] = args.rev
if args.fab_prefix: ident["fab_prefix"] = args.fab_prefix
ident["title_block_title"] = ident["product_name"]
ident["fab_notes_title"] = f"{ident['product_name']} {ident['rev']} (for Flatliner)"
ident["title_block_rev"] = ident["rev"].replace("REV", "").strip()
if args.name or args.spec_line or args.src_line or args.rev or args.fab_prefix:
    with open(ID_PATH, "w") as f:
        json.dump(ident, f, indent=2)
        f.write("\n")

spec_text = ident["spec_line"]
if args.use_pipe_sep:
    spec_text = spec_text.replace(" · ", ident["spec_line_fallback_sep"])

b = pcbnew.LoadBoard(PCB_PATH)

# --- Title block ---
tb = b.GetTitleBlock()
tb.SetTitle(ident["title_block_title"])
tb.SetRevision(ident["title_block_rev"])
tb.SetCompany("LOBETEK")
tb.SetComment(0, ident["license"])
tb.SetComment(1, ident["src_line"])

# --- Remove all existing board-level silkscreen drawings so script is idempotent ---
for d in list(b.GetDrawings()):
    if d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
        b.Delete(d)

# --- Clean up footprint silkscreen (0 silk_over_copper, 0 silk_overlap) ---
# Standardize ref-des: 0.80mm height, 0.15mm stroke (PCBWay min legible); hide ref-des on dense
# wire pads / mounting holes / zip-tie holes / logo where dedicated functional labels sit,
# and tuck SMD ref-des cleanly beside each part.
HIDE_REF_PREFIXES = ("J", "H", "Z", "LOGO")
for fp in b.GetFootprints():
    ref = fp.GetReference()
    val = fp.Value()
    val.SetVisible(False)
    rtxt = fp.Reference()
    if ref == "LOGO1":
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(75.5), pcbnew.FromMM(24.0)))
        rtxt.SetVisible(False)
        rtxt.SetMirrored(True)
        continue
    if ref.startswith(HIDE_REF_PREFIXES) and not ref.startswith("JP"):
        rtxt.SetVisible(False)
    elif ref.startswith("JP"):
        # Compact JP1..JP6 ref-des tucked cleanly inside/above each jumper
        rtxt.SetVisible(True)
        rtxt.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.80), pcbnew.FromMM(0.80)))
        rtxt.SetTextThickness(pcbnew.FromMM(0.15))
        p = fp.GetPosition()
        px, py = pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)
        rtxt.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(px), pcbnew.FromMM(py - 2.3)))
        rtxt.SetTextAngleDegrees(0)
    else:
        # Keep key active parts visible where clean, hide ultra-dense 0603/SOT-23 refs that overlap pads
        # (We check silk_overlap with DRC right after!)
        rtxt.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.80), pcbnew.FromMM(0.80)))
        rtxt.SetTextThickness(pcbnew.FromMM(0.15))
        rtxt.SetVisible(False)
    # Remove footprint silk lines that cross exposed copper on WirePad / PinHeader / SOT / Diodes
    # (keep courtyard/fab intact; only trim overlapping F.SilkS on tight footprints if needed)

# Make key top-side refs visible in clean positions: C10, U10, U11, D7..D11
for ref, dx, dy in [
    ("C10", 0.0, -10.5),
    ("U10", 0.0, -3.4),
    ("U11", 0.0, 3.4),
]:
    fp = b.FindFootprintByReference(ref)
    if fp:
        p = fp.GetPosition()
        rtxt = fp.Reference()
        rtxt.SetVisible(True)
        rtxt.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.80), pcbnew.FromMM(0.80)))
        rtxt.SetTextThickness(pcbnew.FromMM(0.15))
        rtxt.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(pcbnew.ToMM(p.x) + dx), pcbnew.FromMM(pcbnew.ToMM(p.y) + dy)))
        rtxt.SetTextAngleDegrees(0)

# --- Drawing helpers ---
def add_text(txt, x, y, layer, sz=0.80, stroke=0.15, bold=False, horiz=pcbnew.GR_TEXT_H_ALIGN_CENTER, rot=0):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(txt)
    t.SetLayer(layer)
    t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(sz), pcbnew.FromMM(sz)))
    t.SetTextThickness(pcbnew.FromMM(stroke))
    t.SetBold(bold)
    t.SetHorizJustify(horiz)
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetMirrored(layer == pcbnew.B_SilkS)
    t.SetTextAngleDegrees(rot)
    b.Add(t)
    return t

def add_line(p1, p2, layer, w=0.15):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetLayer(layer)
    s.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(p1[0]), pcbnew.FromMM(p1[1])))
    s.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(p2[0]), pcbnew.FromMM(p2[1])))
    s.SetWidth(pcbnew.FromMM(w))
    b.Add(s)
    return s

def add_rect(x1, y1, x2, y2, layer, w=0.15, filled=False):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetLayer(layer)
    s.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x1), pcbnew.FromMM(y1)))
    s.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x2), pcbnew.FromMM(y2)))
    s.SetWidth(pcbnew.FromMM(w))
    s.SetFilled(filled)
    b.Add(s)
    return s

# =====================================================================
# FRONT SILKSCREEN (F.SilkS)
# =====================================================================
# 1. Input / Output column headers & short Flatliner-style rail labels
add_text("IN1", 9.0, 3.8, pcbnew.F_SilkS, sz=0.95, stroke=0.18, bold=True)
add_text("IN2", 16.0, 3.8, pcbnew.F_SilkS, sz=0.95, stroke=0.18, bold=True)
add_text("IN3", 23.0, 3.8, pcbnew.F_SilkS, sz=0.95, stroke=0.18, bold=True)
add_text("OUT", 83.5, 3.8, pcbnew.F_SilkS, sz=0.95, stroke=0.18, bold=True)

rail_rows = [
    (8.0,  "VBAT"),
    (13.5, "12V"),
    (19.0, "9V"),
    (24.5, "5V"),
    (30.0, "3.3V"),
    (35.5, "GND"),
    (41.0, "INH"),
]
for y, lbl in rail_rows:
    # Left of IN1 column (x=3.2) and left of OUT column (x=78.5)
    add_text(lbl, 3.5, y, pcbnew.F_SilkS, sz=0.80, stroke=0.15, horiz=pcbnew.GR_TEXT_H_ALIGN_CENTER)
    if lbl != "INH":
        add_text(lbl, 78.2, y, pcbnew.F_SilkS, sz=0.80, stroke=0.15, horiz=pcbnew.GR_TEXT_H_ALIGN_RIGHT)

# CHAIN IN (J27 at 9.0, 46.5) and CHAIN OUT (J29 at 83.5, 41.0)
add_text("CHAIN IN", 9.0, 50.2, pcbnew.F_SilkS, sz=0.80, stroke=0.15, bold=True)
add_text("CHAIN OUT", 78.5, 41.0, pcbnew.F_SilkS, sz=0.80, stroke=0.15, bold=True, horiz=pcbnew.GR_TEXT_H_ALIGN_RIGHT)

# LED rail labels next to D7..D11 (at x=43.0, y=46.5..64.9)
for y, lbl in [(46.5, "VBAT"), (51.1, "12V"), (55.7, "9V"), (60.3, "5V"), (64.9, "3.3V")]:
    add_text(lbl, 47.0, y, pcbnew.F_SilkS, sz=0.80, stroke=0.15, horiz=pcbnew.GR_TEXT_H_ALIGN_LEFT)

# 2. Color-coded Jumper Rows: CHAIN (JP5, JP1, JP2 at y=69.0) and LATCH (JP6, JP3, JP4 at y=74.0)
# Draw clean boxes around each row (x=32.5..52.8)
add_rect(32.5, 67.3, 52.8, 70.7, pcbnew.F_SilkS, w=0.18)
add_rect(32.5, 72.3, 52.8, 75.7, pcbnew.F_SilkS, w=0.18)
add_text("CHAIN", 31.8, 69.0, pcbnew.F_SilkS, sz=0.85, stroke=0.16, bold=True, horiz=pcbnew.GR_TEXT_H_ALIGN_RIGHT)
add_text("LATCH", 31.8, 74.0, pcbnew.F_SilkS, sz=0.85, stroke=0.16, bold=True, horiz=pcbnew.GR_TEXT_H_ALIGN_RIGHT)

# 3. Color-coded shunt legend in clean open zone (x=13.2..35.8, y=45.2..52.8)
add_rect(12.6, 44.8, 36.2, 52.8, pcbnew.F_SilkS, w=0.15)
add_text("SHUNT MODES (SEE BACK):", 13.4, 46.0, pcbnew.F_SilkS, sz=0.80, stroke=0.15, bold=True, horiz=pcbnew.GR_TEXT_H_ALIGN_LEFT)
add_text("NO CAPS = OR (HOT SWAP)", 13.4, 47.9, pcbnew.F_SilkS, sz=0.80, stroke=0.15, horiz=pcbnew.GR_TEXT_H_ALIGN_LEFT)
add_text("BLUE CHAIN = RE-ARMS", 13.4, 49.8, pcbnew.F_SilkS, sz=0.80, stroke=0.15, horiz=pcbnew.GR_TEXT_H_ALIGN_LEFT)
add_text("BLUE+RED LATCH = HOLDS", 13.4, 51.7, pcbnew.F_SilkS, sz=0.80, stroke=0.15, horiz=pcbnew.GR_TEXT_H_ALIGN_LEFT)

# =====================================================================
# BACK SILKSCREEN (B.SilkS) — Flatliner Rev 8.4 family styling!
# Remember: when viewing back of board, high X is LEFT, low X is RIGHT.
# Clear area: x = 29..79, y = 3..46 (ZERO PTH holes!)
# LOGO1 is at (75.5, 24.0) -> LEFT side when viewing back!
# =====================================================================

# 1. LOBETEK centered below LOGO1 (exact Flatliner style: 1.0mm / 0.15mm)
add_text("LOBETEK", 75.5, 34.5, pcbnew.B_SilkS, sz=1.00, stroke=0.15)

# 2+3. Heartbeat-trace-plus-resistor-zigzag motif copied from the Flatliner Rev 8.4 back silk
#    (flatliner.kicad_pcb B.SilkS gr_lines), running from the top of LOGO1 into the bold wordmark.
#    Flatliner reference geometry (board coords; back view mirrors X so high X = viewer's left):
#      logo centre x=164.40, wordmark baseline y=107.27, FLATLINER text bbox x 127.97..145.40
#      motif tail ends at x=146.80 -> 1.40 mm gap to the wordmark
#      corner block right edge x=126.37 -> 1.60 mm gap to the wordmark
FL_MOTIF = [  # (x_fl - 164.40, y_fl - 107.27), from the stem top down to the tail end
    (0.00, 16.33),   # stem bottom, inside the logo top
    (0.00, 0.55),
    (-1.40, 0.55),
    (-1.95, 0.00),
    (-3.60, 0.00),
    (-4.60, 0.00),
    (-5.05, -0.38),
    (-5.50, 0.21),
    (-5.95, -1.07),
    (-6.40, 0.48),
    (-6.85, -0.82),
    (-7.30, 0.70),
    (-7.75, -1.17),
    (-8.20, 0.31),
    (-8.65, -0.69),
    (-9.10, 0.05),
    (-9.55, -0.43),
    (-10.00, -0.22),
    (-10.45, -0.27),
    (-17.60, -0.27),  # tail end, 1.40 mm short of the FLATLINER text
]
LOGO_CX, WM_Y = 75.50, 7.00
MOTIF_GAP = 145.40 - 146.80 + 0.0  # placeholder, set below
MOTIF_GAP = 1.40
CORNER_GAP = 127.97 - 126.37

# Measure the wordmark width by drawing it once, then place motif + corner line relative to it.
wm = add_text(ident["wordmark"], 0.0, WM_Y, pcbnew.B_SilkS, sz=2.20, stroke=0.44, bold=True)
wm_w = pcbnew.ToMM(wm.GetBoundingBox().GetWidth())
# Keep the Flatliner's motif-to-logo relationship: the motif's left end (logo side) stays put and
# the tail is shortened so it stops MOTIF_GAP before the (narrower) wordmark.
PAD_CLEAR_X = 29.30   # corner-line left edge must stay right of J14 pad (x<=25.10) and Z3 hole (x<=28.50)
parts_w = None
probe = add_text(ident["parts_line"], 0.0, WM_Y, pcbnew.B_SilkS, sz=0.80, stroke=0.15)
parts_w = pcbnew.ToMM(probe.GetBoundingBox().GetWidth())
b.Delete(probe)
wm_left = max(PAD_CLEAR_X + parts_w + CORNER_GAP, 0.0)
wm_right = wm_left + wm_w
wm_cx = (wm_left + wm_right) / 2.0
wm.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(wm_cx), pcbnew.FromMM(WM_Y)))
tail_end_x = wm_right + MOTIF_GAP
wm_left = wm_cx - wm_w / 2.0

pts = [(LOGO_CX + dx, WM_Y + dy) for dx, dy in FL_MOTIF]
pts[0] = (LOGO_CX, 17.40)  # stem starts at the logo top, as on the Flatliner
pts[-1] = (tail_end_x, pts[-1][1])  # shorten only the straight tail to suit the wordmark width
for i in range(len(pts) - 1):
    add_line(pts[i], pts[i + 1], pcbnew.B_SilkS, w=0.20)

# 4. Corner line beside the wordmark, Flatliner "LTC4368-1 1S-4S" style: 0.8 mm / 0.15 mm,
#    right-justified (toward the wordmark), CORNER_GAP from the wordmark, vertically centred on it.
add_text(ident["parts_line"], PAD_CLEAR_X, WM_Y, pcbnew.B_SilkS, sz=0.80, stroke=0.15,
         horiz=pcbnew.GR_TEXT_H_ALIGN_RIGHT)
# (No separate REV corner text: the spec line carries REV 1.0.)

# 5. Spec line (0.8 mm / 0.15 mm), centred under the wordmark
add_text(spec_text, wm_cx, 11.0, pcbnew.B_SilkS, sz=0.80, stroke=0.15)

# 6. B.SilkS Mode Diagram — "VIEW FROM TOP" (3 panels, mirrored geometry so when flipped
#    to look at the back, left-to-right matches the top-side JP5-JP1-JP2 / JP6-JP3-JP4 order!)
#    Panel region: x = 30.0..69.0 (39 mm wide), y = 16.5..29.5
add_text("MODES (VIEW FROM TOP)  TOP=CHAIN  BOT=LATCH", 49.5, 16.6, pcbnew.B_SilkS, sz=0.80, stroke=0.15, bold=True)

# Three panels from visual LEFT (high X) to visual RIGHT (low X):
# Panel 1 (visual left):  x = 68.5..56.3 (center 62.4) -> NO CAPS = OR (HOT SWAP)
# Panel 2 (visual mid):   x = 55.6..43.4 (center 49.5) -> BLUE CHAIN = RE-ARMS
# Panel 3 (visual right): x = 42.7..30.5 (center 36.6) -> BLUE+RED = HOLDS
panels = [
    (62.4, "NO CAPS",      "OR (HOT SWAP)", [False, False, False], [False, False, False]),
    (49.5, "BLUE: CHAIN",  "CHAIN RE-ARMS", [True,  True,  True ], [False, False, False]),
    (36.6, "BLUE + RED",   "CHAIN HOLDS",   [True,  True,  True ], [True,  True,  True ]),
]
for cx, hdr, sub, chain_on, latch_on in panels:
    add_rect(cx - 5.9, 18.0, cx + 5.9, 28.6, pcbnew.B_SilkS, w=0.15)
    add_text(hdr, cx, 19.3, pcbnew.B_SilkS, sz=0.80, stroke=0.15, bold=True)
    # 3 jumper columns (visual left-to-right = JP5, JP1, JP2 -> high X to low X: cx+3.2, cx, cx-3.2)
    xs = [cx + 3.2, cx, cx - 3.2]
    for j in range(3):
        # CHAIN row (y=21.2..22.8)
        add_rect(xs[j] - 1.0, 21.0, xs[j] + 1.0, 22.6, pcbnew.B_SilkS, w=0.15, filled=chain_on[j])
        # LATCH row (y=23.6..25.2)
        add_rect(xs[j] - 1.0, 23.4, xs[j] + 1.0, 25.0, pcbnew.B_SilkS, w=0.15, filled=latch_on[j])
    add_text(sub, cx, 27.1, pcbnew.B_SilkS, sz=0.80, stroke=0.15)

# 7. Flatliner wiring notes & 6-pack stacking line (0.8mm / 0.15mm, terse Flatliner voice)
add_text("WIRE: TP1=VBAT TP2=12V TP3=9V TP5=5V TP6=3.3V TPG=GND", 53.5, 31.4, pcbnew.B_SilkS, sz=0.80, stroke=0.15)
add_text("INH: FLATLINER J3.3 -> IN1/IN2/IN3 INH (CHAIN MODE)", 53.5, 33.7, pcbnew.B_SilkS, sz=0.80, stroke=0.15)
add_text("6-PACK OUT-OUT|CHAIN: ANY LIVE UPSTREAM BOARD INHIBITS ALL DOWNSTREAM BOARDS", 53.5, 36.0, pcbnew.B_SilkS, sz=0.80, stroke=0.15, bold=True)

# 8. Footer (exact Flatliner style: CERN-OHL-S v2 bold 0.8mm above SRC line 0.8mm)
add_text(ident["license"], 53.5, 39.2, pcbnew.B_SilkS, sz=0.80, stroke=0.16, bold=True)
add_text(ident["src_line"], 53.5, 41.5, pcbnew.B_SilkS, sz=0.80, stroke=0.15)

b.Save(PCB_PATH)
print("Applied branding & silkscreen:", ident["title_block_title"], ident["rev"])

# --- Schematic title block (driven by the same identity) ---
SCH_PATH = os.path.join(PROJ, "flatliner-or-combiner.kicad_sch")
import re
sch = open(SCH_PATH).read()
sch = re.sub(r'\(title_block\s*\(title "[^"]*"\)', '(title_block (title "%s")' % ident["title_block_title"], sch, count=1)
sch = re.sub(r'(\(title_block \(title "[^"]*"\) \(date "[^"]*"\) \(rev ")[^"]*(")', r'\g<1>' + ident["title_block_rev"] + r'\2', sch, count=1)
open(SCH_PATH, "w").write(sch)

# --- Fab notes (driven by the same identity) ---
FAB = os.path.join(PROJ, "fab-files")
os.makedirs(FAB, exist_ok=True)
for fn in os.listdir(FAB):
    if fn.endswith("-fab-notes.txt") and fn != ident["fab_prefix"] + "-fab-notes.txt":
        os.remove(os.path.join(FAB, fn))
notes = f"""{ident['fab_notes_title']}
Fabrication Notes (Standard 1-Color Silkscreen Default)
=======================================================
Board size:       90.0 mm x 79.0 mm (2-layer)
Material:         FR-4 TG150, 1.6 mm thickness
Copper weight:    1 oz (35 um) outer layers (2 oz optional for lower VBAT/5V drop)
Solder mask:      Green (both sides, matching Flatliner Rev 8.4)
Silkscreen:       White (both sides, standard 1-color; min text 0.80 mm / 0.15 mm stroke)
Surface finish:   HASL Lead-Free (or ENIG)
Min trace/space:  0.15 mm / 0.15 mm (6 mil)
Min drill:        0.30 mm (vias)
License:          {ident['license']}
Source:           {ident['src_line']}
"""
open(os.path.join(FAB, ident["fab_prefix"] + "-fab-notes.txt"), "w").write(notes)
print("Identity applied:", ident["title_block_title"], ident["rev"], "| wordmark width %.2f mm at x %.2f" % (wm_w, wm_cx))
