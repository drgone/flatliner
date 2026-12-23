# Pre-Shipment Bench-Test Checklist (Rev 8.4)

Every assembled board **must pass all steps below** before being used on a LiPo pack, given away, or sold. Record serial/lot number, measured values, and Pass/Fail for each unit.

## Required Equipment
- Current-limited bench DC power supply (0–20 V, adjustable 0.1–8 A limit) with XT60/XT30 test lead
- Calibrated DMM (mV-capable)
- Adjustable DC electronic load (0–8 A) or power resistors
- Oscilloscope (for first-article ripple, PFM behavior, and hot-plug transient verification)
- Thermal camera or IR thermometer (for first-article 4 A / 4.5 A thermal soak)

---

## 1. Visual & Continuity Inspection (Unpowered)
- [ ] **Pin-1 & polarity verification**: Confirm `U1` (MSOP-10), `U5` (WSON-12), `U2–U4` (SOT-23-6), `Q2/Q3` (PDFN5x6), `J1` (`+` on top, `-` on bottom), `C1` (`+` toward `VOUT`), `D2` (cathode band toward `VOUT`).
- [ ] **No solder bridges, tombstones, or missing parts** on Top side.
- [ ] **Jumpers**: `JPU3` (3S), `JPU2` (2S), `JPU1` (1S), and `JPOFF` (OFF) are **all OPEN** (default 4S, starts ON) unless configured otherwise.
- [ ] **Mechanical**: Confirm all four 3.2 × 6.0 mm NPTH mounting slots (`H1`–`H4`, long axis along the board length, one near each corner) are cleanly routed and clear of copper/burrs, and that `C1` and `L1`–`L4` sit cleanly behind `J1`.
- [ ] **Short check (DMM ohms)**:
  - `VIN` (`J1+`) to `GND` (`J1-`): **> 100 kΩ** (after caps charge).
  - `VBAT` (`TP1`), `5V` (`TP5`), `12V` (`TP2`), `9V` (`TP3`), `3.3V` (`TP6`) to `GND`: **> 1 kΩ**.

## 2. Power-Up & Quiescent / Rail Verification (15.0 V Bench Supply, 200 mA Limit)
- [ ] Apply **15.0 V** (200 mA limit) to `J1` with all jumpers OPEN (4S mode).
- [ ] **No-load input current**: **< 5 mA** (typical ~1–2 mA with PFM bucks + LTC4368).
- [ ] **Output voltages (no load)**:
  - `VBAT` (`TP1`): **14.95 – 15.05 V**
  - `5V` (`TP5`): **4.92 – 5.20 V** (nom 5.06 V)
  - `12V` (`TP2`): **11.80 – 12.45 V** (nom 12.13 V)
  - `9V` (`TP3`): **8.75 – 9.25 V** (nom 8.98 V)
  - `3.3V` (`TP6`): **3.20 – 3.52 V** (nom 3.34 V, buck in PFM at no load)

## 3. Protection Thresholds (4S Default: All Jumpers OPEN)
- [ ] **Undervoltage (UV) cutoff**: Slowly ramp `VIN` down from 15.0 V. Verify `VBAT` drops to ~0 V between **12.90 V and 13.85 V** (nom 13.37 V).
- [ ] **UV hysteresis / recovery**: Ramp `VIN` back up. Verify `VBAT` turns back ON above **~13.8–14.3 V**.
- [ ] **Overvoltage (OV) cutoff**: Ramp `VIN` up from 15.0 V toward 18.5 V (100 mA limit). Verify `VBAT` turns OFF between **16.95 V and 18.20 V** (nom 17.57 V). Return to 15.0 V and confirm clean recovery.
- [ ] **Reverse-polarity protection** *(first article per lot, 100 mA limit)*: Briefly apply **−12.0 V** to `J1`. Verify input current **< 2.5 mA** (LTC4368 reverse `IVIN(R)` spec) and `VBAT` **0.0 V**. Restore normal polarity and verify recovery.
- [ ] **ON/OFF input** *(if J3 is fitted; J3 is the 4-pin vertical header directly behind J1; its pins are labelled SENSE / ON/OFF / INH / GND; pin 2 ON/OFF is not SHDN)*: With JPOFF open and ON/OFF + INH unconnected, verify VBAT is ON at 15.0 V. Pull J3 pin 2 (ON/OFF) to pin 4 (GND) and verify VBAT turns OFF. Apply 3.3 V (then 5 V) from a separate supply that shares GND to pin 2, and verify VBAT turns ON. Measure the ON/OFF pin with nothing connected: it should be below about 0.7 V, never near VIN. Measure SENSE (pin 1): it should read the protected battery voltage (about 15.0 V here), so do not connect it to a 3.3 V input.
- [ ] **INH input (Rev 8.4, J3 pin 3)** *(with shared GND on J3 pin 4)*: With JPOFF open and J3.3 (INH) open, verify VBAT is ON at 15.0 V; tie J3.3 to J3.4 (GND) and verify VBAT stays ON. Apply 3.3 V (then 5.0 V, then 12.0 V) to J3.3 (INH) and verify VBAT and all buck rails turn OFF (INH current ~150 uA at 3.3 V, ~227 uA at 5.0 V). Remove 3.3 V from J3.3 and verify VBAT turns back ON. *(Optional daisy-chain check: wire Board A's 3.3 V output to Board B's J3.3 INH with shared GND; verify Board B stays OFF while Board A is active and turns ON automatically when Board A trips UV cutoff.)*
- [ ] **Start-state jumper**: Bridge JPOFF, power up with ON unconnected, and verify the board stays OFF. Apply 3.3 V to ON and verify it turns ON. Remove the 3.3 V and verify it turns OFF again.
- [ ] **UV still overrides ON**: With ON held at 3.3 V, ramp VIN below the UV cutoff and verify VBAT turns OFF.

## 4. Load, Thermal & Overcurrent Verification (15.0 V Supply, 8.0 A Current Limit)
- [ ] **5 V rail continuous soak**: Apply **4.0 A** load on `TP5`/`TPG5` for **≥ 60 s** (≥ 10 min on first article).
  - Verify `5V` stays within **4.85 – 5.20 V**.
  - Verify `U5` (`LMR51450SDRRR`) and `L4` case temperatures stay **< 100 °C** in 25 °C still air (optional 5.0 A peak check for 30 s or with light airflow).
- [ ] **12 V and 9 V rail load test**: Apply **1.0 A** to each rail (`TP2`, `TP3`) sequentially for ≥ 15 s. Verify each stays within **±4%** of nominal.
- [ ] **3.3 V light-load test**: With no load on `TP6`/`TPG6`, and again with about **10 mA**, verify `3.3V` stays within **3.20 – 3.52 V**. Check on the scope that the output ripple stays below about 100 mVpp in PFM.
- [ ] **3.3 V full-load test**: Apply **1.0 A** to `TP6`/`TPG6` for ≥ 15 s. Verify `3.3V` stays within **3.20 – 3.45 V**, and that `U4` and `L3` stay below **100 °C**. Do this with the other rails (VBAT, 5V, 12V, 9V) unloaded, in 25 °C still air: the calculated 1.0 A rating assumes that. Use 2S-4S; on 1S the 3.3 V buck works only near full charge (buck UVLO).
- [ ] **Battery-path OC trip**: Ramp load on `TP1`/`TPG1` (`VBAT`) from 4.0 A upward. Verify continuous operation at **4.5 A**, and verify LTC4368 trips OFF between **4.95 A and 7.58 A** (nom ~6.25 A) and auto-retries after ~1.1–1.2 s (`C5 = 220 nF`).

## 5. Final Sign-Off
- [ ] Remove any temporary test jumpers; confirm shipping jumper state (default: all open = 4S).
- [ ] Clean flux residue if `J1` or `U1` was hand-soldered.
- [ ] Pack in ESD-safe bag with safety/quick-start card (LiPo polarity, jumper table, `MAX 17.5V`, `ON/OFF` input and `JPOFF` start-state jumper).
