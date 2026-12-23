# Assembly note for PCBWay: Flatliner Rev 8.4 (LTC4368-1 1S-4S LiPo cutoff board, 74.0 x 35.8 mm, 2 layers)

Please check these points in your engineering preview before assembly.

1. **J3 is not fitted (DNP).** J3 is the 4-pin 2.54 mm through-hole header position directly behind the XT60 connector (J1). Leave those four plated holes empty. J1 (Amass XT60PW-M, horizontal, through-hole) is fitted.
2. **One-sided assembly.** All 74 SMD parts are on the top side (+ 1 THT J1 = 75 fitted parts total; 75 x 8 = 600 parts for an 8-board lot). Nothing is placed on the bottom.
3. **Solder jumpers stay open.** JPU1, JPU2, JPU3 and JPOFF are open solder jumpers. Do not bridge them with solder.
4. **Test points stay bare.** TP1-TP3, TP5, TP6 and TPG1-TPG3, TPG5, TPG6 are bare copper pads with no paste.
5. **U1 must be LTC4368IMS-1#PBF** (industrial, -40 to 85 C). Do not substitute LTC4368CMS-1 (0 to 70 C) or the -2 version.
6. **Pin 1 and polarity, top view** (expected positions on the board):

| Part | Package | CPL rotation | Pin 1 / cathode / + is on the |
|---|---|---:|---|
| U1 LTC4368IMS-1 | MSOP-10 | 0 | left side, upper pin (pin 1 = VIN) |
| U2, U3, U4 LMR54410DBVR | SOT-23-6 | 90 | bottom side, left pin (pin 1 = CB) |
| U5 LMR51450SDRRR | WSON-12 | 180 | right side, lower pin (pin 1 = SW); thermal pad to GND |
| Q2 APG095N01G | PDFN5x6 | 180 | pin 1 (source) at the right side, lower pin; gate is the right-side upper pin |
| Q3 APG095N01G | PDFN5x6 | 0 | pin 1 (source) at the left side, upper pin; gate is the left-side lower pin |
| Q4 MMBT3904 | SOT-23 | 180 | pin 1 (base) at the right side, lower pin |
| Q5 2N7002 | SOT-23 | 180 | pin 1 (gate) at the right side, lower pin |
| Q6 2N7002 | SOT-23 | 0 | pin 1 (gate) at the left side, upper pin |
| D1 SMBJ26CA | SMB | 270 | bidirectional; banded end on the top pad (GND side) |
| D2 SMAJ18A | SMA | 0 | cathode band on the left pad (VOUT side) |
| D3 1N4148WS | SOD-323 | 0 | cathode band on the left pad (ON side) |
| D4 MM3Z12VT1G | SOD-323 | 90 | cathode band on the bottom pad (QG side) |
| C1 47 uF 50 V | SMD electrolytic 6.3 x 7.7 | 0 | positive pad on the left (VOUT side); negative stripe on the right (GND side) |

The placement overlay `audit_images/cpl_rotation_overlay.png` shows each of these with the pin-1 / cathode / + pad marked.

7. **Centroid file**: `flatliner-rev8.4-pcbway-cpl.csv`, millimetres, top side only, 74 placements, rotations are KiCad rotations (counter-clockwise as seen from the top). Coordinates use the same origin as the Gerbers and drill files.
8. **J1 polarity**: on the XT60PW-M, the + pin (VIN) is the upper pin and the - pin (GND) is the lower pin, viewed from the mating side. The silkscreen marks + and - beside the connector.
