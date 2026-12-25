# COMBINER (for Flatliner)

Lobetek COMBINER Rev 1.0 is a per-rail OR combiner for up to three Flatliner Rev 8.4 boards. The COMBINER has three jumper modes: OR with hot swap, chain that re-arms, and chain that holds. The COMBINER supports 6-pack stacking. Licence: CERN-OHL-S v2.

![Assembled COMBINER Rev 1.0 board](renders/combiner-3d-top.png)

| Top | Bottom |
|---|---|
| ![COMBINER Rev 1.0 PCB top](renders/combiner-top.png) | ![COMBINER Rev 1.0 PCB bottom](renders/combiner-bottom.png) |

## Assembly sheet

Illustrated assembly sheet: parts, power and INH wiring, jumper modes, 6-pack stacking, hot-swap, and the logic sequence for each mode.

[![COMBINER assembly sheet, all pages](docs/assembly/combiner-assembly.png)](docs/assembly/combiner-assembly.svg)

- [All pages, stacked (SVG)](docs/assembly/combiner-assembly.svg)
- [Page 1](docs/assembly/page1.png): step 0 parts, step 1 the three power-wire runs ([SVG](docs/assembly/page1.svg))
- [Page 2](docs/assembly/page2.png): step 2 INH wires, step 3 jumper panels for modes A, B and C ([SVG](docs/assembly/page2.svg))
- [Page 3](docs/assembly/page3.png): step 4 the 6-pack stack, step 5 hot-swap ([SVG](docs/assembly/page3.svg))
- [Page 4](docs/assembly/page4.png): step 6 logic sequence per mode, and the 6-pack A1 to B3 order ([SVG](docs/assembly/page4.svg))

The sheet is drawn from the current 94.0 x 80.0 mm layout, including the U12 eFuse and the D14/D15 TVS clamps. To rebuild the sheet, copy the current board into `docs/assembly/generator/src/`. Then run [docs/assembly/generator](docs/assembly/generator/README.md).

## 5 V hold-up — fitted parallel pair

C10 and C14 are both fitted CAP-XX DMF4B5R5G105M3DTA0 (5.5 V, 1 F nominal) in parallel on HOLD_CAP. The board outline is 94.0 x 80.0 mm so the pair fits along the bottom edge, above the bottom strap and zip slots. The board has 4 layers and 1 oz copper. All SMD parts are on F.Cu.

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
- **Fitted placements:** 81/board (75 SMD + 6 THT headers; 567 placements and 84 THT solder joints across 7 boards, within PCBWay's $29 tier limits).

## Operating Modes & Hot-Swapping

The jumper block selects the mode. CHAIN is the top row (JP5, JP1, JP2). LATCH is the bottom row (JP6, JP3, JP4). Connect each input INH wire to the matching Flatliner INH pin. The INH pin turns the Flatliner off while INH is high.

- **Parallel (all jumpers off).** Every connected pack stays awake and feeds the outputs through the pack OR path. You can remove or connect any pack without interruption on any rail, because the other packs are already on.
- **Daisy (CHAIN on, LATCH off).** Priority is 1 > 2 > 3. The active pack holds the lower-priority packs inhibited (asleep). When you remove the active pack, or when the active pack runs down, the next pack in priority wakes up. When you connect a higher-priority pack again, the board switches back to the higher-priority pack automatically.
- **Latched (CHAIN on, LATCH on).** The order is 1 -> 2 -> 3. The pack that is running stays latched on. If you connect a higher-priority pack again, the board does not switch back to the higher-priority pack. Inhibit only flows forward (1 -> 2 -> 3). A fresh pack in slot 1 turns on immediately and runs with the latched pack.
- **6-pack stacking.** Wire CHAIN OUT of the first board to CHAIN IN of the second board. The two boards then operate as one chain of six packs, in the order A1, A2, A3, B1, B2, B3.
- **5 V supercap hold-up caveat.** In the daisy and latched modes, the backup pack is asleep until the active pack drops. There is a short gap at handoff. C10/C14 bridge the handoff gap on 5V_OUT only. 12V, 9V, 3.3V and VBAT have no hold-up. 12V, 9V, 3.3V and VBAT can dip if you unplug the active pack while the backup pack is still asleep. In parallel mode, every pack is already awake, so there is no gap.
