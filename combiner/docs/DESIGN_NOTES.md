# COMBINER design notes (Rev 1.0)

These notes keep the hold-up and safety engineering details for the Lobetek COMBINER Rev 1.0. For user operation, see [../README.md](../README.md).

## 5 V and 3.3 V hold-up — single Eaton 5 F supercap

C10 is one fitted Eaton PHV-5R4H505-R horizontal THT supercapacitor on HOLD_CAP. C10 is 5.4 V max working, 6.0 V surge, 5.0 F nominal, and 70 mOhm max ESR at 100 Hz. The body is 32.5 × 21.3 × 11.0 mm max, with 5.3 mm lead pitch. The footprint is `ORC:Eaton_PHV-5R4H505-R`. The 3D model is `3dmodels/Eaton_PHV-5R4H505-R.wrl`. Do not reflow-solder C10. Wave-solder or hand-solder C10.

The board outline is 94.0 x 88.0 mm. Four M3 corner holes mount the board at 85.0 x 79.0 mm spacing. C10 sits along the bottom edge, above the bottom strap and zip slots. The board has 4 layers and 1 oz copper. All SMD parts are on F.Cu.

Charge path: 5V_OUT -> R15 -> R16 -> R17 -> HOLD_CAP. Each resistor is Bourns CRM2512-FX-1R60ELF, 1.60 ohm, 2 W. Series resistance is 4.80 ohm. Peak charge current is 1.03 A (DERIVED, 5.0 V / (4.80 ohm + 0.07 ohm)). Peak power is 1.69 W per resistor. RC tau is 24.4 s, about 73 s to 95 percent.

Discharge path: HOLD_CAP -> U12 TPS259470ARPWR eFuse -> 5V_OUT. U12 IN is on HOLD_CAP and U12 OUT is on 5V_OUT. U12 always-on true reverse-current blocking stops 5V_OUT from charging HOLD_CAP backwards. Charging goes only through the resistor string.

Instantaneous ESR plus eFuse droop at handoff is 98.2 mOhm (DERIVED, 70 mOhm + 28.2 mOhm). Droop is 98 mV at 1 A, 196 mV at 2 A, and 295 mV at 3 A. 5 V ride-through down to 4.50 V is 2.01 s at 1 A, 0.76 s at 2 A, and 0.34 s at 3 A, with C = 5.0 F nominal.

The input LM74700 / CSD17576Q5B paths have the FET source on IN1/2/3_5V and drain on 5V_OUT. The input paths block reverse current from 5V_OUT into the inputs. CHAIN OUT is the D12/D13 diode-OR of IN1_5V, IN2_5V and IN3_5V, not HOLD_CAP.

### 3.3 V hold-up

U14 is TI TLV75801PDBVR, fed from 5V_OUT after U12. C14 (1 uF) is on U14 IN. C16 (1 uF) is on U14 OUT. U14 EN is tied to 5V_OUT.

R26 = 4.7 kOhm 1% and R27 = 1.0 kOhm 1% set 3V3_HOLDUP to 3.135 V typ (3.05–3.22 V worst case).

U13 is TI LM66200DRLR. U13 OR-s 3V3_IN_OR (U11 output, 3.30 V from Flatliner) and 3V3_HOLDUP onto 3V3_OUT. During normal operation U13 selects the Flatliner 3.3 V rail. During handoff U13 switches to 3V3_HOLDUP, about 3.115 V typ at 500 mA.

3.3 V ride-through lasts until 5V_OUT drops to 3.275 V (DERIVED, 3.135 V + 0.140 V). Ride-through is 16.8 s at 0.5 A on 3.3 V only, or 3.82 s at 2.0 A combined (1.5 A 5 V + 0.5 A 3.3 V).

## Safety Additions (Rev 1.0 Pre-Fab)

- **Hold-up discharge eFuse (`U12`):** TI `TPS259470ARPWR` on `HOLD_CAP -> 5V_OUT`. U12 is VQFN-HR-10 `RPW0010A`, 2×2 mm, 28.2 mΩ typ Ron, always-on TRCB, auto-retry.
  - `R18 = 604 Ω 1%` sets `I_LIM = 5.52 A` typ (`4.97–6.07 A`). The scalable fast-trip is `~11.0 A` in `500 ns`. The fast-trip clamps hard `5V_OUT` shorts.
  - `R19 / R20 = 47 kΩ / 12.4 kΩ 1%` sets `OVLO = 5.75 V` typ rising (`5.22 V` falling).
  - `R21 = 1 MΩ 1%` pulls `EN/UVLO` to `HOLD_CAP` (internal UVP `2.53 V`). `C15 = 100 nF` is local `IN` decoupling.
- **Rail overvoltage TVS clamps:**
  - `D14` (`5V_OUT -> GND`): Nexperia `PTVS5V0S1UR,115`. D14 is SOD-123W, 400 W. `V_RWM = 5.0 V`. `V_BR = 6.4–7.0 V`. `V_CL = 9.2 V @ 43.5 A`. `I_RM = 5 µA` typ.
  - `D15` (`3V3_OUT -> GND`): Nexperia `PTVS3V3S1UR,115`. D15 is SOD-123W, 350 W. `V_RWM = 3.3 V`. `V_BR = 5.2–6.0 V`. `V_CL = 8.0 V @ 43.8 A`. `I_RM = 5 µA` typ. D15 protects `U10`/`U11`/`U13` LM66200 6.0 V abs max.
- **Fitted placements (PCBWay 6-board run):** 97/board (90 SMD + 7 THT: 6× 1×2 headers + 1× C10 supercap; 582 total < 600). 14 THT joints/board (84 total ≤ 100). JP7 is a copper solder jumper and is not a fitted part.

## Input status LEDs and LED EN

- D16/R22, D17/R23, and D18/R24 show when IN1_3V3, IN2_3V3, and IN3_3V3 are on.
- The LEDs are Lite-On LTST-C190GKT. The resistors are 680 ohm, the same parts as D11 and R5.
- At 3.3 V the LED current is about 1.0 mA to 2.5 mA (DERIVED). This uses the datasheet VF range 1.6 V to 2.6 V at 20 mA (SOURCED, Lite-On LTST-C190GKT DS-22-98-0011 Rev G).
- JP7 (LED EN) is a normally closed solder jumper from `5V_OUT` to `LED_GATE`. JP7 drives four `2N7002E` low-side switches (`Q14`–`Q17`) with `R25` (1 MΩ) pull-down to `GND`. JP7 has no BOM part.
- `Q14` switches `D7` (`VBAT_OUT`). `Q15` switches `D8` (`12V_OUT`). `Q16` switches `D9` (`9V_OUT`). `Q17` switches the low-voltage group (`D10`, `D11`, `D16`, `D17`, `D18` on `LED_GND_LOW`).
- As built, the copper bridge is closed and all 8 status LEDs work.
- Cut the bridge for dark mode. `R25` pulls `LED_GATE` to 0 V and turns `Q14`–`Q17` off for 0 mA LED draw. Each high-voltage LED has its own isolated 60 V switch. Dark mode is safe on 4S LiPo with zero reverse-bias across any LED. Add solder to close the bridge again.
