# Design notes (Rev 8.4)

For anyone who changes the design. All figures are calculated or simulated, not measured. The scripts [scripts/calc_dividers.py](../scripts/calc_dividers.py) and [scripts/calc_onoff.py](../scripts/calc_onoff.py) repeat these calculations.

## Cutoff and trip thresholds

The LTC4368-1 switches at 0.500 V.

**UV.** From VIN: R7 (150k), RUV4 (1M), RUV3 (1M), RUV2 (1M), RUV1A (510k) + RUV1B (200k), RUV0 (150k), GND. Cutoff V = 0.500 x (Rtop + RUV0) / RUV0.

| Setting | Rtop | Nominal | Worst case |
|---|---|---|---|
| 4S | 3.860M | 13.37 V | 12.90-13.85 V |
| 3S | 2.860M | 10.03 V | 9.69-10.39 V |
| 2S | 1.860M | 6.70 V | 6.48-6.93 V |
| 1S | 0.860M | 3.37 V | 3.26-3.49 V |

R7 sits above every jumper tap, so a bridged jumper cannot short VIN to GND. The lowest bridged jumper sets the cutoff.

**OV.** ROV1A-ROV1C (2.561M) over ROV2 (75k): 17.57 V nominal, 16.98-18.19 V worst case.

**Overcurrent.** R4 is 8 mΩ. Trip = 50 mV / R4 = 6.25 A nominal, 4.95-7.58 A worst case.

**Q5 leakage** from SHDN to GND lowers the cutoff by about 12 mV at 25 °C (80 nA maximum), or about 0.15 V at an assumed hot 1 µA.

## Part choices

- U1 LTC4368IMS-1#PBF: industrial, -40 to 85 °C. Do not substitute LTC4368CMS-1 (0 to 70 °C).
- Q2, Q3 APG095N01G: 9.5 mΩ at 10 V gate drive, 13 mΩ at 4.5 V. 1S gate drive is about 4.5-5.6 V.
- U5 LMR51450SDRRR (5 V): feedback R50 33k / R51 6.2k, L4 3.3 µH.
- U2-U4 LMR54410DBVR: 12 V feedback R20 51k / R21 3.6k, 9 V R30 51k / R31 4.99k, 3.3 V R40 69.8k / R41 22k (3.338 V nominal, 3.198-3.518 V worst case). L1-L3 10 µH. U4 runs from protected VBAT.
- ON/OFF: R15 (2M) turns Q4 (MMBT3904) on through R16 (22k). JPOFF and R17 (22k) turn Q4 off. Q4 drives Q5 (2N7002), which only pulls SHDN low. D3 (1N4148WS) clamps ON/OFF on reverse battery. D4 (MM3Z12V) clamps the Q5 gate.
- INH (Rev 8.4, J3.3): Q6 (2N7002, C8545) with R19 (22k, C31850) gate pull-down pulls Q4's base (`ONB`) to GND when driven high (3.3–12 V recommended, 16.8 V max within ±20 V Vgs rating), adding zero leakage to `SHDN`. Verified in ngspice across 1S–4S (3.4–16.8 V) and 25–85 °C: open/GND INH keeps Q4 solidly on (`V(qg) <= 14.3 mV`, `V(shdn) = VIN`), and worst-case `Vgs(th) = 2.5 V` at 3.198 V (low 3.3 V rail) pulls `V(onb) <= 2.0 mV` and `V(shdn) <= 0.06 mV` even while overriding `ON = 5.0 V`. Reuses two existing BOM parts (75 fitted parts total; 75 x 8 = 600).

## Thermal and current basis

- **5 V:** RθJA about 40-50 °C/W, IC loss about 2.5-2.8 W at 5 A from 16.8 V.
- **12 V and 9 V:** SOT-23-6 RθJA about 110-130 °C/W, minimum peak current limit 1.25 A. Together they heat each other, so 0.7-0.8 A each.
- **3.3 V:** about 0.6 W loss at 1 A, a 48-79 °C rise, about 75-105 °C junction, with the other outputs unloaded.
- **VBAT:** narrowest ground return about 3.14 mm on B.Cu, about 6 °C rise at 4.5 A (IPC-2221). Input path about 2.15 mm, about 12 °C rise.

## Off-state drain

About 26 µA at 13.4 V after a trip. Commanded off: 26 µA (3.6 V) to 130 µA (18.2 V).
