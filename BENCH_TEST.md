# Pre-Shipment Bench-Test Checklist (Rev 8.4)

Every assembled board **must pass all steps below** before use on a LiPo pack. Every assembled board **must pass all steps below** before you give the board away or sell the board. Record serial/lot number, measured values, and Pass/Fail for each unit.

## Required Equipment
- Current-limited bench DC power supply (0–20 V, adjustable 0.1–8 A limit) with XT60/XT30 test lead
- Calibrated DMM (mV-capable)
- Adjustable DC electronic load (0–8 A) or power resistors
- Oscilloscope (for first-article ripple, PFM behavior, and hot-plug transient verification)
- Thermal camera or IR thermometer (for first-article 4 A / 4.5 A thermal soak)

---

## 1. Visual & Continuity Inspection (Unpowered)
- [ ] **Pin-1 & polarity verification**: Confirm pin-1 orientation of `U1` (MSOP-10), `U5` (WSON-12), `U2–U4` (SOT-23-6), and `Q2/Q3` (PDFN5x6). Confirm `J1` (`+` on top, `-` on bottom), `C1` (`+` toward `VOUT`), and `D2` (cathode band toward `VOUT`).
- [ ] **No solder bridges, tombstones, or missing parts**: Confirm that the Top side has no solder bridges, tombstones, or missing parts.
- [ ] **Jumpers**: Confirm that `JPU3` (3S), `JPU2` (2S), `JPU1` (1S), and `JPOFF` (OFF) are **all OPEN** (default 4S, starts ON) unless configured otherwise.
- [ ] **Mechanical**: Confirm that all four 3.2 × 6.0 mm NPTH mounting slots (`H1`–`H4`) are cleanly routed. Confirm that the slots have the long axis along the board length, one near each corner. Confirm that the slots are clear of copper and burrs. Confirm that `C1` and `L1`–`L4` sit cleanly behind `J1`.
- [ ] **Short check (DMM ohms)**:
  - Measure `VIN` (`J1+`) to `GND` (`J1-`): **> 100 kΩ** (after caps charge).
  - Measure `VBAT` (`TP1`), `5V` (`TP5`), `12V` (`TP2`), `9V` (`TP3`), and `3.3V` (`TP6`) to `GND`: **> 1 kΩ**.

## 2. Power-Up & Quiescent / Rail Verification (15.0 V Bench Supply, 200 mA Limit)
- [ ] Apply **15.0 V** (200 mA limit) to `J1` with all jumpers OPEN (4S mode).
- [ ] Measure no-load input current: **< 5 mA** (typical ~1–2 mA with PFM bucks + LTC4368).
- [ ] Measure output voltages (no load):
  - `VBAT` (`TP1`): **14.95 – 15.05 V**
  - `5V` (`TP5`): **4.92 – 5.20 V** (nom 5.06 V)
  - `12V` (`TP2`): **11.80 – 12.45 V** (nom 12.13 V)
  - `9V` (`TP3`): **8.75 – 9.25 V** (nom 8.98 V)
  - `3.3V` (`TP6`): **3.20 – 3.52 V** (nom 3.34 V, buck in PFM at no load)

## 3. Protection Thresholds (4S Default: All Jumpers OPEN)
- [ ] **Undervoltage (UV) cutoff**: Slowly ramp `VIN` down from 15.0 V. Verify that `VBAT` drops to ~0 V between **12.90 V and 13.85 V** (nom 13.37 V).
- [ ] **UV hysteresis / recovery**: Ramp `VIN` back up. Verify that `VBAT` turns back ON above **~13.8–14.3 V**.
- [ ] **Overvoltage (OV) cutoff**: Ramp `VIN` up from 15.0 V toward 18.5 V (100 mA limit). Verify that `VBAT` turns OFF between **16.95 V and 18.20 V** (nom 17.57 V). Return `VIN` to 15.0 V. Confirm clean recovery.
- [ ] **Reverse-polarity protection** *(first article per lot, 100 mA limit)*: Briefly apply **−12.0 V** to `J1`. Verify that input current is **< 2.5 mA** (LTC4368 reverse `IVIN(R)` spec). Verify that `VBAT` is **0.0 V**. Restore normal polarity. Verify recovery.
- [ ] **ON/OFF input**: Do the ON/OFF input step if J3 is fitted. J3 is the 4-pin vertical header directly behind J1. The J3 pins are labelled SENSE / ON/OFF / INH / GND. Pin 2 ON/OFF is not SHDN. Open JPOFF. Leave ON/OFF and INH unconnected. Verify that VBAT is ON at 15.0 V. Pull J3 pin 2 (ON/OFF) to pin 4 (GND). Verify that VBAT turns OFF. Apply 3.3 V from a separate supply that shares GND to pin 2. Verify that VBAT turns ON. Apply 5 V from a separate supply that shares GND to pin 2. Verify that VBAT turns ON. Measure the ON/OFF pin with nothing connected. Confirm that ON/OFF is below about 0.7 V and never near VIN. Measure SENSE (pin 1). Confirm that SENSE reads the protected battery voltage (about 15.0 V in this test). Do not connect SENSE to a 3.3 V input.
- [ ] **INH input (Rev 8.4, J3 pin 3)** *(with shared GND on J3 pin 4)*: Open JPOFF. Leave J3.3 (INH) open. Verify that VBAT is ON at 15.0 V. Tie J3.3 to J3.4 (GND). Verify that VBAT stays ON. Apply 3.3 V to J3.3 (INH). Verify that VBAT and all buck rails turn OFF (INH current ~150 uA at 3.3 V). Apply 5.0 V to J3.3 (INH). Verify that VBAT and all buck rails turn OFF (INH current ~227 uA at 5.0 V). Apply 12.0 V to J3.3 (INH). Verify that VBAT and all buck rails turn OFF. Remove 3.3 V from J3.3. Verify that VBAT turns back ON. *(Optional daisy-chain check: Wire Board A's 3.3 V output to Board B's J3.3 INH with shared GND. Verify that Board B stays OFF while Board A is active. Verify that Board B turns ON automatically when Board A trips UV cutoff.)*
- [ ] **Start-state jumper**: Bridge JPOFF. Power up with ON unconnected. Verify that the board stays OFF. Apply 3.3 V to ON. Verify that the board turns ON. Remove the 3.3 V. Verify that the board turns OFF again.
- [ ] **UV still overrides ON**: Hold ON at 3.3 V. Ramp VIN below the UV cutoff. Verify that VBAT turns OFF.

## 4. Load, Thermal & Overcurrent Verification (15.0 V Supply, 8.0 A Current Limit)
- [ ] **5 V rail continuous soak**: Apply **4.0 A** load on `TP5`/`TPG5` for **≥ 60 s** (≥ 10 min on first article).
  - Verify that `5V` stays within **4.85 – 5.20 V**.
  - Verify that `U5` (`LMR51450SDRRR`) and `L4` case temperatures stay **< 100 °C** in 25 °C still air. Optional: do a 5.0 A peak check for 30 s or with light airflow.
- [ ] **12 V and 9 V rail load test**: Apply **1.0 A** to each rail (`TP2`, `TP3`) sequentially for ≥ 15 s. Verify that each rail stays within **±4%** of nominal.
- [ ] **3.3 V light-load test**: Measure `3.3V` with no load on `TP6`/`TPG6`. Measure `3.3V` again with about **10 mA**. Verify that `3.3V` stays within **3.20 – 3.52 V**. Check on the scope that the output ripple stays below about 100 mVpp in PFM.
- [ ] **3.3 V full-load test**: Apply **1.0 A** to `TP6`/`TPG6` for ≥ 15 s. Verify that `3.3V` stays within **3.20 – 3.45 V**. Verify that `U4` and `L3` stay below **100 °C**. Do the 3.3 V full-load test with the other rails (VBAT, 5V, 12V, 9V) unloaded, in 25 °C still air. The calculated 1.0 A rating assumes unloaded rails in 25 °C still air. Use 2S-4S. On 1S, the 3.3 V buck works only near full charge (buck UVLO).
- [ ] **Battery-path OC trip**: Ramp load on `TP1`/`TPG1` (`VBAT`) from 4.0 A upward. Verify continuous operation at **4.5 A**. Verify that LTC4368 trips OFF between **4.95 A and 7.58 A** (nom ~6.25 A). Verify that LTC4368 auto-retries after ~1.1–1.2 s (`C5 = 220 nF`).

## 5. Final Sign-Off
- [ ] Remove any temporary test jumpers. Confirm the shipping jumper state (default: all open = 4S).
- [ ] Clean flux residue if `J1` or `U1` was hand-soldered.
- [ ] Pack the board in an ESD-safe bag. Include the safety/quick-start card (LiPo polarity, jumper table, `MAX 17.5V`, `ON/OFF` input and `JPOFF` start-state jumper).
