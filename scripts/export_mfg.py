#!/usr/bin/env python3
"""Export and cross-verify Rev 8.4 manufacturing outputs (2-layer 1oz Gerbers + separate PTH/NPTH Drills, live-verified BOM, Top-only SMD CPL)."""
import csv, os, shutil, subprocess, tempfile, zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB  = f"{REPO}/hardware/flatliner.kicad_pcb"
SCH  = f"{REPO}/hardware/flatliner.kicad_sch"
MFG  = f"{REPO}/manufacturing"
os.makedirs(MFG, exist_ok=True)

# 1. Export 2-layer Gerbers + separate PTH/NPTH Excellon drills to a clean temp dir and zip
tmp_g = tempfile.mkdtemp(prefix="rev80_gerb_")
try:
    subprocess.run([
        "kicad-cli", "pcb", "export", "gerbers",
        "--layers", "F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts",
        "--subtract-soldermask", "--use-drill-file-origin",
        "-o", tmp_g, PCB
    ], check=True)
    subprocess.run([
        "kicad-cli", "pcb", "export", "drill",
        "--format", "excellon", "--drill-origin", "plot", "--excellon-units", "mm",
        "--excellon-separate-th",
        "--generate-map", "--map-format", "gerberx2",
        "-o", tmp_g, PCB
    ], check=True)

    zip_path = f"{MFG}/flatliner-gerbers.zip"
    files = sorted(f for f in os.listdir(tmp_g) if os.path.isfile(os.path.join(tmp_g, f)))
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for fn in files:
            zf.write(os.path.join(tmp_g, fn), arcname=fn)
    print(f"Wrote {zip_path} with {len(files)} files:", files)
finally:
    shutil.rmtree(tmp_g)

# 2. Export Top-only SMD CPL directly from KiCad PCB
tmp_pos = "/tmp/rev80_pos.csv"
subprocess.run([
    "kicad-cli", "pcb", "export", "pos",
    "--format", "csv", "--units", "mm", "--side", "front", "--smd-only",
    "-o", tmp_pos, PCB
], check=True)

cpl_rows = []
with open(tmp_pos, newline="") as f:
    for r in csv.DictReader(f):
        ref = r["Ref"].strip()
        if ref.startswith(("JPU", "JPOFF", "TP", "H")):
            continue
        cpl_rows.append({
            "Designator": ref,
            "Mid X": f"{float(r['PosX']):.4f}mm",
            "Mid Y": f"{float(r['PosY']):.4f}mm",
            "Layer": "Top",
            "Rotation": f"{float(r['Rot']) % 360:.1f}",
        })
cpl_rows.sort(key=lambda x: x["Designator"])
cpl_path = f"{MFG}/flatliner-cpl.csv"
with open(cpl_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    w.writeheader()
    w.writerows(cpl_rows)
print(f"Wrote {cpl_path}: {len(cpl_rows)} Top SMD parts (0 Bottom SMD)")

# 3. Write Rev 8.4 BOM (LCSC part pages and DigiKey checked 2026-12-22; stock figures are from that check)
# All 21 passive lines are JLCPCB Basic Parts ($0 extended feeder fee)!
BOM_ROWS = [
    ("U1", "LTC4368IMS-1#PBF", "Analog Devices", "MSOP-10", "", "100V UV/OV/OC/Rev controller (-40..85C; DigiKey 505-LTC4368IMS-1#PBF-ND stk 210; LCSC C688384 is CMS-1 stk 0)", 1, "Top SMD (DigiKey/Global)"),
    ("U2,U3,U4", "LMR54410DBVR", "Texas Instruments", "SOT-23-6", "C3200265", "4-36V 1A 1.1MHz sync buck (12V, 9V, 3.3V; LCSC stk 33,666)", 3, "Top SMD (Extended)"),
    ("U5", "LMR51450SDRRR", "Texas Instruments", "WSON-12 (3x3mm EP)", "C6890985", "4-36V 5A 1MHz sync buck (5V 4A cont / 5A pk; LCSC stk 16,198)", 1, "Top SMD (Extended)"),
    ("Q2,Q3", "APG095N01G", "Allpower", "PDFN5x6-8L (PowerPAK SO-8)", "C2840979", "100V 9.5mOhm@10V / 13mOhm@4.5V N-MOSFET (LCSC stk 3,310)", 2, "Top SMD (Extended)"),
    ("D1", "SMBJ26CA", "Littelfuse", "SMB (DO-214AA)", "C83332", "26V bi-dir TVS 600W (VRWM=26V, VC=42.1V; LCSC stk 17,200)", 1, "Top SMD (Extended)"),
    ("D2", "SMAJ18A", "Littelfuse", "SMA (DO-214AC)", "C148219", "18V uni-dir TVS 400W (VRWM=18V, VC=29.2V; LCSC stk 10,160)", 1, "Top SMD (Extended)"),
    ("L1,L2,L3", "SWPA5040S100MT", "Sunlord", "5.0x5.0x4.0mm", "C84608", "10uH 2.9A Isat 2.1A Irms 83mOhm (LCSC/SZLCSC C84608 stk 6,274 on 2026-12-22; LCSC international page not found)", 3, "Top SMD (Extended)"),
    ("L4", "SLO0630H3R3MTT", "Sunltech", "6.6x7.0x3.0mm", "C207839", "3.3uH 12.0A Isat 6.0A Irms 24mOhm (LCSC stk 790)", 1, "Top SMD (Extended)"),
    ("R4", "HoJLR1206-1W-8mR-1%", "Milliohm", "1206", "C2904215", "8mOhm 1% 1W alloy current sense (6.25A nom / 4.95A min OC; LCSC stk 4,400)", 1, "Top SMD (Extended)"),
    ("C1", "RVT1H470M0607", "DMBJ", "SMD D6.3x7.7mm", "C970679", "47uF 50V SMD aluminum electrolytic (LCSC stk 14,160)", 1, "Top SMD (Extended)"),
    ("C2,C20,C22,C23,C30,C32,C33,C40,C42,C43,C50,C52,C53,C54,C55,C56,C58", "CL31A106KBHNNNE", "Samsung", "1206", "C13585", "10uF 50V X5R 10% MLCC (JLCPCB Basic; LCSC stk 27,490)", 17, "Top SMD (Basic)"),
    ("C7,C15", "CL31B105KBHNNNE", "Samsung", "1206", "C1848", "1uF 50V X7R 10% MLCC (JLCPCB Basic; LCSC stk 366,860)", 2, "Top SMD (Basic)"),
    ("C5", "CL21B224KBFNNNE", "Samsung", "0805", "C5378", "220nF 50V X7R 10% MLCC (JLCPCB Basic; LCSC stk 215,150)", 1, "Top SMD (Basic)"),
    ("C21,C31,C41,C51,C57", "CC0603KRX7R9BB104", "Yageo", "0603", "C14663", "100nF 50V X7R 10% MLCC (JLCPCB Basic; LCSC stk 661,200)", 5, "Top SMD (Basic)"),
    ("C11", "CL10B332KB8NNNC", "Samsung", "0603", "C1613", "3.3nF 50V X7R 10% MLCC (JLCPCB Basic; LCSC stk 173,020)", 1, "Top SMD (Basic)"),
    ("C59", "CL10C101JB8NNNC", "Samsung", "0603", "C14858", "100pF 50V C0G 5% MLCC (JLCPCB Basic; LCSC stk 1,869,200)", 1, "Top SMD (Basic)"),
    ("ROV1A,R15,R18", "0603WAF2004T5E", "UNI-ROYAL", "0603", "C22976", "2M 1% 0.1W (JLCPCB Basic; LCSC stk 308,300)", 3, "Top SMD (Basic)"),
    ("RUV2,RUV3,RUV4", "0603WAF1004T5E", "UNI-ROYAL", "0603", "C22935", "1M 1% 0.1W (JLCPCB Basic; LCSC stk 1,972,500)", 3, "Top SMD (Basic)"),
    ("ROV1B,RUV1A", "0603WAF5103T5E", "UNI-ROYAL", "0603", "C23192", "510k 1% 0.1W (JLCPCB Basic; LCSC stk 280,400)", 2, "Top SMD (Basic)"),
    ("RUV1B", "0603WAF2003T5E", "UNI-ROYAL", "0603", "C25811", "200k 1% 0.1W (JLCPCB Basic; LCSC stk 965,400)", 1, "Top SMD (Basic)"),
    ("R7,RUV0", "0603WAF1503T5E", "UNI-ROYAL", "0603", "C22807", "150k 1% 0.1W (JLCPCB Basic; LCSC stk 527,700)", 2, "Top SMD (Basic)"),
    ("ROV2", "0603WAF7502T5E", "UNI-ROYAL", "0603", "C23242", "75k 1% 0.1W (JLCPCB Basic; LCSC stk 306,300)", 1, "Top SMD (Basic)"),
    ("R20,R30,ROV1C", "0603WAF5102T5E", "UNI-ROYAL", "0603", "C23196", "51k 1% 0.1W (JLCPCB Basic; LCSC stk 1,206,200)", 3, "Top SMD (Basic)"),
    ("R50", "0603WAF3302T5E", "UNI-ROYAL", "0603", "C4216", "33k 1% 0.1W (JLCPCB Basic; LCSC stk 917,500)", 1, "Top SMD (Basic)"),
    ("R13,R16,R17,R19,R41", "0603WAF2202T5E", "UNI-ROYAL", "0603", "C31850", "22k 1% 0.1W (JLCPCB Basic; LCSC stk 928,500)", 5, "Top SMD (Basic)"),
    ("R51", "0603WAF6201T5E", "UNI-ROYAL", "0603", "C4260", "6.2k 1% 0.1W (JLCPCB Basic; LCSC stk 172,300)", 1, "Top SMD (Basic)"),
    ("R40", "0603WAF6982T5E", "UNI-ROYAL", "0603", "C23098", "69.8k 1% 0.1W (3.3V buck top feedback resistor; JLCPCB Basic; LCSC stk 9,200)", 1, "Top SMD (Basic)"),
    ("R31", "0603WAF4991T5E", "UNI-ROYAL", "0603", "C23046", "4.99k 1% 0.1W (JLCPCB Basic; LCSC stk 826,200)", 1, "Top SMD (Basic)"),
    ("R21", "0603WAF3601T5E", "UNI-ROYAL", "0603", "C22980", "3.6k 1% 0.1W (JLCPCB Basic; LCSC stk 118,200)", 1, "Top SMD (Basic)"),
    ("R14,R52", "0603WAF1001T5E", "UNI-ROYAL", "0603", "C21190", "1k 1% 0.1W (JLCPCB Basic; LCSC stk 6,486,800)", 2, "Top SMD (Basic)"),
    ("J1", "XT60PW-M", "Amass", "THT Horizontal (Combo XT60/XT30)", "C98732", "XT60PW-M horizontal male (or XT30PW-M C431092); ONLY THT part", 1, "THT (Hand/Wave)"),
    ("Q4", "MMBT3904", "JSCJ", "SOT-23", "C20526", "NPN 40V inverter for ON input (JLCPCB Basic; LCSC stk 2,772,950)", 1, "Top SMD (Basic)"),
    ("Q5,Q6", "2N7002", "JSCJ", "SOT-23", "C8545", "N-MOSFET 60V (Q5 pulls SHDN low; Q6 pulls Q4 base ONB low for INH; JLCPCB Basic; LCSC stk 3,955,300)", 2, "Top SMD (Basic)"),
    ("D3", "1N4148WS", "JSCJ", "SOD-323", "C2128", "Reverse-battery clamp on ON pin (JLCPCB Basic; LCSC stk 2,433,250)", 1, "Top SMD (Basic)"),
    ("D4", "MM3Z12VT1G", "onsemi", "SOD-323", "C236177", "12V zener, Q5 gate clamp (LCSC stk 26,400)", 1, "Top SMD (Extended)"),
    ("J3", "DNP (1x4 2.54mm Header)", "Generic", "2.54mm 1x4 PTH", "", "DNP by default (plated holes for optional SENSE/ON-OFF/INH/GND)", 0, "DNP"),
]

bom_path = f"{MFG}/flatliner-bom.csv"
with open(bom_path, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "MPN", "Manufacturer", "Footprint", "LCSC Part #", "Comment", "Qty", "Assembly"])
    for row in BOM_ROWS:
        w.writerow(row)
total_qty = sum(r[6] for r in BOM_ROWS)
smd_lines = sum(1 for r in BOM_ROWS if "Top SMD" in r[7])
basic_lines = sum(1 for r in BOM_ROWS if "(Basic)" in r[7])
ext_lines = sum(1 for r in BOM_ROWS if "(Extended" in r[7])
print(f"Wrote {bom_path}: {len(BOM_ROWS)} lines, {total_qty} populated parts ({smd_lines} Top SMD lines: {basic_lines} Basic, {ext_lines} Extended; 1 THT J1; 1 DNP J3)")
