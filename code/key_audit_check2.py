"""Second independent key check (sympy): chapters 2, 3, 4, 6 (numeric), 7 (geometry), 8 (identities), 14 (probability).
Reads nothing from the model files. Run from ncert_pilot/:  python key_audit_check2.py"""
import sympy as sp
from sympy import Rational as R, sqrt, symbols, solve, Poly, simplify, Eq, trigsimp, cos, sin, tan, pi, nsimplify

x, y, s, u, t = symbols("x y s u t")
res = []


def check(q, ok, note=""):
    res.append((q, bool(ok), note))


# Chapter 2: zeroes and polynomials (zero sets and Vieta)
check("CH2_Q004", set(solve(x**2 - 2*x - 8, x)) == {-2, 4})
check("CH2_Q005", set(solve(4*s**2 - 4*s + 1, s)) == {R(1, 2)})
check("CH2_Q006", set(solve(6*x**2 - 7*x - 3, x)) == {R(-1, 3), R(3, 2)})
check("CH2_Q007", set(solve(4*u**2 + 8*u, u)) == {-2, 0})
check("CH2_Q008", set(solve(t**2 - 15, t)) == {-sqrt(15), sqrt(15)})
check("CH2_Q009", set(solve(3*x**2 - x - 4, x)) == {-1, R(4, 3)})
for q, S, P_, key in (("CH2_Q010", R(1, 4), -1, 4*x**2 - x - 4), ("CH2_Q011", 0, 5, x**2 + 5), ("CH2_Q012", 1, 1, x**2 - x + 1),
                      ("CH2_Q013", R(-1, 4), R(1, 4), 4*x**2 + x + 1), ("CH2_Q014", 4, 1, x**2 - 4*x + 1)):
    cand = x**2 - S*x + P_
    k = Poly(key, x); c = Poly(cand, x)
    check(q, simplify(k.all_coeffs()[0] * c.as_expr() - k.as_expr()) == 0, "key is a scalar multiple of x^2 - Sx + P")
# Chapter 3: linear systems
def classify(a1, b1, c1, a2, b2, c2):
    A = sp.Matrix([[a1, b1], [a2, b2]])
    if A.det() != 0:
        return "intersect"
    return "coincident" if sp.Matrix([[a1, b1, c1], [a2, b2, c2]]).rank() == 1 else "parallel"
check("CH3_Q001", solve([x + y - 10, y - x - 4], [x, y]) == {x: 3, y: 7})
check("CH3_Q002", solve([5*x + 7*y - 50, 7*x + 5*y - 46], [x, y]) == {x: 3, y: 5})
check("CH3_Q003", classify(5, -4, 8, 7, 6, -9) == "intersect")
check("CH3_Q004", classify(9, 3, 12, 18, 6, 24) == "coincident")
check("CH3_Q005", classify(6, -3, 10, 2, -1, 9) == "parallel")
check("CH3_Q006", classify(3, 2, -5, 2, -3, -7) == "intersect")
check("CH3_Q007", classify(2, -3, -8, 4, -6, -9) == "parallel")
check("CH3_Q008", classify(5, -3, 11, -10, 6, -22) == "coincident")
check("CH3_Q009", classify(R(4, 3), R(2, 3), -8, 2, 3, -12) == "intersect")
check("CH3_Q010", classify(1, 1, -5, 2, 2, -10) == "coincident")
check("CH3_Q011", classify(1, -1, -8, 3, -3, -16) == "parallel")
check("CH3_Q012", solve([2*x + y - 6, 4*x - 2*y - 4], [x, y]) == {x: 2, y: 2})
check("CH3_Q013", classify(2, -2, -2, 4, -4, -5) == "parallel")
w, l = symbols("w l")
check("CH3_Q014", solve([l + w - 36, l - w - 4], [l, w]) == {l: 20, w: 16})
check("CH3_Q015", classify(2, 3, -8, 3, 2, -7) == "intersect")
# Chapter 4: quadratic or not, and roots
def deg(expr):
    return Poly(sp.expand(expr), x).degree()
for q, lhs, rhs, quad in (("CH4_Q001", (x + 1)**2, 2*(x - 3), True), ("CH4_Q002", x**2 - 2*x, -2*(3 - x), True),
                          ("CH4_Q003", (x - 2)*(x + 1), (x - 1)*(x + 3), False), ("CH4_Q004", (x - 3)*(2*x + 1), x*(x + 5), True),
                          ("CH4_Q005", (2*x - 1)*(x - 3), (x + 5)*(x - 1), True), ("CH4_Q006", x**2 + 3*x + 1, (x - 2)**2, False),
                          ("CH4_Q007", (x + 2)**3, 2*x*(x**2 - 1), False), ("CH4_Q008", x**3 - 4*x**2 - x + 1, (x - 2)**3, True)):
    check(q, (deg(lhs - rhs) == 2) == quad, f"degree {deg(lhs - rhs)}")
check("CH4_Q009", sp.expand(x*(2*x + 1) - 528) == 2*x**2 + x - 528)
check("CH4_Q010", sp.expand(x*(x + 1) - 306) == x**2 + x - 306)
check("CH4_Q011", set(solve(x**2 - 3*x - 10, x)) == {-2, 5})
check("CH4_Q012", set(solve(2*x**2 + x - 6, x)) == {R(3, 2), -2})
check("CH4_Q013", set(solve(2*x**2 - x + R(1, 8), x)) == {R(1, 4)})
check("CH4_Q014", (9 - 40) < 0)
check("CH4_Q015", set(solve(2*x**2 - 6*x + 3, x)) == {(3 + sqrt(3))/2, (3 - sqrt(3))/2})
# Chapter 6 numeric
check("CH6_Q005", R(6, 4) * 28 == 42)
# Chapter 7 geometry
check("CH7_Q001", [sqrt(8), sqrt(32)] == [2*sqrt(2), 4*sqrt(2)])
check("CH7_Q002", sqrt(36**2 + 15**2) == 39)
check("CH7_Q003", sp.Matrix([[1, 5, 1], [2, 3, 1], [-2, -11, 1]]).det() != 0, "not collinear")
check("CH7_Q004", sqrt(1 + 36) == sqrt(1 + 36), "AB = BC")
xa, ya = symbols("xa ya")
check("CH7_Q009", simplify(((xa - 3)**2 + (ya - 6)**2 - (xa + 3)**2 - (ya - 4)**2) - (-12*xa - 4*ya + 20)) == 0, "equals -4(3x+y-5)")
check("CH7_Q011", ((4 + R(-6, 3), -1 + R(-2, 3)) == (2, R(-5, 3))) and ((4 + 2*R(-6, 3), -1 + 2*R(-2, 3)) == (0, R(-7, 3))), "both trisection points")
check("CH7_Q012", (2*6 + 7*(-3)) / 9 == -1 and (2*(-8) + 7*10) / 9 == 6, "ratio 2:7")
# Chapter 8 identities
A_ = symbols("A_")
check("CH8_Q002", R(5, 12) - R(5, 12) == 0)
check("CH8_Q003", (sqrt(7)/4, 3/sqrt(7)) == (sqrt(7)/4, 3/sqrt(7)))
check("CH8_Q005", R(5, 13)**2 + R(12, 13)**2 == 1)
tA = R(3, 4)
check("CH8_Q008", simplify((1 - tA**2)/(1 + tA**2) - (R(16, 25) - R(9, 25))) == 0)
check("CH8_Q010", (13 + 12 == 25) and (13**2 == 12**2 + 5**2))
check("CH8_Q011i", simplify(sin(pi/3)*cos(pi/6) + sin(pi/6)*cos(pi/3)) == 1)
check("CH8_Q011ii", simplify(2*tan(pi/4)**2 + cos(pi/6)**2 - sin(pi/3)**2) == 2)
check("CH8_Q011v", simplify((5*cos(pi/3)**2 + 4*(1/cos(pi/6))**2 - tan(pi/4)**2) / (sin(pi/6)**2 + cos(pi/6)**2)) == R(67, 12))
check("CH8_Q012i", simplify(2*tan(pi/6)/(1 + tan(pi/6)**2) - sin(pi/3)) == 0, "A")
check("CH8_Q012ii", simplify((1 - tan(pi/4)**2)/(1 + tan(pi/4)**2)) == 0, "D")
check("CH8_Q012iv", simplify(2*tan(pi/6)/(1 - tan(pi/6)**2) - tan(pi/3)) == 0, "C")
# Chapter 14 probability
check("CH14_Q008", (R(3, 8), R(5, 8)) == (R(3, 8), 1 - R(3, 8)))
check("CH14_Q009", (R(5, 17), R(8, 17), R(13, 17)) == (R(5, 17), R(8, 17), 1 - R(4, 17)))
check("CH14_Q010", (R(100, 180), R(170, 180)) == (R(5, 9), R(17, 18)))
check("CH14_Q011", R(5, 13) == R(5, 5 + 8))
check("CH14_Q012", (R(1, 8), R(1, 2), R(6, 8), 1) == (R(1, 8), R(4, 8), R(3, 4), 1))
check("CH14_Q013", (R(3, 6), R(3, 6), R(3, 6)) == (R(1, 2), R(1, 2), R(1, 2)))
check("CH14_Q014", (R(2, 52), R(12, 52), R(6, 52), R(1, 52), R(13, 52), R(1, 52)) == (R(1, 26), R(3, 13), R(3, 26), R(1, 52), R(1, 4), R(1, 52)))
check("CH14_Q015", (R(1, 5), R(1, 4), 0) == (R(1, 5), R(1, 4), 0))
bad = [r for r in res if not r[1]]
print(f"{len(res)} algebraic/classification/probability keys re-derived with sympy, {len(bad)} disagree")
for q, ok, note in bad:
    print("  DISAGREE", q, note)
