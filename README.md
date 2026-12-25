# Flatliner: LTC4368-1 1S-4S LiPo cutoff board (Rev 8.4)

**Flatliner** protects a 1S to 4S LiPo pack. The Analog Devices LTC4368-1 disconnects the pack on undervoltage, overvoltage, overcurrent or reverse polarity. It supplies VBAT, 5 V, 12 V, 9 V and 3.3 V to your devices.

![Assembled Flatliner board](renders/assembled-iso.png)

| Top | Bottom |
|---|---|
| ![Flatliner Rev 8.4 PCB top](renders/pcb-top.png) | ![Flatliner Rev 8.4 PCB bottom](renders/pcb-bottom.png) |

**Status:** Rev 8.4 is not built or tested yet. All figures here are calculated, not measured.

## Safety

> **Warning:** Before you connect a LiPo, run each board through the [bench test](BENCH_TEST.md) on a current-limited supply.

> **Warning:** Connect only 1S to 4S packs, maximum 17.5 V. The overvoltage cutoff (17.57 V nominal, 16.98-18.19 V worst case) turns the board off above 17.5 V and blocks 5S and 6S packs.

> **Warning:** Match the cell jumpers to your pack. Boards ship with all jumpers open for 4S (13.37 V cutoff). If you bridge a jumper for a 1S, 2S, or 3S pack, do not connect a higher-cell pack later—the lower cutoff will let it over-discharge.

> **Warning:** J3 pin 1 (SENSE) is not 3.3 V safe. It follows the battery voltage through 1 kΩ, up to 16.8 V (full 4S LiPo) or 17.4 V (full 4S LiHV). Do not connect it directly to a 3.3 V ADC input. Divide or clamp it first.

> **Warning:** To turn the board off, pull ON/OFF to ground (0.1 V or less). A 0.3-0.4 V logic low did not reliably turn it off when hot in simulation. Use a real ground or an open-drain or open-collector pull to ground.

## Specifications

Calculated current limits for 25 °C still air.

- Board: 74.0 x 35.8 mm, 2-layer 1 oz FR4, lead-free HASL.
- Input: 1S-4S LiPo at J1 (XT60/XT30), maximum 17.5 V, reverse-polarity protected to -40 V.
- VBAT: 4.5 A continuous. Overcurrent trip 6.25 A nominal (4.95-7.58 A worst case).
- 5 V: 3.5-4.0 A continuous, 5.0 A peak or with light airflow.
- 12 V and 9 V: 0.8-1.0 A continuous for one output, 0.7-0.8 A each if both run together.
- 3.3 V: 1.0 A continuous.
- Mounting: 4 slots, 3.2 x 6.0 mm, for M3 screws or zip ties up to 4.8 mm wide.

## Connect it

Connect the pack to J1. The + pin is on top and the - pin is on the bottom. Outputs, + pad and GND pad: VBAT TP1 and TPG1, 5 V TP5 and TPG5, 12 V TP2 and TPG2, 9 V TP3 and TPG3, 3.3 V TP6 and TPG6.

## Set the cell count

Three top-side solder jumpers set the undervoltage cutoff (all open as manufactured: 4S). If more than one is bridged, the lowest cutoff wins.

| JPU3 (3S) | JPU2 (2S) | JPU1 (1S) | Setting | Cutoff (worst case) |
|---|---|---|---|---|
| Open | Open | Open | 4S (default) | 13.37 V (12.90-13.85 V) |
| Bridged | Open | Open | 3S | 10.03 V (9.69-10.39 V) |
| Open | Bridged | Open | 2S | 6.70 V (6.48-6.93 V) |
| Open | Open | Bridged | 1S | 3.37 V (3.26-3.49 V) |
| Bridged | Bridged | Open | 2S | 6.70 V (6.48-6.93 V) |
| Bridged | Open | Bridged | 1S | 3.37 V (3.26-3.49 V) |
| Open | Bridged | Bridged | 1S | 3.37 V (3.26-3.49 V) |
| Bridged | Bridged | Bridged | 1S | 3.37 V (3.26-3.49 V) |

## Switch it on and off

J3 (behind J1, not fitted, DNP) has four pins: pin 1 (top) SENSE, pin 2 ON/OFF, pin 3 INH, pin 4 GND. JPOFF sets the start state when nothing is connected to ON/OFF.

- ON/OFF at 3.3 V or 5 V (2.4 V or more), JPOFF open or bridged: on, if INH is low/open and UV, OV and OC allow.
- ON/OFF pulled to GND (0.1 V or less), JPOFF open or bridged: off.
- Nothing connected to ON/OFF, JPOFF open (as manufactured): on (unless inhibited by INH).
- Nothing connected to ON/OFF, JPOFF bridged: off until ON/OFF goes high.
- **INH (pin 3, active-high inhibit, Rev 8.4):** 3.3 V–12 V (16.8 V max; `2N7002` `Vgs(max) = ±20 V`) turns the board **off** by pulling Q4's base (`ONB`) to GND via Q6 (`2N7002`) with R19 (`22k`) gate pull-down. Leaving INH open or tied to GND leaves the board behaving identically to Rev 8.3, and because Q6 pulls `ONB` rather than `SHDN`, it adds zero leakage to `SHDN` and the UV/OV dividers.
- **One-wire daisy-chain failover:** Tie Board A's `3.3 V` (or `5 V`) output directly to Board B's `J3.3 INH` (with shared GND). Board B stays inhibited while Board A is alive and turns on automatically when Board A flatlines (UV/OV/OC cutoff). You can chain 2+ boards with no external MOSFET; output OR-ing stays on the load/harness side.

UV, OV and OC always override both ON/OFF and INH; INH overrides ON/OFF.

## Limits

- **Step-down only.** No output can be higher than the battery voltage. 12 V needs 4S, 9 V needs 3S-4S, and 5 V and 3.3 V need 2S-4S. On 1S, only VBAT works reliably. The 3.3 V output works on 1S only near full charge (about 3.9-4.2 V).
- **3.3 V current.** 1.0 A applies when the other outputs have no load.
- **Raspberry Pi 5.** Without USB-PD negotiation, Pi 5 firmware limits USB peripheral current to 600 mA unless usb_max_current_enable=1 is set in /boot/firmware/config.txt.

## Build or order it

Files: [hardware/](hardware/), [Gerbers](manufacturing/flatliner-gerbers.zip), [PCBWay BOM, centroid, assembly note](manufacturing/pcbway/), [design notes](docs/DESIGN_NOTES.md), [3D models](mechanical/README.md).

Fit-check prints: [mechanical/rev8.3_assembled_dummy_xt60fit.stl](mechanical/rev8.3_assembled_dummy_xt60fit.stl) (full-board print dummy) and [mechanical/rev8.3_xt60fit_coupon.stl](mechanical/rev8.3_xt60fit_coupon.stl) (small coupon around J1). Both have an open, pinless XT60 socket in the J1 body, so you can push a real XT60-F plug in to test the physical fit before ordering boards.

- Use U1 LTC4368IMS-1#PBF (-40 to 85 °C). Do not substitute LTC4368CMS-1. U1 is not stocked at LCSC, so buy it from DigiKey (505-LTC4368IMS-1#PBF-ND).
- Confirm L1-L3 (SWPA5040S100MT, C84608) and their stock before you order.
- Leave J3 unfitted and all solder jumpers open.
- Check pin-1 orientation of U1-U5, Q2-Q3, D2 and C1 in the assembly preview. The centroid files use raw KiCad rotations.

**Cost estimate (not a quote, delivered in the US, Dec 2026):** about $28.72 per board for 10 fully assembled boards.

## Combiner board

[combiner/](combiner/) is the Lobetek COMBINER Rev 1.0, a 3-input per-rail OR combiner for up to three Flatliner boards. It has three jumper-selected modes (Parallel, Daisy, Latched) and CHAIN IN / CHAIN OUT stacking for six packs. See [combiner/README.md](combiner/README.md) for the modes, the assembly sheet, and the fab files.

![Assembled COMBINER Rev 1.0 board](combiner/renders/combiner-3d-top.png)

## Provenance & License

**Starting point.** Flatliner started from TKontu's [`ltc4368-2s-protector`](https://github.com/TKontu/ltc4368-2s-protector), a 2S LiPo protector built around the LTC4368. The LTC4368 reference topology comes from Analog Devices' **DC2418A** demo board. Flatliner is not affiliated with, sponsored by, or endorsed by TKontu or Analog Devices.

**Modification notice (December 2026).** This design is a modified version of that starting point. The changes are:
- an independently redrawn KiCad schematic and 2-layer PCB layout,
- the input range expanded from 2S to 2S-4S LiPo (1S also supported, with limits), with an XT60 input,
- a selectable cell-count cutoff (solder jumpers for 1S, 2S, 3S or 4S),
- 3.3 V, 5 V, 9 V and 12 V regulated rails,
- a power switch input (ON/OFF) with a start-state jumper,
- mechanical dummy and fit-check STL models,
- rewritten documentation.

**Licences.**
- Hardware design files (schematic, PCB layout, Gerbers, 3D models): CERN Open Hardware Licence Version 2 - Strongly Reciprocal (CERN-OHL-S v2). See [LICENCE](LICENCE).
- Documentation (this README, the BOM and the images): Creative Commons Attribution 4.0 International (CC BY 4.0). See [LICENSE-docs](LICENSE-docs). This documentation is adapted from TKontu's `ltc4368-2s-protector` documentation.

**Source location.** The Complete Source is published at https://github.com/drgone/flatliner, which is also the Source Location printed on the bottom silkscreen (`SRC: github.com/drgone/flatliner`).

If you convey physical boards, CERN-OHL-S v2 requires you to:
- keep the Complete Source accessible for at least 3 years,
- keep the printed Source Location (bottom silkscreen, SRC: github.com/drgone/flatliner),
- keep the upstream attribution (TKontu/ltc4368-2s-protector) and this modification notice,
- license your modifications under CERN-OHL-S v2.

**Names and logos.** The **Flatliner** and **Lobetek** names and logos are not licensed under CERN-OHL-S v2 or CC BY 4.0. Under CERN-OHL-S v2 section 8.2, this licence does not grant any right to use them, except as needed to keep notices intact.

[mechanical/models/](mechanical/models/) includes LCSC/EasyEDA vendor 3D models with no separate licence stated.

This design has not had FCC, CE, RoHS or UL laboratory testing. Do not claim regulatory compliance without testing.
