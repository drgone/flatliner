#!/usr/bin/env python3
"""Build the PCBWay turnkey BOM and centroid files for Rev 8.3 from the exported BOM/CPL.

Column layout follows PCBWay's assembly file requirements page
(https://www.pcbway.com/assembly-file-requirements.html) and PCBWay's sample BOM:
Item #, Designator, Qty, Manufacturer, Mfg Part #, Description / Value, Package/Footprint, Type, Notes.
J3 is listed as DNP. J1 (XT60PW-M) is through-hole and is not in the centroid file.
"""
import csv, os, re
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MFG = os.path.join(REPO, 'manufacturing')
OUT = os.path.join(MFG, 'pcbway')
os.makedirs(OUT, exist_ok=True)

bom = list(csv.DictReader(open(os.path.join(MFG, 'flatliner-bom.csv'))))
rows = []
for i, b in enumerate(bom, 1):
    asm = b['Assembly']
    typ = 'DNP' if asm == 'DNP' else ('THT' if asm.startswith('THT') else 'SMD')
    desc = b['Comment']
    for sep in ('; LCSC', '; DigiKey', '; JLCPCB', ' (LCSC', ' (JLCPCB', ' (LCSC/'):
        if sep in desc:
            desc = desc.split(sep)[0]
    desc = desc.strip()
    if desc.count('(') > desc.count(')'):
        desc += ')' 
    note = []
    if b['LCSC Part #']:
        note.append('LCSC ' + b['LCSC Part #'])
    if b['Designator'] == 'U1':
        note.append('DigiKey 505-LTC4368IMS-1#PBF-ND; do not substitute LTC4368CMS-1 (0-70 C)')
    if b['Designator'] == 'D1':
        note.append('bidirectional TVS')
    if b['Designator'] == 'J1':
        note.append('through-hole, horizontal; + pin on top as viewed from the mating side')
    if typ == 'DNP':
        note = ['DO NOT FIT: J3 header is not populated']
        mfr, mpn = '', ''
    else:
        mfr, mpn = b['Manufacturer'], b['MPN']
    rows.append([i, b['Designator'], b['Qty'], mfr, mpn, desc, b['Footprint'], typ, '; '.join(note)])

with open(os.path.join(OUT, 'flatliner-rev8.3-pcbway-bom.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Item #', 'Designator', 'Qty', 'Manufacturer', 'Mfg Part #', 'Description / Value', 'Package/Footprint', 'Type', 'Your Instructions / Notes'])
    w.writerows(rows)

cpl = list(csv.DictReader(open(os.path.join(MFG, 'flatliner-cpl.csv'))))
with open(os.path.join(OUT, 'flatliner-rev8.3-pcbway-cpl.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    for c in cpl:
        w.writerow([c['Designator'], c['Mid X'], c['Mid Y'], 'Top' if c['Layer'].lower() == 'top' else c['Layer'], c['Rotation']])
fitted = sum(int(r[2]) for r in rows if r[7] != 'DNP')
print(f'PCBWay BOM: {len(rows)} lines, {fitted} fitted parts; CPL: {len(cpl)} placements')
