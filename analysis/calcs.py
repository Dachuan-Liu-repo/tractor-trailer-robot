"""Design calculations for the tractor-trailer robot.

Inputs marked [CAD] are measured from the SolidWorks model (mass properties,
measure, interference/motion checks). Inputs marked [DS] are vendor datasheet
values. Inputs marked [ASSUMED] are engineering assumptions - change them and
re-run. Run:  python3 analysis/calcs.py
"""
import math

g = 9.81

# ---------------- geometry [CAD] (mm) ----------------
WHEEL_D = 40.0            # [DS] Pololu 40x7 wheel
TRACK = 71.0              # wheel centre to wheel centre
WHEELBASE = 55.0          # drive axle -> ball caster
L_TRAILER = 95.0          # hitch (on drive-axle midpoint) -> trailer axle
HITCH_STOP_DEG = 92.0     # mechanical stop (clash-free <= 92, contact at 93)
TRAILER_CASTER_X = 66.0   # hitch -> trailer front ball caster
PAD_CLEARANCE = 0.5       # coupler pad above the fork top when coupled
MAGNET_GAP = 2.5          # magnet -> AS5600 chip, constant over the hitch range
FUNNEL_HALF_W = 17.8      # V-funnel half width at its mouth
SLOT_HALF_W = 5.3         # kingpin slot half width
KINGPIN_R = 5.0
RAMP_START_Z, FORK_TOP_Z = 40.4, 43.0   # lead-in ramp, height above ground
FINGER_T, FINGER_SPAN = 2.5, 5.3       # latch finger section (square) and lever

# ---------------- mass properties [CAD] ----------------
M_TRACTOR = 0.10168       # kg, all parts, printed parts at 100 % infill PLA
CG_TRACTOR_X = 17.10      # mm ahead of drive axle
CG_TRACTOR_H = 22.98      # mm above ground
M_TRAILER = 0.05533       # kg, empty
CG_TRAILER_X = 78.70      # mm behind hitch
BED_CENTRE_X = 85.0       # mm behind hitch (payload assumed centred in bed)

# ---------------- motor [DS] Pololu #3065, 100:1 HPCB 6 V ----------------
RPM_NL_6V = 330.0
STALL_KGCM_6V = 1.6
STALL_A_6V = 1.5
DRIVER_CONT_A = 1.2       # [DS] DRV8833 carrier, per channel

# ---------------- assumptions ----------------
V_BATT_NOM, V_BATT_MAX = 3.7, 4.2   # 1S LiPo
MU = 0.6                  # [ASSUMED] silicone tyre on smooth lab floor
CRR = 0.03                # [ASSUMED] rolling resistance, small hard wheels
PLA_STRENGTH_MPA = 50.0   # [ASSUMED] typical PLA tensile strength
I_AVG_A = 0.35            # [ASSUMED] average draw: 2 motors cruising + MCU radio
BATT_MAH = 500.0          # [DS] Adafruit #1578, 3.7 V 500 mAh


def loads(payload_kg):
    """Static normal loads (N). The trailer stands on its own wheels and front
    ball caster, coupled or parked; the coupler pad clears the fork, so the
    hitch passes horizontal force only."""
    lever = L_TRAILER - TRAILER_CASTER_X          # trailer caster -> trailer axle
    t_caster = (M_TRAILER * g * (L_TRAILER - CG_TRAILER_X)
                + payload_kg * g * (L_TRAILER - BED_CENTRE_X)) / lever
    trailer_axle = (M_TRAILER + payload_kg) * g - t_caster
    caster = M_TRACTOR * g * CG_TRACTOR_X / WHEELBASE
    drive = M_TRACTOR * g - caster
    return t_caster, trailer_axle, caster, drive


print("== 1. Static loads ==")
for mp in (0.0, 0.1, 0.2):
    tc, ta, c, d = loads(mp)
    print(f"payload {mp*1000:4.0f} g: trailer caster {tc:.3f} N, trailer axle {ta:.3f} N, "
          f"tractor caster {c:.3f} N, drive wheels {d:.3f} N, hitch 0 N vertical")

print("\n== 2. Drive train (linear scaling of datasheet 6 V values with voltage) ==")
r = WHEEL_D / 2 / 1000
for v in (V_BATT_NOM, V_BATT_MAX):
    rpm = RPM_NL_6V * v / 6
    speed = rpm * 2 * math.pi / 60 * r
    stall_nm = STALL_KGCM_6V * v / 6 * g / 100
    stall_a = STALL_A_6V * v / 6
    print(f"{v:.1f} V: no-load {rpm:.0f} rpm -> {speed:.2f} m/s, stall torque "
          f"{stall_nm*1000:.0f} mN.m/motor -> {stall_nm/r:.2f} N/wheel, stall current "
          f"{stall_a:.2f} A (driver continuous {DRIVER_CONT_A} A)")

print("\n== 3. Traction vs demand ==")
stall_force_total = 2 * (STALL_KGCM_6V * V_BATT_NOM / 6 * g / 100) / r
for mp in (0.0, 0.2):
    h, ta, c, d = loads(mp)
    m = M_TRACTOR + M_TRAILER + mp
    f_trac = MU * d
    f_roll = CRR * m * g
    a_max = (f_trac - f_roll) / m
    grade = math.degrees(math.asin(min(1.0, (f_trac - f_roll) / (m * g))))
    print(f"payload {mp*1000:4.0f} g: traction limit {f_trac:.2f} N, rolling resistance "
          f"{f_roll:.3f} N, max accel {a_max:.2f} m/s^2, max grade {grade:.0f} deg; "
          f"motor stall force {stall_force_total:.1f} N -> traction-limited "
          f"(x{stall_force_total/f_trac:.0f} torque margin)")

print("\n== 4. Tractor stability ==")
half = TRACK / 2
edge = math.hypot(half, WHEELBASE)
d_side = (half * WHEELBASE - half * CG_TRACTOR_X) / edge   # CG -> wheel-caster edge
print(f"side tip (about wheel-caster line): margin {d_side:.1f} mm -> "
      f"{math.degrees(math.atan(d_side / CG_TRACTOR_H)):.0f} deg static tilt")
print(f"pitch back about drive axle: accel limit {CG_TRACTOR_X / CG_TRACTOR_H:.2f} g")
print(f"pitch forward about caster: decel limit {(WHEELBASE - CG_TRACTOR_X) / CG_TRACTOR_H:.2f} g")

print("\n== 5. Trailer kinematics (on-axle hitch) ==")
print("steady turn of radius R (drive-axle midpoint): sin(phi) = L/R, "
      "trailer axle radius = sqrt(R^2 - L^2)")
for R in (100, 150, 200, 300, 500):
    phi = math.degrees(math.asin(L_TRAILER / R))
    rt = math.sqrt(R * R - L_TRAILER ** 2)
    print(f"R = {R:3d} mm: hitch angle {phi:5.1f} deg, trailer cuts inside by {R - rt:5.1f} mm")
print(f"smallest steady turning radius: R = L = {L_TRAILER:.0f} mm (phi = 90 deg)")
print("straight pull after a pivot: tan(phi/2) = tan(phi0/2) * exp(-d/L)")
for target in (30, 10, 5):
    d = L_TRAILER * math.log(math.tan(math.radians(45)) / math.tan(math.radians(target / 2)))
    print(f"after a 90 deg in-place pivot, hitch angle falls below {target:2d} deg "
          f"after {d:.0f} mm of straight travel")

resid = HITCH_STOP_DEG - 90.0
d = L_TRAILER * math.log(math.tan(math.radians(45)) / math.tan(math.radians(resid / 2)))
print(f"a second 90 deg pivot in the same direction stays off the {HITCH_STOP_DEG:.0f} deg stop only if "
      f"the hitch angle is back under {resid:.0f} deg: {d:.0f} mm of straight travel")

print("\n== 6. Coupler strength ==")
f_pull = MU * loads(0.0)[3]          # the most the tractor can pull before its wheels slip
S_fin = FINGER_T ** 3 / 6
print("the pull goes through the latch finger into its pocket wall; the servo carries no load")
for label, F in (("largest pull (traction limit)", f_pull), ("10 N pulled by hand", 10.0)):
    s = F * FINGER_SPAN / S_fin
    print(f"latch finger, {label}: {F:.2f} N -> {s:.1f} MPa (safety factor {PLA_STRENGTH_MPA / s:.0f})")
b, hgt, arm = 10.0, 4.0, 52.5        # gooseneck arm, PLA, cantilever from the upright
S_vert, S_lat = b * hgt ** 2 / 6, hgt * b ** 2 / 6
s = 10.0 * arm / S_vert
print(f"gooseneck arm, 10 N vertical handling load: {s:.2f} MPa (safety factor {PLA_STRENGTH_MPA / s:.0f})")
s = 10.0 * arm / S_lat
print(f"gooseneck arm, 10 N sideways (against a stop): {s:.2f} MPa (safety factor {PLA_STRENGTH_MPA / s:.0f})")

print("\n== 7. Hitch-angle sensing ==")
print(f"AS5600 12-bit: {360 / 4096:.3f} deg/count; magnet-to-chip air gap {MAGNET_GAP} mm [CAD] "
      f"(datasheet range 0.5-3 mm); no magnet in range = no trailer coupled")

print("\n== 8. Run time (rough) ==")
print(f"{BATT_MAH:.0f} mAh / {I_AVG_A*1000:.0f} mA = {BATT_MAH / (I_AVG_A * 1000):.1f} h")

print("\n== 9. Docking (tractor reverses under a parked trailer) ==")
print(f"no lift needed: the pad rides {PAD_CLEARANCE} mm above the fork, so the tractor slides "
      f"under the parked trailer without raising it")
print(f"lateral capture at the funnel mouth: +/-{FUNNEL_HALF_W - KINGPIN_R:.1f} mm; "
      f"kingpin play in the slot: {SLOT_HALF_W - KINGPIN_R:.1f} mm a side")
print(f"lead-in ramps: a pad sitting up to {FORK_TOP_Z + PAD_CLEARANCE - RAMP_START_Z:.1f} mm low "
      f"meets a slope, not the fork edge")
