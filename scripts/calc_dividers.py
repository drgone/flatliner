#!/usr/bin/env python3
"""Rev 8.x engineering verification (UV/OV/OC divider unchanged in Rev 8.2): UV/OV/OC, all 8 jumper states, 5V/5A + 12/9V 1A bucks,
3.3V buck (U4 LMR54410 fed from protected VOUT), inrush, simultaneous load budget across 1S-4S, and 2-layer 1oz thermal/copper checks."""
import math

print("=========================================================================")
print("LTC4368-1 1S-4S LIPO CUTOFF BOARD (FLATLINER) — REV 8.x ENGINEERING CALCULATIONS (UV/OV/OC unchanged in Rev 8.2)")
print("=========================================================================")

# 1. LTC4368-1 UV/OV/OC (100% JLCPCB Basic 0603 1% resistors)
R7, RUV4, RUV3, RUV2, RUV1A, RUV1B, RUV0 = 150e3, 1.0e6, 1.0e6, 1.0e6, 510e3, 200e3, 150e3
RUV1 = RUV1A + RUV1B  # 710k
print("\n--- 1. UV CUTOFF LADDER (100% JLCPCB Basic 0603 1%) ---")
for name, r_top in [
    ("4S (all open)", R7 + RUV4 + RUV3 + RUV2 + RUV1),
    ("3S (JPU3)",     R7 + RUV3 + RUV2 + RUV1),
    ("2S (JPU2)",     R7 + RUV2 + RUV1),
    ("1S (JPU1)",     R7 + RUV1),
]:
    v_nom = 0.500 * (r_top + RUV0) / RUV0
    v_min = 0.4925 * (r_top * 0.99 + RUV0 * 1.01) / (RUV0 * 1.01)
    v_max = 0.5075 * (r_top * 1.01 + RUV0 * 0.99) / (RUV0 * 0.99)
    v_rise = 0.525 * (r_top + RUV0) / RUV0  # +25mV typ UV hysteresis
    print(f"  {name:15s}: {v_nom:5.2f} V fall [{v_min:5.2f}, {v_max:5.2f}] V WC | {v_rise:5.2f} V rise")

# Check all 8 jumper combinations (JPU1, JPU2, JPU3)
print("\n--- 1b. ALL 8 JUMPER COMBINATIONS (FAIL-SAFE CHECK) ---")
for j1 in (0, 1):
    for j2 in (0, 1):
        for j3 in (0, 1):
            # Each bridged jumper connects SHDN (below R7) directly to that tap, bypassing upper rungs
            if j1:
                r_top, eff = R7 + RUV1, "1S (3.37V) - lowest bridged wins"
            elif j2:
                r_top, eff = R7 + RUV2 + RUV1, "2S (6.70V) - lowest bridged wins"
            elif j3:
                r_top, eff = R7 + RUV3 + RUV2 + RUV1, "3S (10.03V)"
            else:
                r_top, eff = R7 + RUV4 + RUV3 + RUV2 + RUV1, "4S (13.37V) - default fail-safe"
            v_uv = 0.500 * (r_top + RUV0) / RUV0
            print(f"  JPU1={j1} JPU2={j2} JPU3={j3} -> UV={v_uv:5.2f}V | {eff}")

# Fixed OV ceiling (100% JLCPCB Basic 0603 1%: 2.0M + 510k + 51k = 2.561M / 75k)
ROV1 = 2.0e6 + 510e3 + 51e3  # 2.561M
ROV2 = 75e3
v_ov = 0.500 * (ROV1 + ROV2) / ROV2
v_ov_min = 0.4925 * (ROV1 * 0.99 + ROV2 * 1.01) / (ROV2 * 1.01)
v_ov_max = 0.5075 * (ROV1 * 1.01 + ROV2 * 0.99) / (ROV2 * 0.99)
print(f"\n--- 2. FIXED OV CEILING & OFF DRAIN ---")
print(f"  OV ceiling      : {v_ov:.2f} V nom [{v_ov_min:.2f}, {v_ov_max:.2f}] V WC (4S max=16.80V, D2 VBR_min=20.0V)")
i_uv_4s = 13.37 / (R7 + RUV4 + RUV3 + RUV2 + RUV1 + RUV0) * 1e6
i_ov_4s = 13.37 / (ROV1 + ROV2) * 1e6
i_ic_off = 5.0  # LTC4368 IQ in UVLO = 5uA typ (10uA max)
i_off_tot = i_uv_4s + i_ov_4s + i_ic_off
print(f"  Off drain @13.4V: UV={i_uv_4s:.2f}uA + OV={i_ov_4s:.2f}uA + IC~{i_ic_off:.1f}uA = {i_off_tot:.1f}uA typ (~{1.5/(i_off_tot*1e-6)/8760:.1f} yrs on 1500mAh)")

# 3. Overcurrent trip & battery path dissipation (R4 = 8mOhm 1% 1W 1206)
R4 = 8e-3
i_oc_nom = 0.050 / R4
i_oc_min = 0.040 / (R4 * 1.01)
i_oc_max = 0.060 / (R4 * 0.99)
print(f"\n--- 3. OVERCURRENT TRIP & BATTERY PATH (R4 = 8mOhm 1% 1W 1206) ---")
print(f"  Forward OC trip : {i_oc_nom:.2f} A nom [{i_oc_min:.2f}, {i_oc_max:.2f}] A WC (reverse CB: {-0.050/R4:.2f} A nom)")
for v_case, rds_max, label in [(14.8, 0.0095, "4S (VGS~11V)"), (3.4, 0.013, "1S (VGS~4.7V)")]:
    p_fets = 2 * (5.0 ** 2) * rds_max
    p_r4 = (5.0 ** 2) * R4
    print(f"  @5.0A {label:14s}: 2x APG095N01G = {p_fets:.2f}W ({p_fets/2:.2f}W ea) + R4 = {p_r4:.2f}W -> Total = {p_fets+p_r4:.2f}W")

# 4. Startup / Inrush check (R13=22k, C11=3.3nF -> GATE slew rate)
# LTC4368 IGATE(UP) = 20uA typ (10uA min, 30uA max); C_GATE_eff = C11 (3.3nF) + Ciss(2x 2.1nF) ~ 7.5nF
# dV/dt = IGATE / C11 = 20uA / 3.3nF = 6.06 V/ms (max 9.1 V/ms)
# Total VOUT capacitance = C1 (47uF) + C2 + 4x CIN (4*10uF*0.75 = 30uF) ~ 85uF
c_vout_eff = 47e-6 + 5 * 7.5e-6  # ~84.5uF
dvdt_typ = 20e-6 / 3.3e-9
dvdt_max = 30e-6 / (3.3e-9 * 0.9)
i_inrush_typ = c_vout_eff * dvdt_typ
i_inrush_max = c_vout_eff * dvdt_max
print(f"\n--- 4. STARTUP / INRUSH (R13=22k, C11=3.3nF, C_VOUT~85uF) ---")
print(f"  dV/dt = {dvdt_typ/1e3:.2f} V/ms typ ({dvdt_max/1e3:.2f} V/ms max)")
print(f"  Inrush = {i_inrush_typ:.2f} A typ ({i_inrush_max:.2f} A max) << {i_oc_min:.2f} A OC_min (no false trip on startup!)")

# 5. Buck converters
print("\n--- 5. BUCK REGULATORS (100% JLCPCB Basic FB resistors, VFB = 0.800V) ---")
# 5a. 5V / 5A rail: LMR51450SDRRR @ 1.0MHz (RT=GND), L4=SLO0630H3R3MTT (3.3uH, Isat=12A, Irms=6A, 24mOhm)
v5 = 0.800 * (1 + 33e3 / 6.2e3)
v5_min = 0.792 * (1 + (33e3*0.99) / (6.2e3*1.01))
v5_max = 0.808 * (1 + (33e3*1.01) / (6.2e3*0.99))
f5, L5, Isat5, Isc5_min, Isc5_max, Iout5 = 1.0e6, 3.3e-6, 12.0, 6.4, 9.6, 5.0
Vin_max = 16.8
dIL5_nom = v5 * (Vin_max - v5) / (Vin_max * L5 * f5)
dIL5_wc  = v5 * (Vin_max - v5) / (Vin_max * (L5 * 0.8) * (f5 * 0.85))  # -20% L, -15% fSW/SS
ipk5_nom = Iout5 + dIL5_nom / 2
ipk5_wc  = Iout5 + dIL5_wc / 2
c5_eff = 5 * 8.0e-6  # 5x 10uF 50V 1206 X5R @ 5V (~80% retained = 40uF >= 33uF TI Table 9-2)
vrip5 = dIL5_nom / (8 * f5 * c5_eff) * 1000
p5_tot = (v5 * Iout5) * (1/0.915 - 1)
p5_ind = (Iout5 ** 2) * 0.026
p5_ic  = p5_tot - p5_ind
print(f"  5V  (U5 LMR51450SDRRR @1MHz, L=3.3uH Isat=12A > 9.6A ISC_max +{((Isat5/Isc5_max)-1)*100:.0f}%):")
print(f"      Vout={v5:.2f}V [{v5_min:.2f},{v5_max:.2f}]V | dIL={dIL5_nom:.2f}A (WC {dIL5_wc:.2f}A) | Ipk={ipk5_nom:.2f}A (WC {ipk5_wc:.2f}A < {Isc5_min}A ISC_min)")
print(f"      Ceff={c5_eff*1e6:.0f}uF (>=33uF TI) | Vrip={vrip5:.1f}mVpp | Loss: IC~{p5_ic:.2f}W + L4~{p5_ind:.2f}W = {p5_tot:.2f}W (Tj~{25+p5_ic*40:.0f}C @ RthJA=40C/W)")

# 5b. 12V, 9V rails: LMR54410DBVR @ 1.1MHz (PFM), L1-L3=SWPA5040S100MT (10uH, Isat=2.9A, Irms=2.1A, 83mOhm)
f1, L1, Isat1, Isc1_min, Isc1_max = 1.1e6, 10.0e-6, 2.9, 1.25, 1.9
print(f"  12V/9V (U2-U3 LMR54410DBVR @1.1MHz, L=10uH Isat=2.9A > 1.9A ISC_max +{((Isat1/Isc1_max)-1)*100:.0f}%):")
for rail, rtop, rbot, n_c, c_ea in [
    ("12V", 51e3, 3.6e3,  2, 5.5e-6),
    ("9V",  51e3, 4.99e3, 2, 6.5e-6),
]:
    vo = 0.800 * (1 + rtop / rbot)
    dIL = vo * (Vin_max - vo) / (Vin_max * L1 * f1)
    dIL_wc = vo * (Vin_max - vo) / (Vin_max * (L1 * 0.8) * (f1 * 0.90))
    i_guar = Isc1_min - dIL_wc / 2
    ceff = n_c * c_ea
    vrip = dIL / (8 * f1 * ceff) * 1000
    # Conduction + switching loss @ 1.0A
    D = vo / Vin_max
    p_ic = (1.0**2) * (D * 0.45 + (1 - D) * 0.24) + 0.14
    p_l = (1.0**2) * 0.083
    print(f"      {rail:3s}: Vout={vo:5.2f}V | dIL={dIL:.2f}A (WC {dIL_wc:.2f}A) | Guar Iout={i_guar:.2f}A | Ceff={ceff*1e6:.0f}uF | Vrip={vrip:.1f}mVpp | IC~{p_ic:.2f}W (Tj~{25+p_ic*80:.0f}C)")

# 6. 3.3V buck (U4 LMR54410DBVR fed from protected /VOUT), R40 69.8k / R41 22k, L3 10uH, 2x 10uF 50V 1206
v33 = 0.800 * (1 + 69.8e3 / 22e3)
v33_min = 0.79 * (1 + 69.8e3 * 0.99 / (22e3 * 1.01))
v33_max = 0.81 * (1 + 69.8e3 * 1.01 / (22e3 * 0.99))
v33_pfm_min, v33_pfm_max = v33_min * 0.985, v33_max * 1.025
print(f"\n--- 6. 3.3V BUCK (U4 LMR54410DBVR from protected VOUT, R40 69.8k / R41 22k) ---")
print(f"  Vout nom={v33:.3f}V | DC 1% R + VFB 0.79-0.81V: {v33_min:.3f}-{v33_max:.3f}V | with PFM -1.5%/+2.5%: {v33_pfm_min:.3f}-{v33_pfm_max:.3f}V")
for vin in (6.0, 12.0, 16.8, 18.19):
    ton = 3.3 / vin / f1 * 1e9
    dil = 3.3 * (vin - 3.3) / (vin * L1 * f1)
    print(f"  Vin={vin:5.2f}V: tON={ton:.0f}ns (typ min 60ns) | dIL={dil:.3f}A | peak at 1.0A={1.0 + dil/2:.2f}A (L3 Isat 2.9A)")
print("  Input range: buck UVLO rising 4.0V max, so 1S works only near full charge; 2S-4S fine while VOUT is above ~4V")

# 7. Pack-size simultaneous load & dropout check
print("\n--- 7. PACK-SIZE INPUT CURRENT & DROPOUT CHECK (I_OC_min = 4.95A) ---")
for cells, v_nom, v_cut in [(4, 14.8, 13.37), (3, 11.1, 10.03), (2, 7.4, 6.70), (1, 3.7, 3.37)]:
    # Input current for 5V @ 5A (25W)
    if v_cut >= 5.5:
        i_pi_nom = (v5 * 5.0) / (0.91 * v_nom)
        i_pi_cut = (v5 * 5.0) / (0.90 * v_cut)
        pi_str = f"5V@5A pulls {i_pi_nom:.2f}A nom ({i_pi_cut:.2f}A @ cutoff)"
    else:
        pi_str = "5V rail IN DROPOUT (below 5.5V)"
    active_rails = [r for r, vmin in [("3.3V", 4.0), ("5V", 5.6), ("9V", 9.8), ("12V", 13.0)] if v_cut >= vmin]
    max_p_cut = 4.8 * v_cut * 0.90  # keeping I_in <= 4.8A (< 4.95A OC_min)
    print(f"  {cells}S ({v_nom:4.1f}V nom, {v_cut:5.2f}V cut): {pi_str:42s} | Reg rails in-reg: {','.join(active_rails) or 'VBAT only'} | Max reg out @cut: ~{max_p_cut:.0f}W")
