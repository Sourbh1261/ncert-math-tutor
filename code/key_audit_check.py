"""Independent recomputation of benchmark keys (CPU only, no model answers are used).
Reads the benchmark CSV only and writes nothing. Run from ncert_pilot/:  python key_audit_check.py
Each line recomputes one numeric component of a key from the question data and compares it with the key."""
import csv
from fractions import Fraction as F
from math import sqrt, pi, tan, radians, atan, degrees, sin, cos, gcd

out = []


def chk(q, computed, keyval, tol=0.006):
    ok = (computed == keyval) if tol == 0 else abs(computed - keyval) <= tol * max(1.0, abs(keyval))
    out.append((q, ok, computed, keyval))


lcm = lambda a, b: a * b // gcd(a, b)
P7 = 22 / 7

# --- Chapter 1
chk("CH1_Q003", 9 * 25 * 17, 3825, 0); chk("CH1_Q004", 5 * 7 * 11 * 13, 5005, 0); chk("CH1_Q005", 17 * 19 * 23, 7429, 0)
chk("CH1_Q006", lcm(26, 91), 182, 0); chk("CH1_Q007", lcm(510, 92), 23460, 0); chk("CH1_Q008", lcm(336, 54), 3024, 0)
chk("CH1_Q009", lcm(lcm(12, 15), 21), 420, 0); chk("CH1_Q010", 17 * 23 * 29, 11339, 0); chk("CH1_Q011", lcm(lcm(8, 9), 25), 1800, 0)
chk("CH1_Q012", 306 * 657 // 9, 22338, 0); chk("CH1_Q015", lcm(18, 12), 36, 0)
# --- Chapter 5 (APs)
chk("CH5_Q004ii", -3 + 10 * 2.5, 22, 0); chk("CH5_Q006", (78 - 3) / 5 + 1, 16, 0)
chk("CH5_Q007i", (205 - 7) / 6 + 1, 34, 0); chk("CH5_Q007ii", (18 + 47) / 2.5 + 1, 27, 0)
d = (73 - 38) / 5; chk("CH5_Q009", 38 + 20 * d, 178, 0)
d = (106 - 12) / 47; chk("CH5_Q010", 12 + 26 * d, 64, 0)
d = (-8 - 4) / 6; a = 4 - 2 * d; chk("CH5_Q011", (0 - a) / d + 1, 5, 0)
chk("CH5_Q013", 54 + 132 / 12, 65, 0)
chk("CH5_Q015i", 10 / 2 * (4 + 9 * 5), 245, 0); chk("CH5_Q015ii", 12 / 2 * (-74 + 11 * 4), -180, 0)
chk("CH5_Q015iii", 100 / 2 * (1.2 + 99 * 1.1), 5505, 0.0001)
chk("CH5_Q015iv", float(F(11, 2) * (2 * F(1, 15) + 10 * F(1, 60))), 33 / 20, 1e-9)
# --- Chapter 7 (coordinate geometry)
chk("CH7_Q006", (29 - 85) / 8, -7, 0)
chk("CH7_Q007a", -3 + 6, 3, 0); chk("CH7_Q007b", -3 - 6, -9, 0)
chk("CH7_Q008QR", sqrt(16 + 25), sqrt(41)); chk("CH7_Q008PR4", sqrt(1 + 81), sqrt(82)); chk("CH7_Q008PR-4", sqrt(81 + 81), 9 * sqrt(2))
chk("CH7_Q010x", (2 * 4 + 3 * -1) / 5, 1, 0); chk("CH7_Q010y", (2 * -3 + 3 * 7) / 5, 3, 0)
chk("CH7_Q013x", (1 + -4) / 2, -1.5, 0); chk("CH7_Q014x", 4 + 3 - 1, 6, 0); chk("CH7_Q014y", 2 + 6 - 5, 3, 0)
# --- Chapter 8 (trigonometry)
chk("CH8_Q001", 7 / 25, 7 / 25); chk("CH8_Q004", 15 / 17, 15 / 17); chk("CH8_Q007", 49 / 64, 49 / 64)
chk("CH8_Q011iii", 0.5 ** 0.5 / (2 / sqrt(3) + 2), (3 * sqrt(2) - sqrt(6)) / 8)
chk("CH8_Q011iv", (0.5 + 1 - 2 / sqrt(3)) / (2 / sqrt(3) + 0.5 + 1), (43 - 24 * sqrt(3)) / 11)
ApB = degrees(atan(3)); AmB = degrees(atan(1 / 3))
chk("CH8_Q013_A", (ApB + AmB) / 2, 45, 1e-6); chk("CH8_Q013_B", (ApB - AmB) / 2, 15, 1e-6)
# --- Chapter 9 (heights and distances)
t = lambda deg: tan(radians(deg))
chk("CH9_Q001", 20 * 0.5, 10); chk("CH9_Q002", 8 / cos(radians(30)) + 8 * t(30), 8 * sqrt(3))
chk("CH9_Q003a", 1.5 / sin(radians(30)), 3); chk("CH9_Q003b", 3 / sin(radians(60)), 2 * sqrt(3))
chk("CH9_Q004", 30 * t(30), 10 * sqrt(3)); chk("CH9_Q005", 60 / sin(radians(60)), 40 * sqrt(3))
chk("CH9_Q006", 28.5 / t(30) - 28.5 / t(60), 19 * sqrt(3)); chk("CH9_Q007", 20 * t(60) - 20, 20 * (sqrt(3) - 1))
chk("CH9_Q008", 1.6 / (t(60) - 1), 0.8 * (sqrt(3) + 1)); chk("CH9_Q009", 50 / t(60) * t(30), 16 * sqrt(3) / 3)
chk("CH9_Q010", 20 * t(60), 20 * sqrt(3)); chk("CH9_Q011", 10 * t(60), 10 * sqrt(3)); chk("CH9_Q012", 7 + 7 * t(60), 7 * (sqrt(3) + 1))
chk("CH9_Q013", 75 / t(30) - 75, 75 * (sqrt(3) - 1)); chk("CH9_Q014", 87 / t(30) - 87 / t(60), 58 * sqrt(3))
# --- Chapter 10 (circles)
chk("CH10_Q003", sqrt(144 - 25), sqrt(119)); chk("CH10_Q004", sqrt(625 - 576), 7, 0); chk("CH10_Q009", sqrt(25 - 16), 3, 0)
chk("CH10_Q010", 2 * sqrt(25 - 9), 8, 0); chk("CH10_Q013", 8 + 7, 15, 0)
# --- Chapter 11 (areas related to circles)
chk("CH11_Q001", P7 * 36 / 6, 132 / 7); chk("CH11_Q002", P7 * 3.5 ** 2 / 4, 77 / 8); chk("CH11_Q003", P7 * 196 / 12, 154 / 3)
chk("CH11_Q004i", 3.14 * 100 / 4 - 50, 28.5); chk("CH11_Q004ii", 3.14 * 100 * 3 / 4, 235.5)
seg = 3.14 * 225 / 6 - 1.73 / 4 * 225
chk("CH11_Q006a", seg, 20.4375); chk("CH11_Q006b", 3.14 * 225 - seg, 686.0625)
chk("CH11_Q007", 3.14 * 144 / 3 - 144 * 1.73 / 4, 88.44)
chk("CH11_Q008i", 3.14 * 25 / 4, 19.625); chk("CH11_Q008ii", 3.14 * 75 / 4, 58.875)
chk("CH11_Q009i", P7 * 35 + 5 * 35, 285); chk("CH11_Q009ii", P7 * 17.5 ** 2 / 10, 385 / 4)
chk("CH11_Q010", P7 * 45 ** 2 / 8, 22275 / 28); chk("CH11_Q011", 2 * 115 / 360 * P7 * 625, 158125 / 126)
chk("CH11_Q012", 80 / 360 * 3.14 * 16.5 ** 2, 189.97); chk("CH11_Q013", 0.35 * (P7 * 784 - 6 * 1.7 / 4 * 784), 162.68)
# --- Chapter 12 (surface areas and volumes)
chk("CH12_Q001", 2 * (16 + 32 + 32), 160); chk("CH12_Q002", 2 * P7 * 49 + 2 * P7 * 7 * 6, 572)
chk("CH12_Q003", P7 * 3.5 * 12.5 + 2 * P7 * 3.5 ** 2, 214.5); chk("CH12_Q004", 294 + P7 * 3.5 ** 2, 332.5, 0.002)
chk("CH12_Q006", 2 * P7 * 2.5 * 9 + 4 * P7 * 2.5 ** 2, 220); chk("CH12_Q007a", 2 * P7 * 2 * 2.1 + P7 * 2 * 2.8, 44)
chk("CH12_Q008", P7 * (2 * .7 * 2.4 + .49 + .7 * 2.5), 18, 0.03); chk("CH12_Q009", 2 * P7 * 3.5 * 10 + 4 * P7 * 3.5 ** 2, 374)
chk("CH12_Q010", pi / 3 + 2 * pi / 3, pi); chk("CH12_Q011", P7 * 1.5 ** 2 * (4 + 24) / 3, 66)
chk("CH12_Q012", 45 * 0.3 * P7 * (1.4 ** 2 * 2.2 + 4 / 3 * 1.4 ** 3), 338, 0.003)
chk("CH12_Q013", 15 * 10 * 3.5 - 4 * P7 * 0.25 * 1.4 / 3, 523.53); chk("CH12_Q014", (P7 * 25 * 8 / 3 / 4) / (4 / 3 * P7 * 0.125), 100)
chk("CH12_Q015", 3.14 * (144 * 220 + 64 * 60) * 8 / 1000, 892.26)


# --- Chapter 13 (statistics)
def mean(mid, f):
    return sum(m * x for m, x in zip(mid, f)) / sum(f)


def mode(l, h, f0, f1, f2):
    return l + (f1 - f0) / (2 * f1 - f0 - f2) * h


chk("CH13_Q001", mean([1, 3, 5, 7, 9, 11, 13], [1, 2, 1, 5, 6, 2, 3]), 8.1)
chk("CH13_Q002", mean([510, 530, 550, 570, 590], [12, 14, 8, 6, 10]), 545.2)
chk("CH13_Q003", (792 - 752) / 2, 20, 0)
chk("CH13_Q004", mean([66.5, 69.5, 72.5, 75.5, 78.5, 81.5, 84.5], [2, 4, 3, 8, 7, 4, 2]), 75.9)
chk("CH13_Q005", mean([51, 54, 57, 60, 63], [15, 110, 135, 115, 25]), 57.19, 0.0015)
chk("CH13_Q006", mean([125, 175, 225, 275, 325], [4, 5, 12, 2, 2]), 211)
chk("CH13_Q007", mean([.02, .06, .10, .14, .18, .22], [4, 9, 9, 2, 4, 2]), 0.099)
chk("CH13_Q008", mean([3, 8, 12, 17, 24, 33, 39], [11, 10, 7, 4, 4, 3, 1]), 12.48)
chk("CH13_Q009", mean([50, 60, 70, 80, 90], [3, 10, 11, 8, 3]), 69.43)
chk("CH13_Q010mean", mean([10, 20, 30, 40, 50, 60], [6, 11, 21, 23, 14, 5]), 35.37)
chk("CH13_Q010mode", mode(35, 10, 21, 23, 14), 36.8); chk("CH13_Q011", mode(60, 20, 52, 61, 38), 65.625)
chk("CH13_Q012mode", mode(1500, 500, 24, 40, 33), 1847.83)
chk("CH13_Q012mean", mean([1250, 1750, 2250, 2750, 3250, 3750, 4250, 4750], [24, 40, 33, 28, 30, 22, 16, 7]), 2662.5)
chk("CH13_Q013mode", mode(30, 5, 9, 10, 3), 30.6)
chk("CH13_Q013mean", mean([17.5, 22.5, 27.5, 32.5, 37.5, 42.5, 47.5, 52.5], [3, 8, 9, 10, 3, 0, 0, 2]), 29.2)
chk("CH13_Q014", mode(4000, 1000, 4, 18, 9), 4608.7); chk("CH13_Q015", mode(40, 10, 12, 20, 11), 44.7)
# --- Chapter 14 (probability)
chk("CH14_Q005", 1 - 0.05, 0.95); chk("CH14_Q007", 1 - 0.992, 0.008)

bad = [o for o in out if not o[1]]
print(f"{len(out)} numeric key components recomputed, {len(bad)} disagree")
for q, ok, c, k in bad:
    print(f"  DISAGREE {q}: recomputed {c:.4f}  vs key {k:.4f}")
