# Flatliner Rev 8.3 pre-order audit for PCBWay full turnkey assembly

Checked 2026-12-22 on the regenerated Rev 8.3 files in this repository. Nothing was uploaded, ordered or pushed.
No board has been built yet, so every electrical figure is from datasheets or calculation, not measurement.

## Summary

- No problem was found that would make a bad board.
- The approved Rev 8.3 fixes are in: 33 vias 0.55 -> 0.60 mm, 258 silkscreen strokes 0.12 -> 0.15 mm, silkscreen moved or trimmed to >= 0.15 mm from pads.
- DRC is clean under the project rules, PCBWay's official KiCad rules and the community 2-layer 1 oz rules.
- Findings that were not changed because they touch part values on the PCB, or need a decision:
  1. 46 schematic-parity warnings: PCB footprint value text is stale on some parts (for example C52-C56 say "22uF 16V" on the PCB, schematic and BOM say 10uF 50V). The schematic, BOM and CPL agree with each other. Assembly follows the BOM, so this does not change the built board, but the PCB value text should be updated from the schematic in a later revision.
  2. Land patterns: U1 MSOP-10 pads are longer than LTC's recommended layout (pad length 1.625 mm vs 0.889 mm; inner gap 2.60 mm vs 3.20-3.45 mm). L4 pads are larger than Sunltech's recommended land (outer span 8.40 mm vs 7.5 mm, pad length 3.4 mm vs 3.0 mm). Both are inherited and were not changed; recommend reviewing before a production run.
  3. Q2/Q3 drain thermal pad gets paste over the full pad area (100 %). Acceptable for assembly, but a window-pane stencil may be better if voids show up.

## Fixes made in Rev 8.3

| Item | Change |
|---|---|
| Vias | 33 vias 0.55/0.30 mm -> 0.60/0.30 mm. Now 91 vias 0.60/0.30 and 13 vias 0.80/0.40 (104 total). |
| Silkscreen width | 258 footprint silkscreen strokes 0.12 -> 0.15 mm. |
| Silkscreen clearance | Test-point outlines moved out (40 lines on 10 test points), L4 corner ticks pulled back, J1 arc and short line moved, U5 pin-1 dot moved 0.08 mm away from pad 1, J1 left body line moved 0.05 mm in from the board edge. |
| Libraries | Test point and L4 footprints copied into `hardware/ltc4368.pretty`; J1 and U5 library copies updated. Library mismatch count 0. |
| Rules | Project: minimum silkscreen width 0.15, minimum silkscreen clearance 0.15, minimum via annular ring 0.15, minimum via diameter 0.60; silkscreen overlap, silkscreen over copper and library mismatch set to error. Custom rules for via annular ring and via diameter. |
| Revision text | Bottom silkscreen, schematic title block and titles, README, mechanical README, bench test and scripts say Rev 8.3. |
| Other | J3 marked DNP and excluded from BOM on the PCB (it was DNP only in the schematic and BOM). D1 LCSC field in the schematic corrected from C85475 (a Phoenix Contact terminal block on LCSC) to C83332 (SMBJ26CA). Schematic title block size corrected from 74x46 mm to 74x35.8 mm. BOM manufacturer names corrected to the LCSC brand: L4 Sunltech, R4 Milliohm, C1 DMBJ. |

Unchanged, checked by comparison with Rev 8.2: board outline, slots, XT60 position, all 92 footprint positions and rotations, pads, and tracks other than the 33 via diameters.

## A. Rule checks

| Check | Result |
|---|---|
| ERC | 0 errors, 148 warnings (119 library symbol mismatch, 18 library "Local" not in config, 11 unconnected wire ends). Same as Rev 8.2. |
| DRC, project rules, with schematic parity | 0 violations, 0 unconnected, 46 parity warnings (footprint value text differs from schematic) |
| DRC, PCBWay official KiCad rules | 0 |
| DRC, community 2-layer 1 oz rules (includes 0.15 mm annular ring) | 0 |
| `scripts/check_board.py` | 0 failures. Includes via annular ring >= 0.15 on 104 vias, silkscreen strokes >= 0.15 on 259 graphics, silkscreen >= 0.15 from same-side pads, library mismatch 0, BOM 73 = PCB 73, CPL 72 top. |

Sources: `/workspace/pcbway-drc/kz/KiCAD_Custom_DRC_Rules_for_PCBWay/KiCAD_Custom_DRC_Rules_for_PCBWay.kicad_dru`, `/workspace/pcbway-drc/community2L.kicad_dru`, https://www.pcbway.com/capabilities.html (annular ring 0.15 mm, legend line width 0.15 mm).

## B. Factory files

`manufacturing/flatliner-gerbers.zip` has 13 files: F/B copper, F/B mask, F paste, F/B silkscreen, Edge.Cuts, PTH and NPTH drill, two drill maps, job file. Layer images are in `audit_images/` and were viewed:

- Outline: one closed outline, centreline 74.0 x 35.8 mm (stroke box 74.1 x 35.9 with the 0.1 mm line).
- Drills: 115 plated + 4 non-plated items, all 119 match the board in position, size and plating. NPTH: four 3.2 x 6.0 mm slots. PTH includes J1 and J3 holes and two 0.85 x 1.95 mm plated J1 slots.
- Gerbers vs board geometry: largest boundary deviation 0.005 mm on copper, paste, silk and outline; 0.035 mm on mask (corner rounding). Areas agree within 0.7 mm2.
- Mask: openings on pads, test points, jumpers and the output pad grid; J1 pads open on both sides.
- Paste: 183 polygons, none outside a mask opening. No paste on test points, solder jumpers, slots, J1 or J3. U5 thermal pad paste is about 49 % of the pad; Q2/Q3 thermal pads have paste over the full pad.
- Silkscreen: top reads correctly (not mirrored). Bottom is mirrored when seen from the top, which is correct for bottom-side printing; the bottom render reads correctly and says REV 8.3.
- Job file says revision "rev?" and size 74.1 x 35.9 (includes the outline stroke). Informational only.

## C. Parts list

Reconciliation: schematic 74 real parts = BOM 74 designators (73 fitted + J3 DNP); MPN fields match on every designator. BOM quantities add to 73. CPL has 72 top SMD placements = 73 fitted minus the through-hole J1. Test points, solder jumpers and slots are excluded. The PCBWay BOM has the same designators and MPNs, with manufacturer and manufacturer part number on every fitted line.

Stock below was read on 2026-12-22 from LCSC product pages (`https://www.lcsc.com/product-detail/<code>.html`), except L1-L3.

| Designator | MPN | Maker (LCSC) | LCSC | Package | Stock | Need for 5 / 10 / 20 boards | Datasheet check |
|---|---|---|---|---|---:|---|---|
| U1 | LTC4368IMS-1#PBF | Analog Devices | not on LCSC | MSOP-10 | DigiKey 210, Active | 5 / 10 / 20 | LTC4368 datasheet: IMS-1 is -40 to 85 C; CMS-1 is 0 to 70 C |
| U2-U4 | LMR54410DBVR | TI | C3200265 | SOT-23-6 | 33,666 | 15 / 30 / 60 | 4-36 V, 1 A, 1.1 MHz |
| U5 | LMR51450SDRRR | TI | C6890985 | WSON-12 3x3 | 16,198 | 5 / 10 / 20 | 4-36 V, 5 A |
| Q2, Q3 | APG095N01G | Allpower | C2840979 | PDFN-8 5x6 | 3,310 | 10 / 20 / 40 | 100 V, 9.5 mOhm at 10 V |
| D1 | SMBJ26CA | Littelfuse | C83332 | SMB | 17,200 | 5 / 10 / 20 | 26 V bidirectional, VC 42.1 V |
| D2 | SMAJ18A | Littelfuse | C148219 | SMA | 10,160 | 5 / 10 / 20 | 18 V unidirectional, VC 29.2 V |
| L1-L3 | SWPA5040S100MT | Sunlord | C84608 | 5x5 | SZLCSC 6,274, "has stock now: yes", cycle normal | 15 / 30 / 60 | 10 uH, 2.9 A Isat, 2.1 A Irms, 83 mOhm |
| L4 | SLO0630H3R3MTT | Sunltech | C207839 | 7.3x6.6 | 790 | 5 / 10 / 20 | 3.3 uH, 12 A Isat, 6 A Irms |
| R4 | HoJLR1206-1W-8mR-1% | Milliohm | C2904215 | 1206 | 4,400 | 5 / 10 / 20 | 8 mOhm 1 % 1 W |
| C1 | RVT1H470M0607 | DMBJ | C970679 | 6.3x7.7 | 14,160 | 5 / 10 / 20 | 47 uF 50 V, polarized |
| C2 etc (17) | CL31A106KBHNNNE | Samsung | C13585 | 1206 | 27,490 | 85 / 170 / 340 | 10 uF 50 V X5R |
| C7, C15 | CL31B105KBHNNNE | Samsung | C1848 | 1206 | 366,860 | 10 / 20 / 40 | 1 uF 50 V X7R |
| C5 | CL21B224KBFNNNE | Samsung | C5378 | 0805 | 215,150 | 5 / 10 / 20 | 220 nF 50 V |
| C21 etc (5) | CC0603KRX7R9BB104 | Yageo | C14663 | 0603 | 661,200 | 25 / 50 / 100 | 100 nF 50 V |
| C11 | CL10B332KB8NNNC | Samsung | C1613 | 0603 | 173,020 | 5 / 10 / 20 | 3.3 nF 50 V |
| C59 | CL10C101JB8NNNC | Samsung | C14858 | 0603 | 1,869,200 | 5 / 10 / 20 | 100 pF 50 V C0G |
| 0603 resistors (14 lines) | 0603WAF...T5E | UNI-ROYAL | various | 0603 | lowest 9,200 (R40) | up to 4 per board | 1 %, 0.1 W, 75 V |
| J1 | XT60PW-M | Amass | C98732 | THT | 81,985 | 5 / 10 / 20 | 35 A, 80 V DC |
| Q4 | MMBT3904 | JSCJ | C20526 | SOT-23 | 2,772,950 | 5 / 10 / 20 | NPN 40 V |
| Q5 | 2N7002 | JSCJ | C8545 | SOT-23 | 3,955,300 | 5 / 10 / 20 | 60 V |
| D3 | 1N4148WS | JSCJ | C2128 | SOD-323 | 2,433,250 | 5 / 10 / 20 | 100 V |
| D4 | MM3Z12VT1G | onsemi | C236177 | SOD-323 | 26,400 | 5 / 10 / 20 | 12 V zener |
| J3 | not fitted | | | | | | DNP |

L1-L3 (C84608): the LCSC international page returns "Page Not Found", but the LCSC China page https://item.szlcsc.com/85779.html lists C84608 SWPA5040S100MT with stock 6,274 and normal lifecycle. The JLCPCB page https://jlcpcb.com/partdetail/Sunlord-SWPA5040S100MT/C84608 lists it as buyable. DigiKey lists it Active with 0 in stock (https://www.digikey.com/en/products/detail/shenzhen-sunlord-electronics-co-ltd/SWPA5040S100MT/14119992). Stock is enough for 20 boards; PCBWay should confirm it can source it.

Risk notes: L4 has the lowest stock (790) but needs only 20 for 20 boards. U1 is DigiKey stock 210, enough for 20 boards plus spares; DigiKey shows a 42-week manufacturer lead time if stock runs out. All LCSC lines show lifecycle "normal". Mouser pages could not be read from here (403), so Mouser stock is not checked.

PCBWay format: https://www.pcbway.com/assembly-file-requirements.html asks turnkey BOMs for manufacturer name and manufacturer part number, and centroid files with designator, X, Y, rotation and side. `flatliner-rev8.3-pcbway-bom.csv` follows PCBWay's sample BOM columns; `flatliner-rev8.3-pcbway-cpl.csv` has Designator, Mid X, Mid Y, Layer, Rotation in mm.

## D. Pinouts

Schematic netlist vs board: all 206 numbered pads match net for net (0 mismatches).

| Part | Datasheet pins | Board / schematic | Result |
|---|---|---|---|
| U1 LTC4368 | 1 VIN, 2 UV, 3 OV, 4 RETRY, 5 GND, 6 SHDN, 7 FAULT, 8 VOUT, 9 SENSE, 10 GATE | same nets; FAULT left open (allowed) | OK |
| U2-U4 LMR54410 | 1 CB, 2 GND, 3 FB, 4 EN, 5 VIN, 6 SW | CB to bootstrap cap, GND, FB, EN and VIN on VOUT, SW to inductor | OK |
| U5 LMR51450 | 1-3 SW, 4 BOOT, 5 PG, 6 RT, 7 FB, 8 AGND, 9 EN, 10-12 VIN, 13 PGND | SW, BOOT, PG open (allowed), RT to GND (sets 1 MHz per datasheet), FB, AGND GND, EN and VIN on VOUT, PGND GND | OK |
| Q2 | pins 1-3 S, 4 G, 5 D | S FET_MID, G GATE, D VIN | OK |
| Q3 | pins 1-3 S, 4 G, 5 D | S FET_MID, G GATE, D SENSE | OK (sources tied, back to back) |
| Q4 MMBT3904 | 1 B, 2 E, 3 C | B ONB, E GND, C QG | OK |
| Q5 2N7002 | 1 G, 2 S, 3 D | G QG, S GND, D SHDN | OK |
| D2 SMAJ18A | cathode = band | cathode (pad 1) on VOUT, anode GND | OK |
| D3 1N4148WS | cathode = band | cathode on ON, anode GND (reverse clamp) | OK |
| D4 MM3Z12V | cathode = band | cathode on QG, anode GND | OK |
| D1 SMBJ26CA | bidirectional | VIN to GND | OK |
| C1 | + pad 1 | + on VOUT, - on GND | OK |
| J1 XT60PW-M | | pad 2 (+) VIN at Y 119.4, above pad 1 (-) GND at Y 125.5; + silk above, - silk below | OK, + on top viewed from the mating side |

Datasheets opened this run: LTC4368 (ADI), LMR54410 and LMR51450 (TI, LCSC copies), APG095N01G (Allpower), MMBT3904, 2N7002, 1N4148WS (JSCJ), MM3Z12V (onsemi), SMBJ and SMAJ (Littelfuse), RVT electrolytic (DMBJ), SWPA5040S (Sunlord), SLO0630H (Sunltech), XT60PW-M (Amass). Copies are in the audit scratch folder, not committed.

## E. Rotations

CPL X/Y/rotation equal the board footprint positions and rotations for all 72 placements (0 differences). CPL Y is negative, the same as the Gerber and drill coordinates, so the origin matches. All placements are Top.

| Designator | CPL rotation | Pin 1 / cathode / + on board (top view) | Independent check from CPL + paste Gerber |
|---|---:|---|---|
| U1 | 0 | left, upper pin | paste pad found |
| U2, U3, U4 | 90 | bottom, left pin | paste pad found |
| U5 | 180 | right, lower pin | paste pad found |
| Q2 | 180 | right, lower pin | paste pad found |
| Q3 | 0 | left, upper pin | paste pad found |
| Q4, Q5 | 180 | right, lower pin | paste pad found |
| D1 | 270 | banded pad on top | paste pad found |
| D2 | 0 | cathode left | paste pad found |
| D3 | 0 | cathode left | paste pad found |
| D4 | 90 | cathode bottom | paste pad found |
| C1 | 0 | + left | paste pad found |

Overlay: `audit_images/cpl_rotation_overlay.png`, drawn from the CPL file and the factory Gerbers.

PCBWay does not publish how its machines define 0 degrees for each package, and parts in tape can be rotated relative to the footprint zero. So every angle above can only be finally confirmed in PCBWay's own engineering preview. The assembly note `ASSEMBLY_NOTE_PCBWAY.md` lists the expected pin-1 and polarity positions for that preview.

## F. Second method

Method 1 read pin-1 pads from the board file with pcbnew. Method 2 (`rotcheck83.py`, scratch) took only the CPL file and the paste Gerber, rotated each part's library pin-1 offset by the CPL angle, and checked that a paste pad is there. Both agree on all 14 polarized or multi-pin parts, with 0 disagreements.

## Not confirmed

- PCBWay's own rotation convention and engineering review.
- Whether PCBWay can source L1-L3 C84608 and U1 LTC4368IMS-1#PBF.
- Mouser stock.
- Real board behaviour: nothing has been built; run BENCH_TEST.md on a current-limited supply before a LiPo.
