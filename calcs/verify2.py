"""Independent check of the workbook results with a stiffness-method truss solver."""
import json, math, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import model as M

res = json.load(open(os.path.join(here, "results2.json")))
worst = {}


def cmp(group, name, hand, other):
    d = abs(hand - other)
    worst[group] = max(worst.get(group, 0), d)
    return d


# 1. vertical truss: every combination, every member (both halves)
half = {"TC": [1, 2, 3, 3, 2, 1], "BC": [1, 2, 3, 4, 4, 3, 2, 1], "DG": [1, 2, 3, 4, 4, 3, 2, 1], "VT": [1, 2, 3, 4, 3, 2, 1]}
for k in ["G", "Q", "U01", "U01W", "U02", "U04", "U06", "LM4"]:
    f, u, reac = M.solve(M.udl(res['w_' + k]))
    for grp, mp in half.items():
        for i, h in enumerate(mp, 1):
            cmp("vertical truss kN", f"{grp}{i}{k}", res[f"N_{grp}-{h:02d}_{k}"], f[f"{grp}-L-{i:02d}"])
    cmp("reaction kN", k, res['w_' + k] * 12 - res['w_' + k] * 1.5, reac[1] - res['w_' + k] * 1.5)


# 2. pattern loading: continuous partial UDL turned into joint loads by numerical integration
def partial(w, x1, x2, n=24000):
    loads = {i: 0.0 for i in range(9)}
    dx = (x2 - x1) / n if x2 > x1 else 0
    for s in range(n if dx else 0):
        x = x1 + (s + 0.5) * dx
        j = min(int(x // 3), 7)
        t = x / 3 - j
        loads[j] += w * dx * (1 - t)
        loads[j + 1] += w * dx * t
    return loads


for k in range(1, 5):
    x0 = res[f"x0_{k}"]
    g = M.udl(res['g1'])
    qa = partial(res[f"qp{k}"], x0, 24)
    fa, _, _ = M.solve({i: 1.35 * g[i] + 1.35 * qa[i] for i in range(9)})
    cmp("pattern kN", f"a{k}", res[f"Na{k}"], fa[f"DG-L-{k:02d}"])
    if k > 1:
        qb = partial(res[f"qn{k}"], 0, x0)
        fb, _, _ = M.solve({i: 1.0 * g[i] + 1.35 * qb[i] for i in range(9)})
        cmp("pattern kN", f"b{k}", res[f"Nb{k}"], fb[f"DG-L-{k:02d}"])


# 3. plan truss
def solve2d(pts, bars, loads, fixed):
    names = list(pts)
    ix = {n: i for i, n in enumerate(names)}
    n = 2 * len(names)
    K = [[0.0] * n for _ in range(n)]
    F = [0.0] * n
    geo = {}
    for mk, (a, b, EA) in bars.items():
        (x1, y1), (x2, y2) = pts[a], pts[b]
        L = math.hypot(x2 - x1, y2 - y1)
        c, s = (x2 - x1) / L, (y2 - y1) / L
        d = [2 * ix[a], 2 * ix[a] + 1, 2 * ix[b], 2 * ix[b] + 1]
        v = [-c, -s, c, s]
        for i in range(4):
            for j in range(4):
                K[d[i]][d[j]] += EA / L * v[i] * v[j]
        geo[mk] = (d, v, EA / L)
    for nm, (fx, fy) in loads.items():
        F[2 * ix[nm]] += fx
        F[2 * ix[nm] + 1] += fy
    fx_ = {2 * ix[nm] + dof for nm, dof in fixed}
    free = [i for i in range(n) if i not in fx_]
    A = [[K[i][j] for j in free] + [F[i]] for i in free]
    N = len(free)
    for c in range(N):
        p = max(range(c, N), key=lambda r: abs(A[r][c]))
        A[c], A[p] = A[p], A[c]
        for r in range(c + 1, N):
            fac = A[r][c] / A[c][c]
            if fac:
                for q in range(c, N + 1):
                    A[r][q] -= fac * A[c][q]
    x = [0.0] * N
    for r in range(N - 1, -1, -1):
        x[r] = (A[r][N] - sum(A[r][q] * x[q] for q in range(r + 1, N))) / A[r][r]
    u = [0.0] * n
    for i, v_ in zip(free, x):
        u[i] = v_
    return {mk: k * sum(v[i] * u[d[i]] for i in range(4)) for mk, (d, v, k) in geo.items()}


pts = {}
for side, y in (("L", 1.7), ("R", -1.7)):
    for i in range(9):
        pts[f"{side}{i}"] = (3.0 * i, y)
bars = {}
for side in "LR":
    for i in range(8):
        bars[f"BC{side}{i+1}"] = (f"{side}{i}", f"{side}{i+1}", 210000 * 44.75 / 10)
for i in range(9):
    bars[f"CG{i}"] = (f"R{i}", f"L{i}", 210000 * 45.9 / 10)
for k, (a, b) in enumerate([("L0", "R1"), ("R1", "L2"), ("L2", "R3"), ("R3", "L4"), ("L4", "R5"), ("R5", "L6"), ("L6", "R7"), ("R7", "L8")], 1):
    bars[f"LB{k}"] = (a, b, 210000 * 16.73 / 10)
w = res['wh'] if 'wh' in res else res['Fy'] / 24
loads = {}
for i in range(9):
    Fj = w * 3 * (0.5 if i in (0, 8) else 1)
    loads[f"R{i}"] = (0, 0.6 * Fj)
    loads[f"L{i}"] = (0, 0.4 * Fj)
supports = [("L0", 0), ("L0", 1), ("L8", 1)]
fp = solve2d(pts, bars, loads, supports)
Hloads = {}
for i in range(9):
    f_ = 0.5 / 8 * (0.5 if i in (0, 8) else 1)
    Hloads[f"L{i}"] = (f_, 0)
    Hloads[f"R{i}"] = (f_, 0)
fx = solve2d(pts, bars, Hloads, supports)
for i in range(1, 9):
    for hk, sk in (("PL", "BCL"), ("PW", "BCR"), ("PD", "LB")):
        cmp("plan wind kN", f"{hk}{i}", res[f"{hk}{i}"], fp[f"{sk}{i}"])
    for hk, sk in (("kL", "BCL"), ("kR", "BCR"), ("kD", "LB")):
        cmp("plan longitudinal, per H", f"{hk}{i}", res[f"{hk}{i}"], fx[f"{sk}{i}"])
    print(f"panel {i}: per-H left {res[f'kL{i}']:.4f}/{fx[f'BCL{i}']:.4f} right {res[f'kR{i}']:.4f}/{fx[f'BCR{i}']:.4f} diag {res[f'kD{i}']:.4f}/{fx[f'LB{i}']:.4f}")

# full envelope from the two solvers
best, low, lb = -1e9, 1e9, 0
combos = {"U01": (0, 1.35), "U01W": (0.45, 1.35), "U02": (1.5, 0.54), "U04": (0.45, 0)}
Htot = 2 * res['Qflk']
for k, (gw, gq) in combos.items():
    vf, _, _ = M.solve(M.udl(res['w_' + k]))
    for i in range(1, 9):
        for side, truss_dir in (("L", 1), ("R", -1)):
            n = vf[f"BC-L-{i:02d}"] + truss_dir * gw * fp[f"BC{side}{i}"] + gq * Htot * abs(fx[f"BC{side}{i}"])
            best = max(best, n)
HW = 1.5 * 0.5 * res['Fy']
v2, _, _ = M.solve(M.udl(res['w_U02']))
v6, _, _ = M.solve(M.udl(res['w_U06']))
for i in range(1, 9):
    best = max(best, v2[f"BC-L-{i:02d}"] + abs(fx[f"BCL{i}"]) * (HW + 0.54 * Htot))
    low = min(low, v6[f"BC-L-{i:02d}"] - abs(fx[f"BCL{i}"]) * HW,
              v6[f"BC-L-{i:02d}"] - 1.5 * fp[f"BCL{i}"], v6[f"BC-L-{i:02d}"] + 1.5 * fp[f"BCR{i}"])
cmp("envelope: bottom chord", "max", res['N_BC'], best)
cmp("envelope: bottom chord", "min", res['BCWmin'], low)
lb = 1.5 * max(abs(fp[f"LB{i}"]) for i in range(1, 9)) + 0.54 * Htot * abs(fx["LB1"])
cmp("envelope: bracing", "max", res['N_LB'], lb)
print("envelope solver", round(best, 2), round(low, 2), round(lb, 2))

# 4. deflection
for k in ("G", "Q"):
    _, u, _ = M.solve(M.udl(res['w_' + k]))
    cmp("deflection mm", k, res['d' + k], -u[9] * 1000)

for g, d in worst.items():
    print(f"{g:22s} largest difference {d:.4f}")
