# COMBINER design notes (Rev 1.0)

These notes keep the hold-up and safety engineering details for the Lobetek COMBINER Rev 1.0. For user operation, see [../README.md](../README.md).

## 5 V hold-up — fitted parallel pair

C10 and C14 are both fitted CAP-XX DMF4B5R5G105M3DTA0 (5.5 V, 1 F nominal) in parallel on HOLD_CAP. The board outline is 94.0 x 88.0 mm. Four M3 corner holes mount the board at 85.0 x 79.0 mm spacing. The CAP-XX pair sits along the bottom edge, above the bottom strap and zip slots. The board has 4 layers and 1 oz copper. All SMD parts are on F.Cu.

Charge path: 5V_OUT -> R15 -> R16 -> R17 -> HOLD_CAP. Each resistor is Bourns CRM2512-FX-1R60ELF, 1.60 ohm, 2 W. Series resistance is 4.8 ohm. Peak charge current is about 1.04 A (DERIVED, 5.0 V / (4.8 ohm + 25 mOhm pair ESR)).

Discharge path: HOLD_CAP -> U12 TPS259470ARPWR eFuse -> 5V_OUT (see Safety Additions below). U12 IN is on HOLD_CAP and U12 OUT is on 5V_OUT. U12 always-on true reverse-current blocking stops 5V_OUT from charging HOLD_CAP backwards. Charging goes only through the resistor string.

Droop at 4 A for 5 ms, pair, before the eFuse and copper: 0.169 V (DERIVED). The TPS259470ARPWR on-resistance is 28.2 mOhm typ and 45 mOhm max hot. With the TPS259470ARPWR on-resistance and the discharge copper, droop is about 0.30 V typ and about 0.37 V worst-case hot (DERIVED). The droop is above the earlier 0.25 V budget. The earlier budget assumed the discrete FET that the U12 eFuse replaced.

The input LM74700 / CSD17576Q5B paths have the FET source on IN1/2/3_5V and drain on 5V_OUT. The input paths block reverse current from 5V_OUT into the inputs. CHAIN OUT is the D12/D13 diode-OR of IN1_5V, IN2_5V and IN3_5V, not HOLD_CAP.

## Safety Additions (Rev 1.0 Pre-Fab)

- **Hold-up discharge eFuse (`U12`):** TI `TPS259470ARPWR` replaces `LM74700 + Q13` on `HOLD_CAP -> 5V_OUT`. U12 is VQFN-HR-10 `RPW0010A`, 2×2 mm, 28.2 mΩ typ Ron, always-on TRCB, auto-retry.
  - `R18 = 604 Ω 1%` sets `I_LIM = 5.52 A` typ (`4.97–6.07 A`). The scalable fast-trip is `~11.0 A` in `500 ns`. The fast-trip clamps hard `5V_OUT` shorts. The fast-trip prevents a dump of ~100–170 A from `C10`/`C14`.
  - `R19 / R20 = 47 kΩ / 12.4 kΩ 1%` sets `OVLO = 5.75 V` typ rising (`5.22 V` falling).
  - `R21 = 1 MΩ 1%` pulls `EN/UVLO` to `HOLD_CAP` (internal UVP `2.53 V`). `C15 = 100 nF` is local `IN` decoupling.
  - Updated 5 ms hold-up droop at 4 A (DERIVED): ~0.30 V typ (~0.37 V worst-case hot). The CAP-XX pair contributes ~0.17 V from ESR plus capacitance droop, including `4 A * 5 ms / 2 F = 10 mV`. `TPS259470ARPWR` Ron contributes `28.2 mΩ * 4 A = 113 mV` typ and `45 mΩ * 4 A = 180 mV` max.
- **Rail overvoltage TVS clamps:**
  - `D14` (`5V_OUT -> GND`): Nexperia `PTVS5V0S1UR,115`. D14 is SOD-123W, 400 W. `V_RWM = 5.0 V`. `V_BR = 6.4–7.0 V`. `V_CL = 9.2 V @ 43.5 A`. `I_RM = 5 µA` typ.
  - `D15` (`3V3_OUT -> GND`): Nexperia `PTVS3V3S1UR,115`. D15 is SOD-123W, 350 W. `V_RWM = 3.3 V`. `V_BR = 5.2–6.0 V`. `V_CL = 8.0 V @ 43.8 A`. `I_RM = 5 µA` typ. D15 protects `U10`/`U11` LM66200 6.0 V abs max.
- **Fitted placements (PCBWay 6-board run):** 92/board (86 SMD + 6 THT headers; 552 total < 600). 12 THT joints/board (72 total < 100). JP7 is a copper solder jumper and is not a fitted part.

## Input status LEDs and LED EN

- D16/R22, D17/R23, and D18/R24 show when IN1_3V3, IN2_3V3, and IN3_3V3 are on.
- The LEDs are Lite-On LTST-C190GKT. The resistors are 680 ohm, the same parts as D11 and R5.
- At 3.3 V the LED current is about 1.0 mA to 2.5 mA (DERIVED). This uses the datasheet VF range 1.6 V to 2.6 V at 20 mA (SOURCED, Lite-On LTST-C190GKT DS-22-98-0011 Rev G).
- JP7 (LED EN) is a normally closed solder jumper from `5V_OUT` to `LED_GATE`. JP7 drives four `2N7002E` low-side switches (`Q14`–`Q17`) with `R25` (1 MΩ) pull-down to `GND`. JP7 has no BOM part.
- `Q14` switches `D7` (`VBAT_OUT`). `Q15` switches `D8` (`12V_OUT`). `Q16` switches `D9` (`9V_OUT`). `Q17` switches the low-voltage group (`D10`, `D11`, `D16`, `D17`, `D18` on `LED_GND_LOW`).
- As built, the copper bridge is closed and all 8 status LEDs work.
- Cut the bridge for dark mode. `R25` pulls `LED_GATE` to 0 V and turns `Q14`–`Q17` off for 0 mA LED draw. Each high-voltage LED has its own isolated 60 V switch. Dark mode is safe on 4S LiPo with zero reverse-bias across any LED. Add solder to close the bridge again.
