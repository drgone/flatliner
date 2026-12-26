# COMBINER (for Flatliner)

Lobetek COMBINER Rev 1.0 is a per-rail OR combiner for up to three Flatliner Rev 8.4 boards. The COMBINER has three jumper modes: OR with hot swap, chain that re-arms, and chain that holds. The COMBINER supports 6-pack stacking. Licence: CERN-OHL-S v2.

The board outline is 94.0 × 88.0 mm. Four M3 corner holes mount the board. The hole spacing is 85.0 × 79.0 mm.

![Assembled COMBINER Rev 1.0 board](renders/combiner-3d-iso.png)

| Top | Bottom |
|:---:|:---:|
| <img src="renders/combiner-3d-top.png" alt="COMBINER Rev 1.0 top" width="420" /> | <img src="renders/combiner-3d-bottom.png" alt="COMBINER Rev 1.0 bottom" width="420" /> |

## Operating modes

The jumper block selects the mode. CHAIN is the top row (JP5, JP1, JP2). LATCH is the bottom row (JP6, JP3, JP4). Connect each input INH wire to the matching Flatliner INH pin. The INH pin turns the Flatliner off while INH is high.

- **Parallel (all jumpers off).** Every connected pack stays awake. Each pack feeds the outputs through the pack OR path. You can remove or connect any pack with no interruption on any rail.
- **Daisy (CHAIN on, LATCH off).** Priority is 1 > 2 > 3. The active pack holds the lower-priority packs inhibited (asleep). When you remove the active pack, or when the active pack runs down, the next pack in priority wakes up. When you connect a higher-priority pack again, the board switches back to that pack.
- **Latched (CHAIN on, LATCH on).** The order is 1 -> 2 -> 3. The pack that is running stays latched on. If you connect a higher-priority pack again, the board does not switch back. Inhibit only flows forward (1 -> 2 -> 3). A fresh pack in slot 1 turns on immediately and runs with the latched pack.
- **6-pack stacking.** Wire CHAIN OUT of the first board to CHAIN IN of the second board. The two boards then operate as one chain of six packs. The order is A1, A2, A3, B1, B2, B3.
- **Hold-up caveat.** In the daisy and latched modes, the backup pack is asleep until the active pack drops. There is a short gap at handoff. C10 bridges the handoff gap on 5V_OUT and 3V3_OUT. U14 and U13 make the 3.3 V hold-up from 5V_OUT. 12V, 9V, and VBAT have no hold-up. Those rails can dip if you unplug the active pack while the backup pack is still asleep. In parallel mode, every pack is already awake, so there is no gap.
- **Hot-swap rule.** Do not unplug a pack if its input LED is the only one lit.

## Input LEDs and LED EN

IN1, IN2, and IN3 each have an active-input LED. The LED lights when that input 3.3 V rail is on.

`LED EN` (`JP7`) is a cuttable solder jumper. As built, the jumper is closed and all 8 status LEDs work. Cut `JP7` for dark / low-power mode. Dark mode draws 0 mA on all 8 LEDs. Dark mode is 4S-safe via `Q14`–`Q17`. Add solder to close `JP7` again.

## Assembly sheet

Illustrated assembly sheet: parts, power and INH wiring, jumper modes, 6-pack stacking, hot-swap, and the logic sequence for each mode.

[![COMBINER assembly sheet, all pages](docs/assembly/combiner-assembly.png)](docs/assembly/combiner-assembly.svg)

- [All pages, stacked (SVG)](docs/assembly/combiner-assembly.svg)
- [Page 1](docs/assembly/page1.png): step 0 parts, step 1 the three power-wire runs ([SVG](docs/assembly/page1.svg))
- [Page 2](docs/assembly/page2.png): step 2 INH wires, step 3 jumper panels for modes A, B and C ([SVG](docs/assembly/page2.svg))
- [Page 3](docs/assembly/page3.png): step 4 the 6-pack stack, step 5 hot-swap ([SVG](docs/assembly/page3.svg))
- [Page 4](docs/assembly/page4.png): step 6 logic sequence per mode, and the 6-pack A1 to B3 order ([SVG](docs/assembly/page4.svg))

The sheet is drawn from the 94.0 × 88.0 mm layout, including the U12 eFuse and the D14/D15 TVS clamps. To rebuild the sheet, copy the current board into `docs/assembly/generator/src/`. Then run [docs/assembly/generator](docs/assembly/generator/README.md).

## Protection and files

- One Eaton `PHV-5R4H505-R` supercapacitor (`C10`, 5 F, 5.4 V) holds up `5V_OUT` and `3V3_OUT`.
- An eFuse limits short-circuit discharge from the supercapacitor.
- TVS clamps protect `5V_OUT` and `3V3_OUT` from overvoltage.
- Do not reflow-solder `C10`. Wave-solder or hand-solder `C10`.
- PCBWay $29 tier counts at 6 boards: 97 fitted parts/board (90 SMD + 7 THT; 582 total < 600), 14 THT joints/board (84 total ≤ 100).

See [docs/DESIGN_NOTES.md](docs/DESIGN_NOTES.md) for the hold-up and safety calculations. See [fab-files/](fab-files/) for the Gerbers, BOM, and CPL.
