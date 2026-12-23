#!/usr/bin/env python3
"""Rev 8.2 ON input: hand calculations from datasheet limits (not measured).

Covers the added drain in each state, the cutoff shift from Q5 off-leakage,
the current the ON pin draws or sources, and the SHDN-low current through R7.
Simulation results are in README.md (Rev 8.2 section).
"""

R7 = 150e3
R15 = R18 = 2e6
R16 = R17 = 22e3
VBE = 0.6          # Q4 base-emitter, approx
VD3 = 0.6          # D3 forward drop, approx
Q5_IDSS_25C = 80e-9  # 2N7002 datasheet max off leakage at 25 C

print("LTC4368-1 1S-4S LIPO CUTOFF BOARD (FLATLINER) - REV 8.2 ON/OFF INPUT CALCULATIONS")
print()
print("Added drain, board allowed on (Q4 on, Q5 off): R15 from VIN into the base, R18 from VIN into Q4 collector")
for vin in (3.6, 7.4, 11.1, 16.8, 18.19):
    i15 = (vin - VBE) / R15
    i18 = (vin - 0.05) / R18
    print(f"  VIN {vin:5.2f} V : R15 {i15*1e6:5.2f} uA + R18 {i18*1e6:5.2f} uA = {(i15+i18)*1e6:5.2f} uA")
print()
print("Added drain, input commands off (Q4 off, Q5 on, SHDN held low): R18 + SHDN-low current through R7")
for vin in (3.6, 7.4, 11.1, 16.8, 18.19):
    i18 = vin / R18
    i7 = vin / R7
    print(f"  VIN {vin:5.2f} V : R18 {i18*1e6:5.2f} uA + R7 {i7*1e6:6.1f} uA = {(i18+i7)*1e6:6.1f} uA")
print()
print("Cutoff shift from Q5 off-leakage (leakage flows only through R7):")
for ilk in (Q5_IDSS_25C, 1e-6):
    print(f"  {ilk*1e9:6.0f} nA -> {R7*ilk*1e3:6.1f} mV lower cutoff")
print()
print("ON pin current:")
for vh in (3.3, 5.0):
    print(f"  driven high {vh} V, JPOFF open    : ~{(vh-VBE)/R16*1e6:5.1f} uA into the board")
    print(f"  driven high {vh} V, JPOFF bridged : ~{(vh-VBE)/R16*1e6 + VBE/R17*1e6:5.1f} uA into the board")
print(f"  held at 0 V, VIN 18.19 V           : board feeds the pin <= {(18.19-VBE)/R15*1e6:4.1f} uA through R15")
print(f"  battery reversed, pin driven 5 V  : ~{(5.0+VD3)/R16*1e6:5.1f} uA, limited by R16 and D3")
print(f"  open pin, battery reversed        : D3 clamps near -{VD3:.1f} V")

# Rev 8.4 INH input (J3.3 -> R19 22k pull-down + Q6 2N7002 pulling ONB low)
R19 = 22e3
print()
print("Rev 8.4 INH input current & R19 power (INH driven high; Q6 pulls ONB low, zero SHDN leakage):")
for vinh in (3.198, 3.3, 5.0, 12.0, 16.8):
    i_inh = vinh / R19
    p_r19 = vinh * i_inh
    print(f"  INH {vinh:6.3f} V : I_INH = {i_inh*1e6:6.1f} uA, P(R19) = {p_r19*1e3:5.2f} mW (0603 rated 100 mW)")
