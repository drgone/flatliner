#!/usr/bin/env python3
"""Generate low-cost 2-layer 1oz one-sided Top SMD KiCad 9 PCB for Flatliner, the LTC4368-1 1S-4S LiPo cutoff board (Rev 8.3).
74.0 x 35.8 mm (X=100..174, Y=105.6..141.4, 3.0 mm rounded corners) = 2,649 mm^2 (under 100x100mm $2 PCB tier).
Stackup: 2-layer FR4, 1.6mm, 1oz F.Cu / 1oz B.Cu (solid GND return plane), green soldermask, Lead-Free HASL.
Assembly: 100% one-sided Top SMD (+ J1 THT XT60PW-M; J3 DNP header).
Layout: SMD parts grouped in a centred protective band behind the XT60 (Y=123.0 axis), with all tallest
parts (C1, L1-L4) strictly inside the 15.5 mm XT60 body shadow and >= 6 mm clear border to both long edges.
"""
import math, os, re, uuid

FP_DIR = "/usr/share/kicad/footprints"
LOCAL_FP_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hardware")
OUT_PCB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hardware", "flatliner.kicad_pcb")

def uid(seed):
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"ltc4368-4s-xt60.v82b.74x46.{seed}"))

NET_MAP = {
    "": "",
    "GND": "GND",
    "VIN": "/VIN",
    "FET_MID": "/FET_MID",
    "SENSE": "/SENSE",
    "VOUT": "/VOUT",
    "VOUT_TEL": "/VOUT_TEL",
    "GATE": "/GATE",
    "SHDN": "/SHDN",
    "ON": "/ON",
    "ONB": "/ONB",
    "JPOFF": "/JPOFF",
    "QG": "/QG",
    "UVT3": "Net-(JPU3-A)",
    "UVT2": "Net-(JPU2-A)",
    "UVT1": "Net-(JPU1-A)",
    "UVM1": "Net-(RUV1A-Pad2)",
    "UV": "/UV",
    "OVM1": "Net-(ROV1A-Pad2)",
    "OVM2": "Net-(ROV1B-Pad2)",
    "OV": "/OV",
    "RETRY": "Net-(U1-RETRY)",
    "SNUB": "Net-(C11-Pad1)",
    "12V": "/12V",
    "9V": "/9V",
    "5V": "/5V",
    "3V3": "/3V3",
    "SW_12V": "/SW_12V",
    "SW_9V": "/SW_9V",
    "SW_3V3": "/SW_3V3",
    "SW_5V": "/SW_5V",
    "CB_12V": "Net-(U2-CB)",
    "CB_9V": "Net-(U3-CB)",
    "CB_3V3": "Net-(U4-CB)",
    "BOOT_5V": "Net-(U5-BOOT)",
    "FB_12V": "/FB_12V",
    "FB_9V": "/FB_9V",
    "FB_3V3": "/FB_3V3",
    "FB_5V": "/FB_5V",
    "FF_5V": "Net-(C59-Pad1)",
    "NC_U1_7": "unconnected-(U1-~{FAULT}-Pad7)",
    "NC_U5_5": "unconnected-(U5-PG-Pad5)",
}
NET_LIST = list(NET_MAP.values())
NET_ID = {k: i for i, k in enumerate(NET_MAP.keys())}

def load_fp(lib_name, fp_name, ref, val, x, y, rot=0, pad_nets=None, hide_val=True, hide_ref=True, solid_pads=None):
    path = os.path.join(LOCAL_FP_DIR if lib_name == "ltc4368" else FP_DIR, f"{lib_name}.pretty", f"{fp_name}.kicad_mod")
    with open(path) as f:
        txt = f.read().strip()

    txt = re.sub(r'^\(footprint\s+"[^"]+"', f'(footprint "{lib_name}:{fp_name}"', txt, count=1)
    txt = re.sub(r'\n\t\(version [^\)]+\)', '', txt)
    txt = re.sub(r'\n\t\(generator [^\)]+\)', '', txt)
    txt = re.sub(r'\n\t\(generator_version [^\)]+\)', '', txt)
    txt = re.sub(r'\n\t\(embedded_fonts [^\)]+\)', '', txt)

    layer_tag = '(layer "F.Cu")'
    at_str = f"(at {x} {y})" if rot == 0 else f"(at {x} {y} {rot})"
    txt = txt.replace(layer_tag, f'{layer_tag}\n\t(uuid "{uid("fp." + ref)}")\n\t{at_str}', 1)

    def repl_ref(m):
        blk = m.group(0).replace('"REF**"', f'"{ref}"', 1)
        if hide_ref and "(hide yes)" not in blk:
            blk = blk.replace('(layer "F.SilkS")', '(layer "F.SilkS")\n\t\t(hide yes)', 1)
        return blk
    txt = re.sub(r'\(property "Reference" "REF\*\*".*?\n\t\)', repl_ref, txt, count=1, flags=re.S)

    def repl_val(m):
        blk = re.sub(r'\(property "Value" "[^"]*"', f'(property "Value" "{val}"', m.group(0), count=1)
        if hide_val and "(hide yes)" not in blk:
            blk = blk.replace('(layer "F.Fab")', '(layer "F.Fab")\n\t\t(hide yes)', 1)
        return blk
    txt = re.sub(r'\(property "Value" "[^"]*".*?\n\t\)', repl_val, txt, count=1, flags=re.S)

    pad_positions = {}
    rad = math.radians(rot)
    cos_r, sin_r = math.cos(rad), math.sin(rad)

    def proc_pad(m):
        blk = m.group(0)
        pnum = m.group(1)
        am = re.search(r'\(at\s+([\d.\-]+)\s+([\d.\-]+)(?:\s+([\d.\-]+))?\)', blk)
        if am:
            px, py = float(am.group(1)), float(am.group(2))
            gx = x + px * cos_r + py * sin_r
            gy = y - px * sin_r + py * cos_r
            pad_positions[pnum] = (round(gx, 4), round(gy, 4))
            if rot != 0:
                pr = float(am.group(3)) if am.group(3) else 0.0
                nr = (pr + rot) % 360
                if abs(nr - round(nr)) < 1e-6:
                    nr = int(round(nr))
                blk = blk[:am.start()] + f'(at {px} {py} {nr})' + blk[am.end():]
        if pad_nets and pnum in pad_nets:
            nk = pad_nets[pnum]
            nstr = f'(net {NET_ID[nk]} "{NET_MAP[nk]}")'
            blk = blk[:-1] + f'\t{nstr}\n\t)'
        if solid_pads and pnum in solid_pads:
            blk = blk[:-1] + '\t(zone_connect 2)\n\t)'
        return blk

    txt = re.sub(r'\(pad "([^"]*)" (?:[^\n]*\n(?:\t\t[^\n]*\n)*?\t\)|[^\n]*\))', proc_pad, txt)
    return "\t" + txt.replace("\n", "\n\t"), pad_positions

COMPONENTS = [
    # 4x M3 non-plated mounting slots 3.2 x 6.0 mm, long axis horizontal (along the 74 mm edges),
    # one near each corner, mirrored about X=137.0 and Y=123.0
    ("ltc4368", "MountingSlot_3.2x6.0mm_M3_NPTH", "H1", "M3 slot 3.2x6.0", 105.0, 109.2, 90, {}, None),
    ("ltc4368", "MountingSlot_3.2x6.0mm_M3_NPTH", "H2", "M3 slot 3.2x6.0", 105.0, 137.8, 90, {}, None),
    ("ltc4368", "MountingSlot_3.2x6.0mm_M3_NPTH", "H3", "M3 slot 3.2x6.0", 169.0, 109.2, 90, {}, None),
    ("ltc4368", "MountingSlot_3.2x6.0mm_M3_NPTH", "H4", "M3 slot 3.2x6.0", 169.0, 137.8, 90, {}, None),

    # J1: XT60PW-M / XT30PW-M Combo horizontal, centred on board axis Y=123.0
    ("ltc4368", "AMASS_XT60PW-M_XT30PW-M_Combo_Horizontal", "J1", "XT60/XT30PW-M", 116.46, 126.6, 90,
     {"1": "GND", "2": "VIN"}, ["1", "2"]),

    # J3: 3-pin DNP telemetry & ON input header
    ("Connector_PinHeader_2.54mm", "PinHeader_1x03_P2.54mm_Vertical", "J3", "DNP 1x3", 121.6, 120.0, 0,
     {"1": "VOUT_TEL", "2": "ON", "3": "GND"}, None),

    # === INPUT SURGE & HIGH-CURRENT PROTECTION SPINE (Y=110.8) ===
    ("Diode_SMD", "D_SMB", "D1", "SMBJ26CA", 112.3, 110.8, 270, {"1": "GND", "2": "VIN"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric", "C7",  "1uF 50V", 116.8, 110.8, 270, {"1": "GND", "2": "VIN"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric", "C15", "1uF 50V", 119.2, 110.8, 270, {"1": "GND", "2": "VIN"}, ["1", "2"]),

    ("Package_SO", "PowerPAK_SO-8_Single", "Q2", "APG095N01G", 125.0, 110.8, 180,
     {"1": "FET_MID", "2": "FET_MID", "3": "FET_MID", "4": "GATE", "5": "VIN"}, ["1", "2", "3", "5"]),
    ("Package_SO", "PowerPAK_SO-8_Single", "Q3", "APG095N01G", 133.0, 110.8, 0,
     {"1": "FET_MID", "2": "FET_MID", "3": "FET_MID", "4": "GATE", "5": "SENSE"}, ["1", "2", "3", "5"]),
    ("Resistor_SMD", "R_1206_3216Metric", "R4", "8mOhm 1% 1W", 139.6, 110.8, 0,
     {"1": "SENSE", "2": "VOUT"}, ["1", "2"]),

    # VOUT surge clamp & bulk: D2/C2 right next to R4; C1 (7.7 mm tall) INSIDE XT60 shadow
    ("Diode_SMD", "D_SMA", "D2", "SMAJ18A", 145.8, 108.5, 0, {"1": "VOUT", "2": "GND"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric", "C2", "10uF 50V", 145.8, 111.5, 0, {"1": "VOUT", "2": "GND"}, ["1", "2"]),
    ("Capacitor_SMD", "CP_Elec_6.3x7.7", "C1", "47uF 50V", 141.6, 119.0, 0, {"1": "VOUT", "2": "GND"}, ["1", "2"]),

    # === LTC4368 CONTROLLER, DIVIDERS & JUMPERS ===
    ("ltc4368", "MSOP-10_3x3mm_P0.5mm_MaskWeb", "U1", "LTC4368IMS-1", 128.8, 119.2, 0,
     {"1": "VIN", "2": "UV", "3": "OV", "4": "RETRY", "5": "GND",
      "6": "SHDN", "7": "NC_U1_7", "8": "VOUT", "9": "SENSE", "10": "GATE"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "ROV1A", "2M",   122.3, 115.3, 0, {"1": "VIN",  "2": "OVM1"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "ROV1B", "510k", 125.4, 115.3, 0, {"1": "OVM1", "2": "OVM2"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "ROV1C", "51k",  124.5, 119.7, 270, {"1": "OVM2", "2": "OV"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "ROV2",  "75k",  124.5, 123.0, 270, {"1": "OV",   "2": "GND"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "R13",   "22k",  134.8, 116.8, 270, {"1": "GATE", "2": "SNUB"}, None),
    ("Capacitor_SMD", "C_0603_1608Metric", "C11",  "3.3nF",134.8, 120.6, 270, {"1": "SNUB", "2": "GND"}, None),
    ("Capacitor_SMD", "C_0805_2012Metric", "C5",   "220nF",130.0, 124.2, 0, {"1": "RETRY","2": "GND"}, None),

    # UV ladder (7x 0603 aligned at Y=127.6, inside XT60 shadow)
    ("Resistor_SMD", "R_0603_1608Metric", "R7",    "150k", 120.8, 128.4, 270, {"1": "VIN",  "2": "SHDN"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "RUV4",  "510k", 123.1, 128.4, 270, {"1": "SHDN", "2": "UVT3"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "RUV3",  "510k", 125.4, 128.4, 270, {"1": "UVT3", "2": "UVT2"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "RUV2",  "510k", 127.7, 128.4, 270, {"1": "UVT2", "2": "UVT1"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "RUV1A", "330k", 130.0, 128.4, 270, {"1": "UVT1", "2": "UVM1"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "RUV1B", "100k", 132.3, 128.4, 270, {"1": "UVM1", "2": "UV"},   None),
    ("Resistor_SMD", "R_0603_1608Metric", "RUV0",  "75k",  134.6, 128.4, 270, {"1": "UV",   "2": "GND"},  None),

    # All 4 solder jumpers in one crisp aligned row at Y=132.6
    ("Jumper", "SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm", "JPU3",  "3S",  121.5, 132.6, 270, {"1": "UVT3", "2": "SHDN"}, None),
    ("Jumper", "SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm", "JPU2",  "2S",  125.0, 132.6, 270, {"1": "UVT2", "2": "SHDN"}, None),
    ("Jumper", "SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm", "JPU1",  "1S",  128.5, 132.6, 270, {"1": "UVT1", "2": "SHDN"}, None),
    ("Jumper", "SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm", "JPOFF", "OFF", 132.5, 132.6, 0,   {"1": "ONB",  "2": "JPOFF"}, None),

    # Rev 8.2 ON/OFF circuit + telemetry resistor R14
    ("Resistor_SMD", "R_0603_1608Metric", "R14", "1k",       110.6, 136.3, 90, {"1": "VOUT",  "2": "VOUT_TEL"}, None),
    ("Diode_SMD", "D_SOD-323",            "D3",  "1N4148WS", 114.6, 136.2, 0, {"1": "ON",    "2": "GND"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "R16", "22k",      119.0, 135.6, 0,   {"1": "ON",    "2": "ONB"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "R15", "2M",       118.4, 138.0, 0, {"1": "VIN",   "2": "ONB"}, None),
    ("Package_TO_SOT_SMD", "SOT-23",      "Q4",  "MMBT3904", 122.8, 137.8, 180, {"1": "ONB",   "2": "GND", "3": "QG"}, None),
    ("Package_TO_SOT_SMD", "SOT-23",      "Q5",  "2N7002",   127.6, 137.8, 180, {"1": "QG",    "2": "GND", "3": "SHDN"}, None),
    ("Diode_SMD", "D_SOD-323",            "D4",  "MM3Z12V",  131.2, 137.8, 90,  {"1": "QG",    "2": "GND"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "R17", "22k",      134.2, 136.0, 0,   {"1": "JPOFF", "2": "GND"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "R18", "2M",       134.2, 138.4, 0,   {"1": "VIN",   "2": "QG"}, None),

    # === 5V / 4A(5Apk) BUCK (U5 + L4 INSIDE XT60 shadow; C52..C56 aligned row above L4) ===
    ("Capacitor_SMD", "C_1206_3216Metric", "C50", "10uF 50V", 147.6, 119.0, 270, {"1": "VOUT", "2": "GND"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric", "C58", "10uF 50V", 145.8, 114.2, 0,   {"1": "VOUT", "2": "GND"}, ["1", "2"]),
    ("ltc4368", "TI_WSON-12_DRR_3x3mm",    "U5",  "LMR51450SDRRR", 151.4, 119.0, 180,
     {"1": "SW_5V", "2": "SW_5V", "3": "SW_5V", "4": "BOOT_5V", "5": "NC_U5_5", "6": "GND",
      "7": "FB_5V", "8": "GND", "9": "VOUT", "10": "VOUT", "11": "VOUT", "12": "VOUT", "13": "GND"}, ["13"]),
    ("Capacitor_SMD", "C_0603_1608Metric", "C51", "100nF",    151.4, 115.8, 0,   {"1": "BOOT_5V", "2": "SW_5V"}, None),
    ("Capacitor_SMD", "C_0603_1608Metric", "C57", "100nF 50V",151.4, 122.2, 0,   {"1": "VOUT", "2": "GND"}, None),
    ("ltc4368", "L_Abracon_ASPI-0630LR", "L4", "4.7uH 8.5A", 158.8, 119.0, 0, {"1": "SW_5V", "2": "5V"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric", "C52", "22uF 16V", 153.8, 109.8, 90, {"1": "5V", "2": "GND"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric", "C53", "22uF 16V", 156.2, 109.8, 90, {"1": "5V", "2": "GND"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric", "C54", "22uF 16V", 158.6, 109.8, 90, {"1": "5V", "2": "GND"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric", "C55", "22uF 16V", 161.0, 109.8, 90, {"1": "5V", "2": "GND"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric", "C56", "22uF 16V", 163.4, 109.8, 90, {"1": "5V", "2": "GND"}, ["1", "2"]),
    ("Resistor_SMD", "R_0603_1608Metric", "R51",  "10k",      151.0, 108.4, 0,   {"1": "FB_5V", "2": "GND"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "R50",  "40.2k",    151.0, 110.2, 180, {"1": "5V",    "2": "FB_5V"}, None),
    ("Resistor_SMD", "R_0603_1608Metric", "R52",  "1k",       151.0, 112.0, 180, {"1": "5V",    "2": "FF_5V"}, None),
    ("Capacitor_SMD", "C_0603_1608Metric", "C59", "47pF",     155.4, 113.8, 0,   {"1": "FF_5V", "2": "FB_5V"}, None),

    # === THREE IDENTICAL 1A BUCKS (12V, 9V, 6V) IN EVEN 8.2 mm COLUMNS; L1-L3 INSIDE XT60 SHADOW ===
    # 12V (U2, L1) at cx = 140.4
    ("Inductor_SMD", "L_Sunlord_SWPA5040S", "L1", "10uH 2.9A", 140.4, 127.4, 0,   {"1": "SW_12V", "2": "12V"}, ["1", "2"]),
    ("Package_TO_SOT_SMD", "SOT-23-6",      "U2", "LMR54410DBVR", 140.0, 132.6, 90,
     {"1": "CB_12V", "2": "GND", "3": "FB_12V", "4": "VOUT", "5": "VOUT", "6": "SW_12V"}, None),
    ("Capacitor_SMD", "C_0603_1608Metric",  "C21","100nF",     137.0, 132.0, 90,  {"1": "CB_12V", "2": "SW_12V"}, None),
    ("Capacitor_SMD", "C_1206_3216Metric",  "C20","10uF 50V",  143.2, 132.6, 270, {"1": "VOUT",   "2": "GND"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric",  "C22","10uF 50V",  139.8, 137.6, 270, {"1": "12V",    "2": "GND"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric",  "C23","10uF 50V",  142.4, 137.6, 270, {"1": "12V",    "2": "GND"}, ["1", "2"]),
    ("Resistor_SMD", "R_0603_1608Metric",   "R21","3.6k",      137.0, 135.6, 270, {"1": "FB_12V", "2": "GND"}, None),
    ("Resistor_SMD", "R_0603_1608Metric",   "R20","51k",       137.0, 138.8, 90,  {"1": "12V",    "2": "FB_12V"}, None),

    # 9V (U3, L2) at cx = 148.6
    ("Inductor_SMD", "L_Sunlord_SWPA5040S", "L2", "10uH 2.9A", 148.6, 127.4, 0,   {"1": "SW_9V", "2": "9V"}, ["1", "2"]),
    ("Package_TO_SOT_SMD", "SOT-23-6",      "U3", "LMR54410DBVR", 148.2, 132.6, 90,
     {"1": "CB_9V", "2": "GND", "3": "FB_9V", "4": "VOUT", "5": "VOUT", "6": "SW_9V"}, None),
    ("Capacitor_SMD", "C_0603_1608Metric",  "C31","100nF",     145.2, 132.0, 90,  {"1": "CB_9V", "2": "SW_9V"}, None),
    ("Capacitor_SMD", "C_1206_3216Metric",  "C30","10uF 50V",  151.4, 132.6, 270, {"1": "VOUT",  "2": "GND"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric",  "C32","10uF 50V",  148.0, 137.6, 270, {"1": "9V",    "2": "GND"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric",  "C33","10uF 50V",  150.6, 137.6, 270, {"1": "9V",    "2": "GND"}, ["1", "2"]),
    ("Resistor_SMD", "R_0603_1608Metric",   "R31","4.99k",     145.2, 135.6, 270, {"1": "FB_9V", "2": "GND"}, None),
    ("Resistor_SMD", "R_0603_1608Metric",   "R30","51k",       145.2, 138.8, 90,  {"1": "9V",    "2": "FB_9V"}, None),

    # 3.3V buck (U4, L3) at cx = 156.8, fed from protected /VOUT; reuses the former 6V column
    ("Inductor_SMD", "L_Sunlord_SWPA5040S", "L3", "10uH 2.9A", 156.8, 127.4, 0,   {"1": "SW_3V3", "2": "3V3"}, ["1", "2"]),
    ("Package_TO_SOT_SMD", "SOT-23-6",      "U4", "LMR54410DBVR", 156.4, 132.6, 90,
     {"1": "CB_3V3", "2": "GND", "3": "FB_3V3", "4": "VOUT", "5": "VOUT", "6": "SW_3V3"}, None),
    ("Capacitor_SMD", "C_0603_1608Metric",  "C41","100nF",     153.4, 132.0, 90,  {"1": "CB_3V3", "2": "SW_3V3"}, None),
    ("Capacitor_SMD", "C_1206_3216Metric",  "C40","10uF 50V",  159.6, 132.6, 270, {"1": "VOUT",  "2": "GND"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric",  "C42","10uF 50V",  156.2, 137.6, 270, {"1": "3V3",    "2": "GND"}, ["1", "2"]),
    ("Capacitor_SMD", "C_1206_3216Metric",  "C43","10uF 50V",  158.8, 137.6, 270, {"1": "3V3",    "2": "GND"}, ["1", "2"]),
    ("Resistor_SMD", "R_0603_1608Metric",   "R41","22k",       153.4, 135.6, 270, {"1": "FB_3V3", "2": "GND"}, None),
    ("Resistor_SMD", "R_0603_1608Metric",   "R40","69.8k",     153.4, 138.8, 90,  {"1": "3V3",    "2": "FB_3V3"}, None),

    # === OUTPUT SOLDER PAD GRID AT OUTPUT END: 3 columns, each output + above its GND ===
    ("ltc4368", "TestPoint_Pad_2.5x2.5mm", "TP1", "VBAT", 165.15, 116.2, 0, {"1": "VOUT"}, ["1"]),
    ("ltc4368", "TestPoint_Pad_2.5x2.5mm", "TPG1", "GND", 165.15, 120.2, 0, {"1": "GND"}, ["1"]),
    ("ltc4368", "TestPoint_Pad_2.5x2.5mm", "TP3", "9V", 165.15, 128.4, 0, {"1": "9V"}, ["1"]),
    ("ltc4368", "TestPoint_Pad_2.5x2.5mm", "TPG3", "GND", 165.15, 132.4, 0, {"1": "GND"}, ["1"]),
    ("ltc4368", "TestPoint_Pad_2.5x2.5mm", "TP5", "5V", 168.70, 116.2, 0, {"1": "5V"}, ["1"]),
    ("ltc4368", "TestPoint_Pad_2.5x2.5mm", "TPG5", "GND", 168.70, 120.2, 0, {"1": "GND"}, ["1"]),
    ("ltc4368", "TestPoint_Pad_2.5x2.5mm", "TP6", "3.3V", 168.70, 128.4, 0, {"1": "3V3"}, ["1"]),
    ("ltc4368", "TestPoint_Pad_2.5x2.5mm", "TPG6", "GND", 168.70, 132.4, 0, {"1": "GND"}, ["1"]),
    ("ltc4368", "TestPoint_Pad_2.5x2.5mm", "TP2", "12V", 172.25, 116.2, 0, {"1": "12V"}, ["1"]),
    ("ltc4368", "TestPoint_Pad_2.5x2.5mm", "TPG2", "GND", 172.25, 120.2, 0, {"1": "GND"}, ["1"]),
]

fp_blocks = []
PADS = {}
for lib, fp, ref, val, x, y, rot, pnets, spads in COMPONENTS:
    blk, ppos = load_fp(lib, fp, ref, val, x, y, rot, pnets, solid_pads=spads)
    fp_blocks.append(blk)
    PADS[ref] = ppos

def P(ref, pin):
    return PADS[ref][str(pin)]

tracks = []
vias = []

def seg(p1, p2, w, layer, net):
    if math.hypot(p1[0] - p2[0], p1[1] - p2[1]) < 1e-4:
        return
    tracks.append(f'\t(segment (start {p1[0]:.4f} {p1[1]:.4f}) (end {p2[0]:.4f} {p2[1]:.4f}) (width {w}) (layer "{layer}") (net {NET_ID[net]}) (uuid "{uid(f"s.{len(tracks)}.{p1}.{p2}")}"))')

def route(pts, w, layer, net):
    for a, b in zip(pts, pts[1:]):
        seg(a, b, w, layer, net)

def via(p, net, size=0.6, drill=0.3):
    vias.append(f'\t(via (at {p[0]:.4f} {p[1]:.4f}) (size {size}) (drill {drill}) (layers "F.Cu" "B.Cu") (net {NET_ID[net]}) (uuid "{uid(f"v.{len(vias)}.{p}")}"))')

def gnd_via_near(ref, pin, dx=0.0, dy=0.0, size=0.6, drill=0.3):
    px, py = P(ref, pin)
    vp = (round(px + dx, 4), round(py + dy, 4))
    if abs(dx) > 1e-4 or abs(dy) > 1e-4:
        seg((px, py), vp, 0.35, "F.Cu", "GND")
    via(vp, "GND", size, drill)

# =====================================================================
# 1. MAIN POWER PATH: J1.2 -> D1/C7/C15 -> Q2 -> Q3 -> R4 -> VOUT -> TP1 & REGULATORS
# =====================================================================
route([P("J1", 2), (116.46, 113.2), (121.8, 113.2), (121.8, 110.8), P("Q2", 5)], 2.2, "F.Cu", "VIN")
# D1 is vertical (VIN pad toward J1): straight down into the VIN bus at Y=113.2
route([P("D1", 2), (P("D1", 2)[0], 113.2), (116.46, 113.2)], 1.2, "F.Cu", "VIN")
route([P("C7", 2), (116.8, 113.2)], 0.8, "F.Cu", "VIN")
route([P("C15", 2), (119.2, 113.2)], 0.8, "F.Cu", "VIN")

# Q2 S(1-3) <-> Q3 S(1-3) = FET_MID (clear of Q2.4 GATE at 127.67, 108.895)
for p in (1, 2, 3):
    route([P("Q2", p), (129.0, P("Q2", p)[1])], 0.5, "F.Cu", "FET_MID")
    route([P("Q3", p), (129.4, P("Q3", p)[1])], 0.5, "F.Cu", "FET_MID")
route([(129.0, P("Q2", 3)[1]), (129.0, P("Q2", 1)[1])], 0.8, "F.Cu", "FET_MID")
route([(129.4, P("Q3", 1)[1]), (129.4, P("Q3", 3)[1])], 0.8, "F.Cu", "FET_MID")
route([(129.2, 110.45), (129.2, 111.15)], 2.2, "F.Cu", "FET_MID")

# Q3 D(5) -> R4.1 (SENSE)
route([P("Q3", 5), (136.8, 110.8), P("R4", 1)], 2.2, "F.Cu", "SENSE")

# R4.2 -> VOUT main bus, kept inboard of the narrowed top edge and of slot H3:
# F.Cu 2.2 mm from R4.2 up to Y=108.3 (above D2), 3 vias to B.Cu, B.Cu 2.2 mm right to X=149.65,
# down to Y=112.6 (below slot H3), right to X=165.15 and down to the vias above the VBAT + pad
route([P("R4", 2), (141.06, 108.3)], 2.2, "F.Cu", "VOUT")
for vx in (140.3, 141.1, 141.9):
    via((vx, 108.3), "VOUT", 0.8, 0.4)
route([(141.1, 108.3), (144.6, 108.3), (145.9, 109.6), (149.65, 109.6), (149.65, 112.6), (165.15, 112.6), (165.15, 113.6)], 2.2, "B.Cu", "VOUT")
# VBAT: B.Cu 2.2 mm lane ends above the VBAT + pad; 3x 0.8/0.4 vias above the pad, F.Cu 2.2 mm into the pad
for vx in (164.35, 165.15, 165.95):
    via((vx, 113.6), "VOUT", 0.8, 0.4)
route([(165.15, 113.6), P("TP1", 1)], 2.2, "F.Cu", "VOUT")
# VOUT to D2, C2, C58, C1, C50, U5
route([P("R4", 2), (142.4, 110.8), (142.4, 108.5), P("D2", 1)], 1.2, "F.Cu", "VOUT")
route([(142.4, 110.8), (142.4, 111.5), P("C2", 1)], 1.2, "F.Cu", "VOUT")
route([(142.4, 111.5), (142.4, 114.2), P("C58", 1)], 1.2, "F.Cu", "VOUT")
route([P("C58", 1), (144.325, 116.0), (138.9, 116.0), P("C1", 1)], 1.4, "F.Cu", "VOUT")
route([P("C58", 1), (144.325, 116.2), (147.6, 116.2), P("C50", 1)], 1.4, "F.Cu", "VOUT")
# C50.1 -> U5.9..12 (VOUT) & C57.1 (strictly at Y >= 118.75 so FB_5V at 117.75 is clear)
route([P("C50", 1), (149.2, 118.75), (149.2, 120.25)], 0.8, "F.Cu", "VOUT")
for pin in (9, 10, 11, 12):
    route([(149.2, P("U5", pin)[1]), P("U5", pin)], 0.25, "F.Cu", "VOUT")
route([(149.2, 120.25), (149.2, 122.2), P("C57", 1)], 0.35, "F.Cu", "VOUT")

# VOUT bus down to the 3x 1A bucks (U2, U3, U4) along clean Y=123.6 channel
route([P("C1", 1), (137.0, 119.0), (137.0, 123.6), (160.1, 123.6)], 1.0, "F.Cu", "VOUT")
for uref, cin, cx in [("U2", "C20", 140.4), ("U3", "C30", 148.6), ("U4", "C40", 156.8)]:
    x_drop = cx + 3.6 if uref != "U4" else 160.1
    route([(x_drop, 123.6), (x_drop, 130.6), (P(cin, 1)[0], 130.6), P(cin, 1)], 0.50, "F.Cu", "VOUT")
    route([P(cin, 1), (P(uref, 4)[0], 131.1), P(uref, 4), P(uref, 5)], 0.35, "F.Cu", "VOUT")

# =====================================================================
# 2. TRUE KELVIN SENSING FOR R4 -> U1.9 (SENSE) & U1.8 (VOUT)
# =====================================================================
route([P("R4", 1), (138.14, 114.0), (132.8, 114.0), (132.8, 118.7), P("U1", 9)], 0.20, "F.Cu", "SENSE")
route([P("R4", 2), (141.06, 114.6), (133.4, 114.6), (133.4, 119.2), P("U1", 8)], 0.20, "F.Cu", "VOUT")

# =====================================================================
# 3. GATE DRIVE & SNUBBER
# =====================================================================
# Narrow board: the Q2 gate via used to sit above Q2.4 toward the top edge and left only
# ~1.3 mm of ground between it and the top edge on each layer. Q2.4 now reaches the lower
# gate via on F.Cu, going up beside the pad, along the top strip above the FETs and R4, and
# down right of R4 to the gate line at Y=114.8. No via or B.Cu track is left near the top edge.
route([P("Q2", 4), (127.67, 107.2), (139.57, 107.2), (139.57, 113.0)], 0.25, "F.Cu", "GATE")
via((139.57, 113.0), "GATE", 0.60, 0.30)
route([(139.57, 113.0), (134.8, 113.0), (134.8, 115.2)], 0.25, "B.Cu", "GATE")
route([(P("Q3", 4)[0], 114.8), P("Q3", 4)], 0.25, "F.Cu", "GATE")
route([(P("Q3", 4)[0], 114.8), (132.2, 114.8), (132.2, 118.2), P("U1", 10)], 0.25, "F.Cu", "GATE")
vg_sn1, vg_sn2 = (132.2, 116.2), (134.8, 115.2)
via(vg_sn1, "GATE", 0.60, 0.30); via(vg_sn2, "GATE", 0.60, 0.30)
route([vg_sn1, (134.8, 116.2), vg_sn2], 0.25, "B.Cu", "GATE")
route([vg_sn2, P("R13", 1)], 0.25, "F.Cu", "GATE")
route([P("R13", 2), P("C11", 1)], 0.25, "F.Cu", "SNUB")

# =====================================================================
# 4b. OV DIVIDER next to U1 (above J3 and between J3 and U1)
# =====================================================================
route([P("ROV1A", 2), P("ROV1B", 1)], 0.20, "F.Cu", "OVM1")
route([P("ROV1B", 2), (126.25, 116.6), (123.6, 116.6), (123.6, 118.88), P("ROV1C", 1)], 0.20, "F.Cu", "OVM2")
route([P("ROV1C", 2), P("ROV2", 1)], 0.20, "F.Cu", "OV")
route([P("ROV1A", 1), (121.8, 115.3), (121.8, 113.2)], 0.25, "F.Cu", "VIN")

# =====================================================================
# 5. UV LADDER, JUMPERS & SHDN BUS
# =====================================================================
route([(123.3, 113.2), (119.6, 113.2), (119.6, 126.8), P("R7", 1)], 0.25, "F.Cu", "VIN")
route([P("R7", 2),    (121.95, 128.4), (121.95, 126.8), P("RUV4", 1)], 0.20, "F.Cu", "SHDN")
route([P("RUV4", 2),  (124.25, 128.4), (124.25, 126.8), P("RUV3", 1)], 0.20, "F.Cu", "UVT3")
route([P("RUV3", 2),  (126.55, 128.4), (126.55, 126.8), P("RUV2", 1)], 0.20, "F.Cu", "UVT2")
route([P("RUV2", 2),  (128.85, 128.4), (128.85, 126.8), P("RUV1A", 1)], 0.20, "F.Cu", "UVT1")
route([P("RUV1A", 2), (131.15, 128.4), (131.15, 126.8), P("RUV1B", 1)], 0.20, "F.Cu", "UVM1")
route([P("RUV1B", 2), (133.45, 128.4), (133.45, 126.8), P("RUV0", 1)], 0.20, "F.Cu", "UV")

# UV back to U1.2 via B.Cu hop
v_uv1, v_uv2 = (133.45, 125.0), (128.4, 118.7)
route([(133.45, 126.8), v_uv1], 0.20, "F.Cu", "UV")
via(v_uv1, "UV", 0.60, 0.30); via(v_uv2, "UV", 0.60, 0.30)
route([v_uv1, (133.45, 118.7), v_uv2], 0.20, "B.Cu", "UV")
route([v_uv2, P("U1", 2)], 0.20, "F.Cu", "UV")

# Jumpers JPU3, JPU2, JPU1 top pads -> UVT3/2/1
route([P("RUV4", 2), (123.1, 130.0), (121.5, 130.0), P("JPU3", 1)], 0.25, "F.Cu", "UVT3")
route([P("RUV3", 2), (125.4, 130.5), (125.0, 130.5), P("JPU2", 1)], 0.25, "F.Cu", "UVT2")
route([P("RUV2", 2), (127.7, 130.5), (128.5, 130.5), P("JPU1", 1)], 0.25, "F.Cu", "UVT1")

# SHDN bus: goes UP on B.Cu at X=129.8 (strictly left of ONB at X=131.0!)
route([P("R7", 2), (120.2, 128.4), (120.2, 134.8), (121.5, 134.8), P("JPU3", 2)], 0.25, "F.Cu", "SHDN")
route([(121.5, 134.8), (125.0, 134.8), P("JPU2", 2)], 0.25, "F.Cu", "SHDN")
route([(125.0, 134.8), (128.5, 134.8), P("JPU1", 2)], 0.25, "F.Cu", "SHDN")
v_sh1, v_sh2 = (129.8, 134.8), (132.2, 120.2)
route([(128.5, 134.8), v_sh1], 0.25, "F.Cu", "SHDN")
via(v_sh1, "SHDN", 0.60, 0.30); via(v_sh2, "SHDN", 0.60, 0.30)
route([v_sh1, (129.8, 120.2), v_sh2], 0.25, "B.Cu", "SHDN")
route([v_sh2, P("U1", 6)], 0.25, "F.Cu", "SHDN")


# =====================================================================
# 6b. REV 8.2 ON/OFF + TELEMETRY, J3 VERTICAL BEHIND J1
# =====================================================================
# U1 VIN: from the VIN bus at Y=113.2, right above R14, down into U1.1
v_uvin1, v_uvin2 = (123.3, 113.2), (127.2, 116.5)
via(v_uvin1, "VIN", 0.60, 0.30); via(v_uvin2, "VIN", 0.60, 0.30)
route([v_uvin1, (123.3, 114.0), (126.8, 114.0), (126.8, 116.5), v_uvin2], 0.25, "B.Cu", "VIN")
route([v_uvin2, (126.69, 116.5), P("U1", 1)], 0.25, "F.Cu", "VIN")
# VIN feed for R15 / R18 (on/off pull-ups), from the VIN drop at (119.6, 126.8)
v_vin2, v_vin3 = (117.58, 139.0), (133.38, 139.2)
route([(119.6, 126.8), (119.35, 126.8), (119.35, 130.6), (116.3, 130.6), (116.3, 139.0), (117.58, 139.0), P("R15", 1)], 0.25, "F.Cu", "VIN")
for v in (v_vin2, v_vin3): via(v, "VIN", 0.60, 0.30)
route([v_vin2, P("R15", 1)], 0.25, "F.Cu", "VIN")
route([v_vin2, (117.58, 140.3), (133.38, 140.3), v_vin3], 0.25, "B.Cu", "VIN")
route([v_vin3, P("R18", 1)], 0.25, "F.Cu", "VIN")
# OV from ROV2 (next to U1) to U1.3: short B.Cu hop left of J3's column gap, up, and into U1.3 from above
v_ov1, v_ov2 = (123.1, 122.17), (125.55, 117.3)
via(v_ov1, "OV", 0.60, 0.30); via(v_ov2, "OV", 0.60, 0.30)
route([P("ROV2", 1), v_ov1], 0.20, "F.Cu", "OV")
route([v_ov1, (123.1, 117.3), v_ov2], 0.20, "B.Cu", "OV")
route([v_ov2, (125.55, 119.2), P("U1", 3)], 0.20, "F.Cu", "OV")
# RETRY: U1.4 -> C5.1 on F.Cu, down the corridor left of U1 (OV crosses it on B.Cu)
route([P("U1", 4), (125.3, 119.7), (125.3, 125.8), (129.05, 125.8), (129.05, 124.2), P("C5", 1)], 0.25, "F.Cu", "RETRY")
# Telemetry: VOUT -> R14 (lower left) -> J3.1 SENSE, on B.Cu
v_tel1, v_tel2 = (137.0, 124.6), (111.6, 137.12)
route([P("R14", 1), v_tel2], 0.25, "F.Cu", "VOUT")
via(v_tel2, "VOUT", 0.60, 0.30)
v_tel0 = (137.0, 123.6)
via(v_tel0, "VOUT", 0.60, 0.30)
route([v_tel2, (111.6, 140.0), (113.2, 140.75), (135.8, 140.75), (137.0, 139.55), (137.0, 124.6), v_tel0], 0.25, "B.Cu", "VOUT")
v_tel3, v_tel4 = (110.6, 134.3), (121.6, 118.2)
route([P("R14", 2), v_tel3], 0.25, "F.Cu", "VOUT_TEL")
via(v_tel3, "VOUT_TEL", 0.60, 0.30); via(v_tel4, "VOUT_TEL", 0.60, 0.30)
route([v_tel3, (110.6, 132.6), (119.6, 132.6), (119.6, 126.7), (118.9, 126.7), (118.9, 118.2), v_tel4], 0.25, "B.Cu", "VOUT_TEL")
route([v_tel4, P("J3", 1)], 0.25, "F.Cu", "VOUT_TEL")
# ON: J3.2 -> D3.1 (lower left) and R16.1, via left of J3 between the VIN drop and J3, B.Cu down and around
v_on1, v_on2, v_on3 = (120.25, 122.54), (115.65, 134.6), (117.3, 135.6)
route([P("J3", 2), v_on1], 0.25, "F.Cu", "ON")
for v in (v_on1, v_on2, v_on3): via(v, "ON", 0.60, 0.30)
route([v_on1, (120.25, 135.6), (109.6, 135.6), (109.6, 135.3), (114.6, 135.3), (114.6, 134.6), v_on2], 0.25, "B.Cu", "ON")
route([v_on2, P("D3", 1)], 0.25, "F.Cu", "ON")
route([v_on2, (117.3, 134.6), v_on3], 0.25, "B.Cu", "ON")
route([v_on3, P("R16", 1)], 0.25, "F.Cu", "ON")
# ONB: R16.2 -> R15.2 -> B.Cu hop at Y=139.2 -> Q4.1 & JPOFF.1
route([P("R16", 2), P("R15", 2)], 0.25, "F.Cu", "ONB")
v_onb1, v_onb3, v_onb2 = (118.4, 139.2), (124.2, 139.2), (131.0, 132.6)
route([P("R15", 2), v_onb1], 0.25, "F.Cu", "ONB")
for v in (v_onb1, v_onb3, v_onb2): via(v, "ONB", 0.60, 0.30)
route([v_onb1, v_onb3], 0.25, "B.Cu", "ONB")
route([v_onb3, (124.2, 138.75), P("Q4", 1)], 0.25, "F.Cu", "ONB")
route([v_onb3, (124.2, 136.6), (131.0, 136.6), v_onb2], 0.25, "B.Cu", "ONB")
route([v_onb2, P("JPOFF", 1)], 0.25, "F.Cu", "ONB")
# JPOFF.2 -> R17.1
route([P("JPOFF", 2), (133.15, 134.8), (133.4, 134.8), P("R17", 1)], 0.25, "F.Cu", "JPOFF")
# QG
route([P("Q4", 3), (120.8, 137.8), (120.8, 140.4), (131.2, 140.4), P("D4", 1)], 0.25, "F.Cu", "QG")
route([(128.54, 140.4), (128.54, 138.75), P("Q5", 1)], 0.25, "F.Cu", "QG")
route([(131.2, 140.4), (135.0, 140.4), P("R18", 2)], 0.25, "F.Cu", "QG")
# SHDN from Q5.3
v_sh3 = (126.0, 135.4)
route([P("Q5", 3), (126.0, 137.8), v_sh3], 0.25, "F.Cu", "SHDN")
via(v_sh3, "SHDN", 0.60, 0.30)
route([v_sh3, (129.8, 135.4), v_sh1], 0.25, "B.Cu", "SHDN")

# =====================================================================
# 7. 5V / 4A(5Apk) BUCK (U5 -> L4 -> C52..C56 -> TP5)
# =====================================================================
for pin in (1, 2, 3):
    route([P("U5", pin), (154.3, P("U5", pin)[1])], 0.25, "F.Cu", "SW_5V")
route([(154.3, P("U5", 1)[1]), (154.3, P("U5", 3)[1])], 0.5, "F.Cu", "SW_5V")
route([(154.3, 119.75), (155.78, 119.75), P("L4", 1)], 1.6, "F.Cu", "SW_5V")

# BOOT_5V: U5.4 -> straight UP at X=153.4 -> C51.1, C51.2 -> L4.1
route([P("U5", 4), (153.4, 118.75), (153.4, 116.8), (150.58, 116.8), P("C51", 1)], 0.20, "F.Cu", "BOOT_5V")
route([P("C51", 2), (154.8, 115.8), (155.78, 115.8), P("L4", 1)], 0.25, "F.Cu", "SW_5V")

# L4.2 (5V) -> down on F.Cu -> 4 vias -> B.Cu 2.2 mm lane through the gap between pad rows,
# up the gap between the 5V and 12V columns, left above the 5V + pad, 3 vias, F.Cu down into the pad
route([P("L4", 2), (162.3, 119.0), (162.3, 124.2)], 2.2, "F.Cu", "5V")
for dx in (-0.62, 0.62):
    for dy in (-0.62, 0.62):
        via((162.3 + dx, 124.2 + dy), "5V", 0.8, 0.4)
route([(162.3, 124.2), (170.4, 124.2), (170.4, 113.0), (168.70, 113.0)], 2.2, "B.Cu", "5V")
for vx in (167.90, 168.70, 169.50):
    via((vx, 113.0), "5V", 0.8, 0.4)
route([(168.70, 113.0), P("TP5", 1)], 2.2, "F.Cu", "5V")
route([P("C52", 1), P("C53", 1), P("C54", 1), P("C55", 1), P("C56", 1)], 1.8, "F.Cu", "5V")
route([(161.82, 117.9), (161.82, 111.28), P("C55", 1)], 2.0, "F.Cu", "5V")

# 5V FB + CFF/RFF
route([P("C52", 1), (152.2, 111.28), (152.2, 110.2), P("R50", 1)], 0.25, "F.Cu", "5V")
route([(152.2, 111.28), (152.2, 112.0), P("R52", 1)], 0.25, "F.Cu", "5V")
route([P("R52", 2), (150.2, 113.8), P("C59", 1)], 0.20, "F.Cu", "FF_5V")
route([P("R50", 2), (149.4, 110.2), (149.4, 108.4), P("R51", 1)], 0.20, "F.Cu", "FB_5V")
route([P("C59", 2), (156.2, 114.8), (149.4, 114.8), (149.4, 110.2)], 0.20, "F.Cu", "FB_5V")
v_fb5a, v_fb5b = (149.4, 114.8), (149.4, 117.2)
via(v_fb5a, "FB_5V", 0.60, 0.30); via(v_fb5b, "FB_5V", 0.60, 0.30)
route([v_fb5a, v_fb5b], 0.20, "B.Cu", "FB_5V")
route([v_fb5b, (149.4, 117.75), P("U5", 7)], 0.20, "F.Cu", "FB_5V")

# =====================================================================
# 8. THREE LMR54410 BUCKS (12V, 9V, 3.3V) -> OUTPUT PAD GRID ON B.Cu
# =====================================================================
for uref, rail, lref, cbt, cin, co1, co2, rt, rb, cx in [
    ("U2", "12V", "L1", "C21", "C20", "C22", "C23", "R20", "R21", 140.4),
    ("U3", "9V",  "L2", "C31", "C30", "C32", "C33", "R30", "R31", 148.6),
    ("U4", "3V3", "L3", "C41", "C40", "C42", "C43", "R40", "R41", 156.8),
]:
    route([P(uref, 6), (P(uref, 6)[0], 130.4), (P(lref, 1)[0], 130.4), P(lref, 1)], 0.8, "F.Cu", f"SW_{rail}")
    route([P(uref, 1), (P(cbt, 1)[0], P(uref, 1)[1]), P(cbt, 1)], 0.25, "F.Cu", f"CB_{rail}")
    route([P(cbt, 2), (P(uref, 6)[0], P(cbt, 2)[1]), P(uref, 6)], 0.25, "F.Cu", f"SW_{rail}")
    v_lout = (P(lref, 2)[0], P(lref, 2)[1] + 2.6)
    v_cout = (cx + 1.1, 135.5)
    route([P(lref, 2), v_lout], 0.8, "F.Cu", rail)
    via(v_lout, rail, 0.6, 0.3); via(v_cout, rail, 0.6, 0.3)
    route([v_lout, (v_lout[0], v_cout[1]), v_cout], 0.8, "B.Cu", rail)
    route([v_cout, (v_cout[0], P(co1, 1)[1]), P(co1, 1)], 0.8, "F.Cu", rail)
    route([(v_cout[0], P(co2, 1)[1]), P(co2, 1)], 0.8, "F.Cu", rail)
    # Feedback divider
    route([P(co1, 1), (cx - 1.9, P(co1, 1)[1]), (cx - 1.9, P(rt, 1)[1]), P(rt, 1)], 0.20, "F.Cu", rail)
    route([P(rt, 2), (cx - 2.6, P(rt, 2)[1]), (cx - 2.6, P(rb, 1)[1]), P(rb, 1)], 0.20, "F.Cu", f"FB_{rail}")
    route([P(rb, 1), (cx - 2.2, P(rb, 1)[1]), (cx - 2.2, 134.8), (P(uref, 3)[0], 134.8), P(uref, 3)], 0.20, "F.Cu", f"FB_{rail}")

def out_vias2(x, y, net):
    for dx in (-0.45, 0.45):
        via((x + dx, y), net, 0.6, 0.3)
# 12V: B.Cu along Y=138.9 under the lower pads, up X=173.25 at the right edge, left above the 12V + pad
# 12V: B.Cu below slot H4 (Y=140.4), up X=173.25 at the right edge, left above the 12V + pad
route([(141.5, 135.5), (141.5, 138.9), (164.3, 138.9), (165.3, 139.9), (165.3, 140.4), (172.0, 140.4), (173.25, 139.15), (173.25, 113.0), (172.25, 113.0)], 0.65, "B.Cu", "12V")
for vx in (172.25, 173.05):
    via((vx, 113.0), "12V", 0.6, 0.3)
route([(172.25, 113.0), P("TP2", 1)], 1.2, "F.Cu", "12V")
# 9V: B.Cu along Y=137.4, up X=162.2 left of the lower-left pad, vias, F.Cu right into the 9V + pad
route([(149.7, 135.5), (149.7, 137.4), (162.2, 137.4), (162.2, 128.4)], 0.65, "B.Cu", "9V")
out_vias2(162.2, 128.4, "9V")
route([(162.2, 128.4), P("TP3", 1)], 1.0, "F.Cu", "9V")
# 3.3V: B.Cu from the output via, right below the lower pads? -> up X=170.4 in the gap right of the 3.3V column, left into TP6
route([(158.65, 130.0), (158.65, 126.2), (170.4, 126.2), (170.4, 128.4), (168.70, 128.4)], 0.65, "B.Cu", "3V3")
out_vias2(168.70, 128.4, "3V3")

# =====================================================================
# 10. GND THERMAL & RETURN VIAS
# =====================================================================
for dx in (-0.30, 0.30):
    for dy in (-0.8, 0.0, 0.8):
        via((151.4 + dx, 119.0 + dy), "GND", 0.60, 0.30)
route([P("U5", 6), (151.9, P("U5", 6)[1])], 0.25, "F.Cu", "GND")
route([P("U5", 8), (150.9, P("U5", 8)[1])], 0.25, "F.Cu", "GND")

for ref, pin, dx, dy in [
    ("D1", 1, 0.0, -1.6), ("D1", 1, -1.4, -1.6), ("D1", 1, 1.4, -1.6),
    ("C7", 1, 0.0, -1.3), ("C15", 1, 0.0, -1.3),
    ("D2", 2, 0.0, -1.2), ("C2", 2, -1.3, 0.9), ("C58", 2, 0.0, -1.1),
    ("C1", 2, 1.6, 0.0), ("C1", 2, 1.6, 1.4),
    ("C5", 2, 1.1, 0.0), ("C11", 2, 0.0, 1.1),
    ("ROV2", 2, 0.0, 1.3), ("RUV0", 2, -0.8, 1.0),
    ("C50", 2, 0.0, 1.2), ("C57", 2, 1.0, 0.0), ("R51", 2, 0.0, -1.4),
    ("C52", 2, 1.5, 0.0), ("C53", 2, 1.5, 0.0), ("C54", 2, 1.5, 0.0), ("C55", 2, 1.5, 0.0), ("C56", 2, 0.0, -1.5),
    ("C20", 2, 0.9, 0.0), ("U2", 2, 0.0, -0.85), ("C22", 2, 0.0, 1.25), ("C23", 2, 0.0, 1.25), ("R21", 2, -1.0, 0.0),
    ("C30", 2, 0.9, 0.0), ("U3", 2, 0.0, -0.85), ("C32", 2, 0.0, 1.25), ("C33", 2, 0.0, 1.25), ("R31", 2, -1.0, 0.0),
    ("C40", 2, 0.55, 0.0), ("U4", 2, 0.0, -0.85), ("C42", 2, 0.0, 1.25), ("C43", 2, 0.0, 1.25), ("R41", 2, -1.0, 0.0),
]:
    gnd_via_near(ref, pin, dx, dy)

route([P("U1", 5), (127.8, 120.2), (127.8, 121.5)], 0.20, "F.Cu", "GND")
via((127.8, 121.5), "GND", 0.60, 0.30)

for ref, dxs in (("TPG1", (-0.55, 0.55)), ("TPG5", (-0.8, 0.0)), ("TPG2", (0.0,)), ("TPG3", (-0.55, 0.55)), ("TPG6", (-0.55, 0.55))):
    px, py = P(ref, 1)
    for dx in dxs:
        seg((px + dx, py), (px + dx, py + 1.75), 0.35, "F.Cu", "GND")
        via((px + dx, py + 1.75), "GND", 0.6, 0.3)


# =====================================================================
# COPPER ZONES & ROUNDED 3.0 mm EDGES
# =====================================================================
def zone(net, layer, prio, pts, clearance=0.20, min_thick=0.20):
    pstr = " ".join(f"(xy {x} {y})" for x, y in pts)
    return f"""\t(zone (net {NET_ID[net]}) (net_name "{NET_MAP[net]}") (layer "{layer}") (uuid "{uid(f"z.{net}.{layer}.{prio}")}")
\t\t(hatch edge 0.5)
\t\t(priority {prio})
\t\t(connect_pads (clearance {clearance}))
\t\t(min_thickness {min_thick})
\t\t(filled_areas_thickness no)
\t\t(fill yes (thermal_gap 0.35) (thermal_bridge_width 0.4))
\t\t(polygon (pts {pstr}))
\t)"""

def keepout_slot_v(cx, cy, half_travel, r, layers, n=24):
    pts = []
    for i in range(n + 1):
        a = math.pi + math.pi * i / n
        pts.append((round(cx + r * math.cos(a), 3), round(cy - half_travel + r * math.sin(a), 3)))
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((round(cx + r * math.cos(a), 3), round(cy + half_travel + r * math.sin(a), 3)))
    pstr = " ".join(f"(xy {x} {y})" for x, y in pts)
    lstr = " ".join(f'"{l}"' for l in layers)
    return f"""\t(zone (net 0) (net_name "") (layers {lstr}) (uuid "{uid(f"ko.{cx}.{cy}.{r}")}")
\t\t(hatch edge 0.5)
\t\t(keepout (tracks allowed) (vias allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))
\t\t(polygon (pts {pstr}))
\t)"""

def keepout_slot_h(cx, cy, half_travel, r, layers, n=24):
    pts = []
    for i in range(n + 1):
        a = math.pi / 2 + math.pi * i / n
        pts.append((round(cx - half_travel + r * math.cos(a), 3), round(cy + r * math.sin(a), 3)))
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n
        pts.append((round(cx + half_travel + r * math.cos(a), 3), round(cy + r * math.sin(a), 3)))
    pstr = " ".join(f"(xy {x} {y})" for x, y in pts)
    lstr = " ".join(f'"{l}"' for l in layers)
    return f"""\t(zone (net 0) (net_name "") (layers {lstr}) (uuid "{uid(f"koh.{cx}.{cy}.{r}")}")
\t\t(hatch edge 0.5)
\t\t(keepout (tracks allowed) (vias allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))
\t\t(polygon (pts {pstr}))
\t)"""

def rounded_rect_pts(x1, y1, x2, y2, r, segs=6):
    pts = []
    corners = [
        (x2 - r, y1 + r, -math.pi/2, 0),
        (x2 - r, y2 - r, 0, math.pi/2),
        (x1 + r, y2 - r, math.pi/2, math.pi),
        (x1 + r, y1 + r, math.pi, 3*math.pi/2),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(segs + 1):
            a = a0 + (a1 - a0) * i / segs
            pts.append((round(cx + r * math.cos(a), 3), round(cy + r * math.sin(a), 3)))
    return pts

gnd_poly = rounded_rect_pts(100.3, 105.9, 173.7, 141.1, 2.7)
zones = [
    zone("GND", "B.Cu", 0, gnd_poly, clearance=0.20),
    zone("GND", "F.Cu", 0, gnd_poly, clearance=0.20),
    keepout_slot_h(105.0, 109.2, 1.4, 3.2, ["F.Cu", "B.Cu"]),
    keepout_slot_h(105.0, 137.8, 1.4, 3.2, ["F.Cu", "B.Cu"]),
    keepout_slot_h(169.0, 109.2, 1.4, 3.2, ["F.Cu", "B.Cu"]),
    keepout_slot_h(169.0, 137.8, 1.4, 3.2, ["F.Cu", "B.Cu"]),
]

def edge_line(x1, y1, x2, y2):
    return f'\t(gr_line (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (uuid "{uid(f"ec.{x1}.{y1}.{x2}.{y2}")}"))'

def edge_arc(x1, y1, xm, ym, x2, y2):
    return f'\t(gr_arc (start {x1} {y1}) (mid {xm:.4f} {ym:.4f}) (end {x2} {y2}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (uuid "{uid(f"ea.{x1}.{y1}.{x2}.{y2}")}"))'

R = 3.0
d45 = R * math.sqrt(0.5)
YT, YB = 105.6, 141.4  # narrowed board: 74.0 x 35.8 mm
edges = [
    edge_line(100.0 + R, YT, 174.0 - R, YT),
    edge_arc(174.0 - R, YT, 174.0 - R + d45, YT + R - d45, 174.0, YT + R),
    edge_line(174.0, YT + R, 174.0, YB - R),
    edge_arc(174.0, YB - R, 174.0 - R + d45, YB - R + d45, 174.0 - R, YB),
    edge_line(174.0 - R, YB, 100.0 + R, YB),
    edge_arc(100.0 + R, YB, 100.0 + R - d45, YB - R + d45, 100.0, YB - R),
    edge_line(100.0, YB - R, 100.0, YT + R),
    edge_arc(100.0, YT + R, 100.0 + R - d45, YT + R - d45, 100.0 + R, YT),
]

def silk(txt, x, y, size=0.85, layer="F.SilkS", rot=0):
    mirror = " (justify mirror)" if layer == "B.SilkS" else ""
    return f'\t(gr_text "{txt}" (at {x} {y} {rot}) (layer "{layer}") (uuid "{uid(f"t.{layer}.{x}.{y}.{txt}")}") (effects (font (size {size} {size}) (thickness 0.15)){mirror}))'

silks = [
    silk("+", 108.0, 114.0, 1.3),
    silk("-", 108.0, 131.8, 1.3),
    silk("1S-4S MAX 17.5V", 107.8, 134.0, 0.8),
    # J3 pin labels: pin 2 above the header, pins 1 and 3 below (staggered so they do not read as one phrase)
    # J3 is a vertical column right behind J1: pin 1 SENSE (top), pin 2 ON/OFF, pin 3 GND (bottom)
    silk("SENSE", 121.6, 117.35, 0.8),
    silk("ON/OFF", 119.3, 121.9, 0.8, rot=90),
    silk("GND", 119.3, 125.75, 0.8, rot=90),
    silk("3S",  121.5, 130.3, 0.8),
    silk("2S",  125.0, 130.3, 0.8),
    silk("1S",  128.5, 130.3, 0.8),
    silk("OFF", 132.5, 130.3, 0.8),
    # Output pad grid labels: voltage above each column, row polarity in the gaps
    silk("VBAT", 165.15, 112.9, 0.8),
    silk("5V", 168.70, 112.9, 0.8),
    silk("12V", 172.25, 112.9, 0.8),
    silk("GND", 167.25, 122.7, 0.8),
    silk("+", 162.9, 125.9, 0.9),
    silk("9V", 165.15, 125.9, 0.8),
    silk("3.3V", 168.70, 125.9, 0.8),
    silk("GND", 168.70, 135.0, 0.8),

    silk("FLATLINER  |  LTC4368-1 1S-4S  |  REV 8.3",                        123.3, 106.85, 1.0,  "B.SilkS"),
    silk("IN: 1S-4S LiPo (MAX 17.5V) | OC ~6.25A (4.5A CONT)",       137.0, 109.6, 0.80, "B.SilkS"),
    silk("TOP JUMPERS: OPEN=4S(13.4V) 3S=10V 2S=6.7V 1S=3.4V",       137.0, 111.9, 0.80, "B.SilkS"),
    silk("OUT: VBAT 4.5A | 5V 4A(5Apk) | 12/9/3.3V 1A",     137.0, 114.2, 0.80, "B.SilkS"),
    silk("JPOFF START STATE: OPEN=ON  BRIDGED=OFF",                  137.0, 117.6, 0.80, "B.SilkS"),
    silk("CELL JUMPERS: BRIDGE ONLY ONE",                            137.0, 120.6, 0.80, "B.SilkS"),
    # Step-down note in the gap below CELL JUMPERS; x 141.3 (not 137) keeps line 2 clear of the J3 pad 3 mask opening and the logo
    silk("STEP-DOWN ONLY: OUTPUT CAN'T EXCEED BATTERY",              141.3, 122.8, 0.80, "B.SilkS"),
    silk("12V: 4S | 9V: 3S-4S | 5V/3.3V: 2S-4S | 1S: VBAT ONLY",       141.3, 125.0, 0.80, "B.SilkS"),
    silk("J3.2 ON/OFF: 3.3/5V=ON, GND=OFF, OPEN=JUMPER",             137.0, 130.3, 0.80, "B.SilkS"),
    silk("J3.1 SENSE = BATTERY VOLTAGE VIA 1K, NOT 3.3V SAFE",       137.0, 127.2, 0.80, "B.SilkS"),
    silk("CERN-OHL-S v2 | FORK: TKontu/ltc4368-2s-protector",        137.0, 133.5, 0.80, "B.SilkS"),
    silk("SRC: github.com/drgone/flatliner",                         137.0, 136.5, 0.80, "B.SilkS"),
]

net_decls = "\n".join(f'\t(net {i} "{n}")' for i, n in enumerate(NET_LIST))

pcb = f"""(kicad_pcb
	(version 20241229)
	(generator "pcbnew")
	(generator_version "9.0")
	(general
		(thickness 1.6)
		(legacy_teardrops no)
	)
	(paper "A4")
	(layers
		(0 "F.Cu" signal)
		(31 "B.Cu" signal)
		(32 "B.Adhes" user "B.Adhesive")
		(33 "F.Adhes" user "F.Adhesive")
		(34 "B.Paste" user)
		(35 "F.Paste" user)
		(36 "B.SilkS" user "B.Silkscreen")
		(37 "F.SilkS" user "F.Silkscreen")
		(38 "B.Mask" user)
		(39 "F.Mask" user)
		(44 "Edge.Cuts" user)
		(46 "B.CrtYd" user "B.Courtyard")
		(47 "F.CrtYd" user "F.Courtyard")
		(48 "B.Fab" user)
		(49 "F.Fab" user)
	)
	(setup
		(stackup
			(layer "F.SilkS" (type "Top Silk Screen"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (color "Green") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "core") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (color "Green") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen"))
			(copper_finish "HASL lead-free")
			(dielectric_constraints no)
		)
		(pad_to_mask_clearance 0.05)
		(solder_mask_min_width 0.1)
		(allow_soldermask_bridges_in_footprints no)
		(pcbplotparams
			(layerselection 0x00010fc_ffffffff)
			(plot_on_all_layers_selection 0x0000000_00000000)
			(disableapertmacros no)
			(usegerberextensions yes)
			(usegerberattributes yes)
			(usegerberadvancedattributes yes)
			(creategerberjobfile yes)
			(dashed_line_dash_ratio 12.000000)
			(dashed_line_gap_ratio 3.000000)
			(svgprecision 4)
			(plotframeref no)
			(viasonmask no)
			(mode 1)
			(useauxorigin no)
			(hpglpennumber 1)
			(hpglpenspeed 20)
			(hpglpendiameter 15.000000)
			(pdf_front_fp_property_popups yes)
			(pdf_back_fp_property_popups yes)
			(dxfpolygonmode yes)
			(dxfimperialunits yes)
			(dxfusepcbnewfont yes)
			(psnegative no)
			(psa4output no)
			(plotreference yes)
			(plotvalue no)
			(plotfptext yes)
			(plotinvisibletext no)
			(sketchpadsonfab no)
			(subtractmaskfromsilk yes)
			(outputformat 1)
			(mirror no)
			(drillshape 1)
			(scaleselection 1)
			(outputdirectory "")
		)
	)
{net_decls}
{chr(10).join(fp_blocks)}
{chr(10).join(edges)}
{chr(10).join(silks)}
{chr(10).join(tracks)}
{chr(10).join(vias)}
{chr(10).join(zones)}
)
"""

with open(OUT_PCB, "w") as f:
    f.write(pcb)
print(f"Wrote {OUT_PCB}: {len(COMPONENTS)} footprints, {len(tracks)} segments, {len(vias)} vias")

# Fill copper zones so DRC, Gerbers, and renders always have filled GND pours
try:
    import pcbnew
    _bd = pcbnew.LoadBoard(OUT_PCB)
    pcbnew.ZONE_FILLER(_bd).Fill(_bd.Zones())
    pcbnew.SaveBoard(OUT_PCB, _bd)
    print("Filled copper zones via pcbnew.")
except Exception as _e:
    print("Warning: could not auto-fill zones:", _e)
