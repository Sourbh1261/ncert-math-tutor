"""
Build the number-perturbed NCERT benchmark (contamination control).

Each item is a TEMPLATE of one original benchmark question: the wording is kept and only the numbers
change. The answer is COMPUTED by a formula, not typed by hand. Every template is verified first:
with the ORIGINAL numbers it must reproduce the original question text and the original verified
reference answer exactly. Only then is it used with the new numbers.

Usage (from ncert_pilot/):   python make_perturbed_benchmark.py
Reads   benchmark/benchmark_ch1_14_210q_experiment_FINAL_V5.csv
Writes  benchmark/benchmark_perturbed_v1.csv
"""
import csv
import math
import os
import re
import sys
from fractions import Fraction as F

SRC = os.path.join("benchmark", "benchmark_ch1_14_210q_experiment_FINAL_V5.csv")
OUT = os.path.join("benchmark", "benchmark_perturbed_v1.csv")
if len(sys.argv) > 1:
    SRC, OUT = sys.argv[1], sys.argv[2]
PI = F(22, 7)


# ------------------------------------------------------------------ formatting helpers
def num(x):
    """Fraction/int -> '12', '3.5', '545.2' (exact terminating decimal) ."""
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    d = x.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    assert d == 1, f"non-terminating decimal {x}"
    s = f"{float(x):.6f}".rstrip("0").rstrip(".")
    assert F(s) == x, (s, x)
    return s


def fr(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def ordinal(n):
    suf = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suf}"


def poly(a, b, c, v="x"):
    """integer coefficients -> '4x^2 - x - 4', 'x^2 + 5'."""
    def term(k, body, first):
        if k == 0:
            return ""
        mag = abs(k)
        coef = "" if (mag == 1 and body) else str(mag)
        if first:
            return ("-" if k < 0 else "") + coef + body
        return (" - " if k < 0 else " + ") + coef + body
    s = term(a, f"{v}^2", True)
    s += term(b, v, s == "")
    s += term(c, "", s == "")
    return s


def lin(a, b, c=None, rhs=None):
    """'5x - 4y + 8 = 0' (c given) or '2x - 3y = 8' (rhs given)."""
    def t(k, body, first):
        mag = abs(k)
        coef = "" if mag == 1 else str(mag)
        if first:
            return ("-" if k < 0 else "") + coef + body
        return (" - " if k < 0 else " + ") + coef + body
    s = t(a, "x", True) + t(b, "y", False)
    if rhs is not None:
        return f"{s} = {rhs}"
    return s + (f" - {abs(c)}" if c < 0 else f" + {c}") + " = 0"


def factorise(n):
    out, p = [], 2
    while n > 1:
        e = 0
        while n % p == 0:
            n //= p
            e += 1
        if e:
            out.append(f"{p}^{e}" if e > 1 else str(p))
        p += 1
    return " * ".join(out)


def lcm(*xs):
    r = 1
    for x in xs:
        r = r * x // math.gcd(r, x)
    return r


def hcf(*xs):
    r = 0
    for x in xs:
        r = math.gcd(r, x)
    return r


def isq(n):
    r = math.isqrt(n)
    assert r * r == n, f"{n} is not a perfect square"
    return r


def sp(n):
    """NCERT spaced negative: -2 -> '- 2'."""
    return f"- {abs(n)}" if n < 0 else str(n)


def ratio_class(a1, b1, c1, a2, b2, c2):
    if a1 * b2 != a2 * b1:
        return "intersect"
    if a1 * c2 == a2 * c1 and b1 * c2 == b2 * c1:
        return "coincident"
    return "parallel"


def root3(coef, tail=""):
    return f"{num(coef)}*sqrt(3){tail} m"


# ------------------------------------------------------------------ templates
# each: id -> (function(params) -> (question, answer), original params, new params)
T = {}


def tpl(qid, orig, new):
    def deco(fn):
        T[qid] = (fn, orig, new)
        return fn
    return deco


# ---- Chapter 1
@tpl("CH1_Q001", (140,), (252,))
@tpl("CH1_Q003", (3825,), (2475,))
def _pf(n):
    return f"Express {n} as a product of its prime factors.", factorise(n)


@tpl("CH1_Q006", (26, 91), (34, 119))
@tpl("CH1_Q008", (336, 54), (420, 90))
def _lh2(a, b):
    L, H = lcm(a, b), hcf(a, b)
    return (f"Find the LCM and HCF of {a} and {b} and verify that LCM * HCF is the product of the two numbers.",
            f"LCM = {L}; HCF = {H}; LCM * HCF = {L} * {H} = {L * H} = {a} * {b}.")


@tpl("CH1_Q009", (12, 15, 21), (18, 24, 30))
def _lh3(a, b, c):
    return (f"Find the LCM and HCF of {a}, {b} and {c} by applying the prime factorisation method.",
            f"LCM = {lcm(a, b, c)}; HCF = {hcf(a, b, c)}")


@tpl("CH1_Q012", (306, 657), (396, 572))
def _lcm_from_hcf(a, b):
    return f"Given that HCF({a}, {b}) = {hcf(a, b)}, find LCM({a}, {b}).", str(lcm(a, b))


@tpl("CH1_Q015", (18, 12), (24, 16))
def _round(a, b):
    return (f"There is a circular path around a sports field. Sonia takes {a} minutes to drive one round, while Ravi "
            f"takes {b} minutes. They start together at the same point and move in the same direction. After how many "
            f"minutes will they meet again at the starting point?", f"{lcm(a, b)} minutes")


# ---- Chapter 2
@tpl("CH2_Q006", (6, -7, -3), (6, -1, -2))
@tpl("CH2_Q009", (3, -1, -4), (3, 5, -2))
def _zeroes(a, b, c):
    r = isq(b * b - 4 * a * c)
    z = sorted([F(-b - r, 2 * a), F(-b + r, 2 * a)])
    return (f"Find the zeroes of {poly(a, b, c)} and verify the relationship between the zeroes and the coefficients.",
            f"Zeroes: {fr(z[0])}, {fr(z[1])}. Sum = {fr(z[0] + z[1])} = -b/a; product = {fr(z[0] * z[1])} = c/a.")


@tpl("CH2_Q010", (F(1, 4), F(-1)), (F(2, 3), F(-2)))
@tpl("CH2_Q013", (F(-1, 4), F(1, 4)), (F(-1, 3), F(1, 6)))
@tpl("CH2_Q014", (F(4), F(1)), (F(5), F(2)))
def _from_sp(s, p):
    k = lcm(s.denominator, p.denominator)
    return (f"Find a quadratic polynomial whose zeroes have sum {fr(s)} and product {fr(p)}.",
            poly(k, int(-s * k), int(p * k)))


# ---- Chapter 3
@tpl("CH3_Q001", (10, 4), (16, 6))
def _quiz(n, d):
    g = F(n + d, 2)
    assert g.denominator == 1 and n - g > 0
    return (f"{n} students of Class X took part in a Mathematics quiz. If the number of girls is {d} more than the "
            f"number of boys, find the number of boys and girls who took part in the quiz.",
            f"Girls = {g}, Boys = {n - g}")


@tpl("CH3_Q002", (5, 7, 50, 46), (5, 7, 62, 58))
def _pens(a, b, c1, c2):
    # a*x + b*y = c1 ; b*x + a*y = c2
    det = a * a - b * b
    x, y = F(c1 * a - c2 * b, det), F(c2 * a - c1 * b, det)
    assert x.denominator == 1 and y.denominator == 1 and x > 0 and y > 0
    return (f"{a} pencils and {b} pens together cost Rs.{c1}, whereas {b} pencils and {a} pens together cost Rs.{c2}. "
            f"Find the cost of one pencil and one pen.", f"Pencil = Rs.{x}; Pen = Rs.{y}")


@tpl("CH3_Q004", (9, 3, 12, 18, 6, 24), (4, 6, 10, 6, 9, 20))
@tpl("CH3_Q005", (6, -3, 10, 2, -1, 9), (8, -4, 7, 2, 1, 5))
def _ratios(a1, b1, c1, a2, b2, c2):
    ans = {"intersect": "Intersect at a point", "coincident": "Coincident", "parallel": "Parallel"}
    return (f"On comparing the ratios for {lin(a1, b1, c1)} and {lin(a2, b2, c2)}, determine whether the lines "
            f"intersect, are parallel or coincident.", ans[ratio_class(a1, b1, c1, a2, b2, c2)])


@tpl("CH3_Q007", (2, -3, 8, 4, -6, 9), (3, -5, 7, 6, -10, 14))
def _consistent(a1, b1, r1, a2, b2, r2):
    k = ratio_class(a1, b1, -r1, a2, b2, -r2)
    return (f"Determine whether {lin(a1, b1, rhs=r1)} and {lin(a2, b2, rhs=r2)} are consistent or inconsistent.",
            "Inconsistent" if k == "parallel" else "Consistent")


@tpl("CH3_Q014", (36, 4), (46, 6))
def _garden(h, d):
    L = F(h + d, 2)
    assert L.denominator == 1
    return (f"Half the perimeter of a rectangular garden is {h} m. Its length is {d} m more than its width. Find the "
            f"dimensions of the garden.", f"Length = {L} m; Breadth = {h - L} m")


# ---- Chapter 4
@tpl("CH4_Q009", (528,), (300,))
def _plot(area):
    isq(1 + 8 * area)  # a whole-number breadth exists
    return (f"Represent the area of a rectangular plot as a quadratic equation when its area is {area} m^2 and its "
            f"length is one metre more than twice its breadth.",
            f"{poly(2, 1, -area)} = 0, where x is the breadth in metres.")


@tpl("CH4_Q010", (306,), (462,))
def _consec(p):
    isq(1 + 4 * p)
    return (f"Represent the product of two consecutive positive integers as a quadratic equation when the product is {p}.",
            f"{poly(1, 1, -p)} = 0, where x is the smaller integer.")


@tpl("CH4_Q011", (1, -3, -10), (1, -4, -21))
def _roots(a, b, c):
    r = isq(b * b - 4 * a * c)
    z = sorted([F(-b - r, 2 * a), F(-b + r, 2 * a)])
    return f"Find the roots of {poly(a, b, c)} = 0 by factorisation.", f"{fr(z[0])} and {fr(z[1])}"


@tpl("CH4_Q014", (2, -3, 5), (3, -4, 2))
def _nature(a, b, c):
    assert b * b - 4 * a * c < 0
    return f"Find the nature of the roots of {poly(a, b, c)} = 0. If real roots exist, find them.", "No real roots"


# ---- Chapter 5
@tpl("CH5_Q006", (3, 5, 78), (4, 7, 144))
def _which_term(a, d, t):
    n = F(t - a, d) + 1
    assert n.denominator == 1
    return (f"Which term of the AP : {a}, {a + d}, {a + 2 * d}, {a + 3 * d}, . . . ,is {t}?", f"{ordinal(int(n))} term")


@tpl("CH5_Q008", (11, -3, -150), (13, -4, -151))
def _is_term(a, d, t):
    n = F(t - a, d) + 1
    return (f"Check whether {sp(t)} is a term of the AP : {a}, {a + d}, {a + 2 * d}, {a + 3 * d} . . .",
            "Yes" if n.denominator == 1 and n >= 1 else "No")


@tpl("CH5_Q009", (31, 11, 38, 16, 73), (25, 9, 31, 14, 56))
def _nth(n, p, vp, q, vq):
    d = F(vq - vp, q - p)
    a = vp - (p - 1) * d
    return (f"Find the {ordinal(n)} term of an AP whose {ordinal(p)} term is {vp} and the {ordinal(q)} term is {vq}.",
            fr(a + (n - 1) * d))


@tpl("CH5_Q010", (50, 3, 12, 106, 29), (40, 4, 15, 123, 25))
def _ap50(N, p, vp, last, n):
    d = F(last - vp, N - p)
    a = vp - (p - 1) * d
    return (f"An AP consists of {N} terms of which {ordinal(p)} term is {vp} and the last term is {last}. "
            f"Find the {ordinal(n)} term.", fr(a + (n - 1) * d))


@tpl("CH5_Q011", (3, 9, 4, -8), (4, 10, 9, -9))
def _zero_term(p, q, vp, vq):
    d = F(vq - vp, q - p)
    a = vp - (p - 1) * d
    n = -a / d + 1
    assert n.denominator == 1 and n >= 1
    return (f"If the {ordinal(p)} and the {ordinal(q)} terms of an AP are {sp(vp)} and {sp(vq)} respectively, "
            f"which term of this AP is zero?", f"{ordinal(int(n))} term")


@tpl("CH5_Q012", (17, 10, 7), (21, 9, 36))
def _cd(p, q, diff):
    return (f"The {ordinal(p)} term of an AP exceeds its {ordinal(q)} term by {diff}. Find the common difference.",
            fr(F(diff, p - q)))


@tpl("CH5_Q013", (3, 12, 132, 54), (5, 8, 120, 40))
def _more_than(a, d, more, k):
    n = k + F(more, d)
    assert n.denominator == 1
    return (f"Which term of the AP : {a}, {a + d}, {a + 2 * d}, {a + 3 * d}, . . . will be {more} more than its "
            f"{ordinal(k)} term?", f"{ordinal(int(n))} term")


# ---- Chapter 6
@tpl("CH6_Q005", (6, 4, 28), (8, 6, 45))
def _shadow(pole, s1, s2):
    return (f"A vertical pole of length {pole} m casts a shadow {s1} m long on the ground and at the same time a tower "
            f"casts a shadow {s2} m long. Find the height of the tower.", f"{fr(F(pole * s2, s1))} m")


# ---- Chapter 7
@tpl("CH7_Q003", (1, 5, 2, 3, -2, -11), (1, 4, 3, 8, -2, -2))
def _collinear(x1, y1, x2, y2, x3, y3):
    area2 = x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2)
    return (f"Determine if the points ({sp(x1)}, {sp(y1)}), ({sp(x2)}, {sp(y2)}) and ({sp(x3)}, {sp(y3)}) are collinear.",
            "Yes" if area2 == 0 else "No")


@tpl("CH7_Q006", (2, -5, -2, 9), (3, -4, -1, 8))
def _xaxis(x1, y1, x2, y2):
    x = F(x2 * x2 + y2 * y2 - x1 * x1 - y1 * y1, 2 * (x2 - x1))
    assert x.denominator == 1
    return (f"Find the point on the x-axis which is equidistant from ({x1}, {y1}) and ({x2}, {y2}).",
            f"({sp(int(x))}, 0)")


@tpl("CH7_Q007", (2, -3, 10, 10), (1, -2, 13, 13))
def _yvals(px, py, qx, dist):
    dy = isq(dist * dist - (qx - px) ** 2)
    return (f"Find the values of y for which the distance between the points P({px}, {sp(py)}) and Q({qx}, y) is "
            f"{dist} units.", f"{sp(py - dy)}, {sp(py + dy)}")


@tpl("CH7_Q010", (-1, 7, 4, -3, 2, 3), (-2, 8, 6, -4, 1, 3))
def _section(x1, y1, x2, y2, m, n):
    x, y = F(m * x2 + n * x1, m + n), F(m * y2 + n * y1, m + n)
    return (f"Find the coordinates of the point which divides the join of ({x1}, {y1}) and ({x2}, {y2}) in the ratio "
            f"{m} : {n}.", f"({fr(x)}, {fr(y)}).")


@tpl("CH7_Q012", (-3, 10, 6, -8, -1, 6), (-4, 9, 8, -9, 0, 3))
def _ratio(x1, y1, x2, y2, px, py):
    k = F(px - x1, x2 - px)
    assert k == F(py - y1, y2 - py) and k > 0
    return (f"Find the ratio in which the line segment joining the points ({x1}, {y1}) and ({x2}, {y2}) is divided by "
            f"({px}, {py}).", f"{k.numerator} : {k.denominator}.")


@tpl("CH7_Q014", (1, 2, 4, 6, 3, 5), (2, 1, 5, 7, 4, 6))
def _pgram(ax, ay, bx, cy, dx, dy):
    return (f"If ({ax}, {ay}), ({bx}, y), (x, {cy}) and ({dx}, {dy}) are the vertices of a parallelogram taken in order, "
            f"find x and y.", f"x = {bx + dx - ax}, y = {ay + cy - dy}.")


# ---- Chapter 8
@tpl("CH8_Q001", (24, 7), (15, 8))
def _sincos(ab, bc):
    h = isq(ab * ab + bc * bc)
    return (f"In triangle ABC, right-angled at B, AB = {ab} cm and BC = {bc} cm. Determine: (i) sin A and cos A; "
            f"(ii) sin C and cos C.",
            f"(i) sin A = {fr(F(bc, h))}, cos A = {fr(F(ab, h))}; (ii) sin C = {fr(F(ab, h))}, cos C = {fr(F(bc, h))}.")


@tpl("CH8_Q004", (15, 8), (12, 5))
def _cot(k, v):
    h = isq(k * k + v * v)          # cot A = v/k : adjacent v, opposite k
    return f"Given {k} cot A = {v}, find sin A and sec A.", f"sin A = {fr(F(k, h))}; sec A = {fr(F(h, v))}."


@tpl("CH8_Q007", (7, 8), (5, 6))
def _cot2(p, q):
    v = fr(F(p * p, q * q))
    return (f"If cot(theta) = {p}/{q}, evaluate: (i) (1 + sin(theta))(1 - sin(theta))/((1 + cos(theta))(1 - cos(theta))); "
            f"(ii) cot^2(theta).", f"(i) {v}; (ii) {v}.")


@tpl("CH8_Q010", (25, 5), (32, 8))
def _pqr(s, pq):
    qr = F(s * s - pq * pq, 2 * s)
    pr = s - qr
    assert qr.denominator == 1
    return (f"In triangle PQR, right-angled at Q, PR + QR = {s} cm and PQ = {pq} cm. Determine the values of sin P, "
            f"cos P and tan P.", f"sin P = {fr(qr / pr)}; cos P = {fr(pq / pr)}; tan P = {fr(qr / pq)}.")


# ---- Chapter 9  (angles kept, lengths changed)
@tpl("CH9_Q001", (20,), (36,))
def _rope(L):
    return (f"A circus artist is climbing a {L} m long rope, which is tightly stretched and tied from the top of a "
            f"vertical pole to the ground. Find the height of the pole, if the angle made by the rope with the ground "
            f"level is 30 degrees (see Fig. 9.11).", f"{num(F(L, 2))} m")


@tpl("CH9_Q004", (30,), (45,))
def _tower(d):
    return (f"The angle of elevation of the top of a tower from a point on the ground, which is {d} m away from the "
            f"foot of the tower, is 30 degrees. Find the height of the tower.", root3(F(d, 3)))


@tpl("CH9_Q005", (60,), (90,))
def _kite(h):
    return (f"A kite is flying at a height of {h} m above the ground. The string attached to the kite is temporarily "
            f"tied to a point on the ground. The inclination of the string with the ground is 60 degrees. Find the "
            f"length of the string, assuming that there is no slack in the string.", root3(F(2 * h, 3)))


@tpl("CH9_Q006", (F(3, 2), 30), (F(8, 5), F(188, 5)))
def _boy(h, H):
    return (f"A {num(h)} m tall boy is standing at some distance from a {num(H)} m tall building. The angle of "
            f"elevation from his eyes to the top of the building increases from 30 degrees to 60 degrees as he walks "
            f"towards the building. Find the distance he walked towards the building.", root3(F(2, 3) * (F(H) - F(h))))


@tpl("CH9_Q007", (20,), (35,))
def _transmission(h):
    return (f"From a point on the ground, the angles of elevation of the bottom and the top of a transmission tower "
            f"fixed at the top of a {h} m high building are 45 degrees and 60 degrees respectively. Find the height "
            f"of the tower.", f"{h}*(sqrt(3) - 1) m")


@tpl("CH9_Q012", (7,), (12,))
def _cable(h):
    return (f"From the top of a {h} m high building, the angle of elevation of the top of a cable tower is 60 degrees "
            f"and the angle of depression of its foot is 45 degrees. Determine the height of the tower.",
            f"{h}*(sqrt(3) + 1) m")


@tpl("CH9_Q013", (75,), (120,))
def _ships(h):
    return (f"As observed from the top of a {h} m high lighthouse from the sea-level, the angles of depression of two "
            f"ships are 30 degrees and 45 degrees. If one ship is exactly behind the other on the same side of the "
            f"lighthouse, find the distance between the two ships.", f"{h}*(sqrt(3) - 1) m")


# ---- Chapter 10
@tpl("CH10_Q004", (24, 25, ("7", "12", "15", "24.5")), (15, 17, ("12", "16", "8", "7.5")))
def _mcq_radius(t, d, opts):
    r = str(isq(d * d - t * t))
    assert opts.count(r) == 1
    o = " ".join(f"({c}) {v} cm" for c, v in zip("ABCD", opts))
    return (f"From a point Q, the length of the tangent to a circle is {t} cm and the distance of Q from the centre is "
            f"{d} cm. The radius of the circle is {o}", "ABCD"[opts.index(r)])


@tpl("CH10_Q005", (110, (60, 70, 80, 90)), (130, (40, 60, 70, 50)))
def _mcq_angle(poq, opts):
    assert opts.count(180 - poq) == 1
    o = " ".join(f"({c}) {v} degrees" for c, v in zip("ABCD", opts))
    return (f"In Fig. 10.11, if TP and TQ are the two tangents to a circle with centre O such that angle POQ = {poq} "
            f"degrees, then angle PTQ is equal to: {o}.", "ABCD"[opts.index(180 - poq)])


@tpl("CH10_Q009", (5, 4), (13, 12))
def _tan_r(d, t):
    return (f"The length of a tangent from a point A at distance {d} cm from the centre of the circle is {t} cm. "
            f"Find the radius of the circle.", f"{isq(d * d - t * t)} cm")


@tpl("CH10_Q010", (5, 3), (13, 5))
def _chord(R, r):
    return (f"Two concentric circles are of radii {R} cm and {r} cm. Find the length of the chord of the larger circle "
            f"which touches the smaller circle.", f"{2 * isq(R * R - r * r)} cm")


# ---- Chapter 11  (pi = 22/7 unless the question states 3.14, as in NCERT)
@tpl("CH11_Q001", (6, 60), (9, 40))
def _sector(r, th):
    return (f"Find the area of a sector of a circle with radius {r} cm if angle of the sector is {th} degrees.",
            f"{fr(F(th, 360) * PI * r * r)} cm^2")


@tpl("CH11_Q002", (22,), (44,))
def _quadrant(c):
    r = F(c) / (2 * PI)
    return (f"Find the area of a quadrant of a circle whose circumference is {c} cm.", f"{fr(PI * r * r / 4)} cm^2")


@tpl("CH11_Q003", (14, 5), (21, 10))
def _minute(r, mins):
    return (f"The length of the minute hand of a clock is {r} cm. Find the area swept by the minute hand in {mins} "
            f"minutes.", f"{fr(F(mins * 6, 360) * PI * r * r)} cm^2")


@tpl("CH11_Q004", (10,), (20,))
def _segment(r):
    pi = F(314, 100)
    return (f"A chord of a circle of radius {r} cm subtends a right angle at the centre. Find the area of the "
            f"corresponding: (i) minor segment; (ii) major sector. (Use pi = 3.14).",
            f"(i) {num(pi * r * r / 4 - F(r * r, 2))} cm^2; (ii) {num(pi * r * r * F(3, 4))} cm^2.")


@tpl("CH11_Q010", (8, 45), (6, 42))
def _umbrella(n, r):
    return (f"An umbrella has {n} ribs which are equally spaced (see Fig. 11.10). Assuming umbrella to be a flat circle "
            f"of radius {r} cm, find the area between the two consecutive ribs of the umbrella.",
            f"{fr(PI * r * r / n)} cm^2.")


# ---- Chapter 12
@tpl("CH12_Q001", (64,), (125,))
def _cubes(v):
    s = round(v ** (1 / 3))
    assert s ** 3 == v
    return (f"2 cubes each of volume {v} cm3 are joined end to end. Find the surface area of the resulting cuboid.",
            f"{10 * s * s} cm^2")


@tpl("CH12_Q002", (14, 13), (7, 10))
def _vessel(d, H):
    return (f"A vessel is in the form of a hollow hemisphere mounted by a hollow cylinder. The diameter of the "
            f"hemisphere is {d} cm and the total height of the vessel is {H} cm. Find the inner surface area of the "
            f"vessel.", f"{fr(PI * d * H)} cm^2")


@tpl("CH12_Q006", (14, 5), (21, 7))
def _capsule(L, d):
    return (f"A medicine capsule is in the shape of a cylinder with two hemispheres stuck to each of its ends (see "
            f"Fig. 12.10). The length of the entire capsule is {L} mm and the diameter of the capsule is {d} mm. Find "
            f"its surface area.", f"{fr(PI * d * L)} mm^2.")


@tpl("CH12_Q009", (10, F(7, 2)), (12, F(7, 2)))
def _article(h, r):
    return (f"A wooden article was made by scooping out a hemisphere from each end of a solid cylinder, as shown in "
            f"Fig. 12.11. If the height of the cylinder is {h} cm, and its base is of radius {num(r)} cm, find the "
            f"total surface area of the article.", f"{fr(2 * PI * r * (h + 2 * r))} cm^2.")


# ---- Chapter 13  (class intervals kept, frequencies changed, same total)
@tpl("CH13_Q002", ((12, 14, 8, 6, 10),), ((8, 12, 14, 10, 6),))
def _wages(f):
    mids = [510, 530, 550, 570, 590]
    assert sum(f) == 50
    m = F(sum(a * b for a, b in zip(f, mids)), 50)
    return ("Consider the following distribution of daily wages of 50 workers of a factory: Daily wages (in Rs.): "
            "500-520, 520-540, 540-560, 560-580, 580-600. Number of workers: " + ", ".join(map(str, f)) +
            ". Find the mean daily wages of the workers of the factory by using an appropriate method.",
            f"Rs. {float(m):.2f}.")


@tpl("CH13_Q004", ((2, 4, 3, 8, 7, 4, 2),), ((3, 4, 5, 7, 6, 3, 2),))
def _heart(f):
    mids = [F(133, 2) + 3 * i for i in range(7)]
    assert sum(f) == 30
    m = sum(a * b for a, b in zip(f, mids)) / 30
    return ("Thirty women were examined in a hospital by a doctor and the number of heartbeats per minute were "
            "recorded and summarised as follows. Find the mean heartbeats per minute for these women, choosing a "
            "suitable method. Number of heartbeats 65 - 68 68 - 71 71 - 74 74 - 77 77 - 80 80 - 83 83 - 86 per minute "
            "Number of women " + " ".join(map(str, f)), num(m))


@tpl("CH13_Q006", ((4, 5, 12, 2, 2),), ((3, 6, 9, 5, 2),))
def _food(f):
    mids = [125, 175, 225, 275, 325]
    assert sum(f) == 25
    m = F(sum(a * b for a, b in zip(f, mids)), 25)
    return ("The table below shows the daily expenditure on food of 25 households in a locality. Daily expenditure "
            "100 - 150 150 - 200 200 - 250 250 - 300 300 - 350 (in Rs. ) Number of " + " ".join(map(str, f)) +
            " households Find the mean daily expenditure on food by a suitable method.", f"Rs. {num(m)}.")


# ---- Chapter 14
@tpl("CH14_Q005", (F(5, 100),), (F(32, 100),))
def _notE(p):
    return f"If P(E) = {float(p):.2f}, what is the probability of 'not E'?", f"{float(1 - p):.2f}."


@tpl("CH14_Q008", (3, 5), (4, 7))
def _balls(r, b):
    return (f"A bag contains {r} red balls and {b} black balls. A ball is drawn at random from the bag. What is the "
            f"probability that the ball drawn is (i) red ? (ii) not red?", f"(i) {fr(F(r, r + b))}; (ii) {fr(F(b, r + b))}.")


@tpl("CH14_Q009", (5, 8, 4), (6, 9, 5))
def _marbles(r, w, g):
    n = r + w + g
    return (f"A box contains {r} red marbles, {w} white marbles and {g} green marbles. One marble is taken out of the "
            f"box at random. What is the probability that the marble taken out will be (i) red ? (ii) white ? "
            f"(iii) not green?", f"(i) {fr(F(r, n))}; (ii) {fr(F(w, n))}; (iii) {fr(F(r + w, n))}.")


@tpl("CH14_Q011", (5, 8), (7, 9))
def _fish(m, f):
    return (f"Gopi buys a fish from a shop for his aquarium. The shopkeeper takes out one fish at random from a tank "
            f"containing {m} male fish and {f} female fish (see Fig. 14.4). What is the probability that the fish "
            f"taken out is a male fish?", f"{fr(F(m, m + f))}.")


# ------------------------------------------------------------------ build + verify
def nq(s):
    return re.sub(r"\s+", " ", s.strip())


def na(s):
    return re.sub(r"\s+", "", s.strip().rstrip(".")).lower()


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
    bench = {r["question_id"].split("MATH_")[1]: r for r in rows}
    out, bad = [], 0

    def key(k):
        c, q = k.split("_Q")
        return int(c[2:]), int(q)

    for qid in sorted(T, key=key):
        fn, orig, new = T[qid]
        b = bench[qid]
        q0, a0 = fn(*orig)
        okq, oka = nq(q0) == nq(b["question"]), na(a0) == na(b["reference_answer"])
        if not (okq and oka):
            bad += 1
            print(f"TEMPLATE MISMATCH {qid}\n  question ok: {okq}\n   built: {q0}\n   bench: {b['question']}"
                  f"\n  answer ok: {oka}\n   built: {a0}\n   bench: {b['reference_answer']}")
            continue
        q1, a1 = fn(*new)
        assert nq(q1) != nq(q0), qid
        out.append({
            "question_id": b["question_id"] + "_P", "base_question_id": b["question_id"],
            "grade": b["grade"], "subject": b["subject"], "chapter": b["chapter"],
            "question": q1, "reference_answer": a1, "question_type": b["question_type"],
            "original_question": b["question"], "original_reference_answer": b["reference_answer"],
            "answer_changed": "yes" if na(a1) != na(a0) else "no",
        })
    if bad:
        sys.exit(f"{bad} template(s) do not reproduce the original. Nothing written.")
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    ch = {}
    for r in out:
        c = r["base_question_id"].split("_")[2]
        ch[c] = ch.get(c, 0) + 1
    print(f"All {len(out)} templates reproduce the original question and verified answer exactly.")
    print(f"Wrote {OUT}: {len(out)} perturbed questions; answer differs from the original in "
          f"{sum(r['answer_changed'] == 'yes' for r in out)}.")
    print("Per chapter:", ", ".join(f"{c}: {n}" for c, n in sorted(ch.items(), key=lambda x: int(x[0][2:]))))


if __name__ == "__main__":
    main()
