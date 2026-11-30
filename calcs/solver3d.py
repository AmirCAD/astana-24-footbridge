"""Independent 3D linear static frame solver for model M2 (stdlib only). Units kN, m."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M

E = 210000e3   # kN/m2
G = 81000e3
ALPHA = 12e-6


def shs_J(b, t):
    """Torsion constant of a hot-finished SHS (EN 10210-2 formula), cm4."""
    ro, ri = 1.5 * t, 1.0 * t
    rm = (ro + ri) / 2
    h = 4 * (b - t) - 2 * rm * (4 - math.pi)
    Ah = (b - t) ** 2 - rm ** 2 * (4 - math.pi)
    K = 2 * Ah * t / h
    return (t ** 3 * h / 3 + 2 * K * Ah) / 1e4


J_CM4 = {k: shs_J(s['b'], s['t']) for k, s in M.SEC.items() if k not in ('CG', 'ST')}
J_CM4.update({'CG': 15.94, 'ST': 3.60})

XYZ = {n[0]: tuple(c / 1000 for c in n[3:6]) for n in M.NODES}
NODE_IDS = [n[0] for n in M.NODES]
BY_MARK = {m[1]: m for m in M.MEMBERS}


def releases(m):
    """Released local DOF (0..11). Local x along bar; vertical bar: local y = global Y."""
    mk = m[1]
    if mk.startswith(('DG', 'ST', 'LB')):
        return [4, 5, 10, 11]
    if mk.startswith('VT'):
        return [4, 10, 11]
    return []


def axes(p, q):
    d = [q[i] - p[i] for i in range(3)]
    L = math.sqrt(sum(c * c for c in d))
    x = [c / L for c in d]
    if abs(x[2]) > 0.999999:
        y = [0.0, 1.0, 0.0]
    else:
        z0 = [-x[2] * x[0], -x[2] * x[1], 1 - x[2] * x[2]]
        n = math.sqrt(sum(c * c for c in z0))
        z0 = [c / n for c in z0]
        y = [z0[1] * x[2] - z0[2] * x[1], z0[2] * x[0] - z0[0] * x[2], z0[0] * x[1] - z0[1] * x[0]]
    z = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]
    return L, [x, y, z]


def k_local(sec, L):
    s = M.SEC[sec]
    A = s['A'] * 1e-4
    Iy, Iz, J = s['Iy'] * 1e-8, s['Iz'] * 1e-8, J_CM4[sec] * 1e-8
    k = [[0.0] * 12 for _ in range(12)]

    def put(idx, mat):
        for a, i in enumerate(idx):
            for b, j in enumerate(idx):
                k[i][j] += mat[a][b]

    put([0, 6], [[E * A / L, -E * A / L], [-E * A / L, E * A / L]])
    put([3, 9], [[G * J / L, -G * J / L], [-G * J / L, G * J / L]])
    for idx, I, sg in (([1, 5, 7, 11], Iz, 1), ([2, 4, 8, 10], Iy, -1)):
        a, b, c, d = 12 * E * I / L ** 3, sg * 6 * E * I / L ** 2, 4 * E * I / L, 2 * E * I / L
        put(idx, [[a, b, -a, b], [b, c, -b, d], [-a, -b, a, -b], [b, d, -b, c]])
    return k


def gauss(A, B):
    """Solve A X = B for small dense systems; B is a list of columns."""
    n = len(A)
    M_ = [A[i][:] + [col[i] for col in B] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M_[r][c]))
        M_[c], M_[p] = M_[p], M_[c]
        for r in range(n):
            if r != c and M_[r][c]:
                f = M_[r][c] / M_[c][c]
                M_[r] = [u - f * v for u, v in zip(M_[r], M_[c])]
    return [[M_[i][n + j] / M_[i][i] for i in range(n)] for j in range(len(B))]


class Element:
    def __init__(self, m, rel):
        self.m, self.mark, self.sec = m, m[1], m[3]
        self.i, self.j = m[4], m[5]
        self.L, self.R = axes(XYZ[self.i], XYZ[self.j])
        self.k = k_local(self.sec, self.L)
        self.rel = rel
        self.keep = [d for d in range(12) if d not in rel]
        # condensation matrix: u_r = Krr^-1 (f_r - Kra u_a)
        if rel:
            Krr = [[self.k[a][b] for b in rel] for a in rel]
            I = [[1.0 if a == b else 0.0 for a in range(len(rel))] for b in range(len(rel))]
            self.Hinv = gauss(Krr, I)  # columns of inverse (symmetric)
        self.kc = [[0.0] * 12 for _ in range(12)]
        for a in self.keep:
            for b in self.keep:
                v = self.k[a][b]
                if rel:
                    v -= sum(self.k[a][r] * self.Hinv[p][q] * self.k[s][b]
                             for p, r in enumerate(rel) for q, s in enumerate(rel))
                self.kc[a][b] = v

    def T(self):
        T = [[0.0] * 12 for _ in range(12)]
        for blk in range(4):
            for a in range(3):
                for b in range(3):
                    T[3 * blk + a][3 * blk + b] = self.R[a][b]
        return T

    def feq(self, q, dT):
        """Equivalent nodal loads (local) for uniform load q (local, kN/m) and temperature rise dT."""
        L = self.L
        qx, qy, qz = q
        f = [qx * L / 2, qy * L / 2, qz * L / 2, 0, -qz * L * L / 12, qy * L * L / 12,
             qx * L / 2, qy * L / 2, qz * L / 2, 0, qz * L * L / 12, -qy * L * L / 12]
        N0 = E * M.SEC[self.sec]['A'] * 1e-4 * ALPHA * dT
        f[0] -= N0
        f[6] += N0
        return f

    def condense_f(self, f):
        if not self.rel:
            return f[:]
        out = [0.0] * 12
        for a in self.keep:
            out[a] = f[a] - sum(self.k[a][r] * self.Hinv[p][q] * f[s]
                                for p, r in enumerate(self.rel) for q, s in enumerate(self.rel))
        return out


class Model:
    def __init__(self, members, supports, rel_fn=releases, extra_fixed=()):
        self.el = [Element(m, rel_fn(m)) for m in members]
        used = sorted({e.i for e in self.el} | {e.j for e in self.el})
        self.nodes = used
        self.ix = {n: 6 * k for k, n in enumerate(used)}
        self.ndof = 6 * len(used)
        self.fixed = sorted({self.ix[n] + d for n, ds in supports.items() for d in ds} |
                            {self.ix[n] + d for n, d in extra_fixed})
        fx = set(self.fixed)
        self.free = [d for d in range(self.ndof) if d not in fx]
        K = [dict() for _ in range(self.ndof)]
        for e in self.el:
            T = e.T()
            tk = [[sum(e.kc[a][c] * T[c][b] for c in range(12)) for b in range(12)] for a in range(12)]
            kg = [[sum(T[c][a] * tk[c][b] for c in range(12)) for b in range(12)] for a in range(12)]
            e.dofs = [self.ix[e.i] + d for d in range(6)] + [self.ix[e.j] + d for d in range(6)]
            for a, da in enumerate(e.dofs):
                for b, db in enumerate(e.dofs):
                    if kg[a][b]:
                        K[da][db] = K[da].get(db, 0.0) + kg[a][b]
        self.K = K
        self._factor()

    def _factor(self):
        """Sparse LDL^T on the free DOF."""
        pos = {d: k for k, d in enumerate(self.free)}
        n = len(self.free)
        rows = [dict() for _ in range(n)]
        for d in self.free:
            for c, v in self.K[d].items():
                if c in pos and pos[c] >= pos[d]:
                    rows[pos[d]][pos[c]] = v
        diag0 = [rows[i].get(i, 0.0) for i in range(n)]
        self.minpivot = 1e30
        for i in range(n):
            piv = rows[i].get(i, 0.0)
            ratio = piv / diag0[i] if diag0[i] > 0 else 0.0
            if ratio < 1e-9:
                d = self.free[i]
                raise ValueError(f"Mechanism: node {self.nodes[d // 6]} dof {d % 6} pivot ratio {ratio:.2e}")
            self.minpivot = min(self.minpivot, ratio)
            items = sorted((c, v) for c, v in rows[i].items() if c > i and v != 0.0)
            for a, (c, v) in enumerate(items):
                f = v / piv
                rc = rows[c]
                for c2, v2 in items[a:]:
                    rc[c2] = rc.get(c2, 0.0) - f * v2
        self.rows = rows

    def _solve_free(self, b):
        n = len(self.free)
        y = b[:]
        for i in range(n):
            piv = self.rows[i][i]
            for c, v in self.rows[i].items():
                if c > i:
                    y[c] -= v / piv * y[i]
        x = [0.0] * n
        for i in range(n - 1, -1, -1):
            s = y[i]
            for c, v in self.rows[i].items():
                if c > i:
                    s -= v * x[c]
            x[i] = s / self.rows[i][i]
        return x

    def solve(self, udl=None, nodal=None, dT=0.0):
        """udl: {mark: (wx, wy, wz)} global kN/m. nodal: {node: (Fx,Fy,Fz,Mx,My,Mz)}."""
        udl, nodal = udl or {}, nodal or {}
        F = [0.0] * self.ndof
        data = []
        for e in self.el:
            wg = udl.get(e.mark, (0.0, 0.0, 0.0))
            q = [sum(e.R[a][b] * wg[b] for b in range(3)) for a in range(3)]
            f = e.feq(q, dT)
            fc = e.condense_f(f)
            T = e.T()
            fg = [sum(T[c][a] * fc[c] for c in range(12)) for a in range(12)]
            for a, d in enumerate(e.dofs):
                F[d] += fg[a]
            data.append((q, f, T))
        for n, v in nodal.items():
            for d in range(6):
                F[self.ix[n] + d] += v[d]
        x = self._solve_free([F[d] for d in self.free])
        u = [0.0] * self.ndof
        for d, v in zip(self.free, x):
            u[d] = v
        reac = {d: sum(v * u[c] for c, v in self.K[d].items()) - F[d] for d in self.fixed}
        res_max = max(abs(sum(v * u[c] for c, v in self.K[d].items()) - F[d]) for d in self.free)
        ends = {}
        for e, (q, f, T) in zip(self.el, data):
            ul = [sum(T[a][b] * u[e.dofs[b]] for b in range(12)) for a in range(12)]
            if e.rel:
                rhs = [f[r] - sum(e.k[r][a] * ul[a] for a in e.keep) for r in e.rel]
                for p, r in enumerate(e.rel):
                    ul[r] = sum(e.Hinv[p][s] * rhs[s] for s in range(len(e.rel)))
            F_end = [sum(e.k[a][b] * ul[b] for b in range(12)) - f[a] for a in range(12)]
            ends[e.mark] = F_end + list(q)
        disp = {n: u[self.ix[n]:self.ix[n] + 6] for n in self.nodes}
        R = {(self.nodes[d // 6], d % 6): v for d, v in reac.items()}
        return dict(u=disp, R=R, ends=ends, residual=res_max)


def combine(parts):
    """parts: list of (factor, result)."""
    first = parts[0][1]
    u = {n: [sum(f * r['u'][n][d] for f, r in parts) for d in range(6)] for n in first['u']}
    R = {k: sum(f * r['R'][k] for f, r in parts) for k in first['R']}
    ends = {mk: [sum(f * r['ends'][mk][d] for f, r in parts) for d in range(15)] for mk in first['ends']}
    return dict(u=u, R=R, ends=ends)


def forces(res, mark, L, npts=25):
    """Axial force (tension +) range and max moments about local y and z, torsion."""
    F = res['ends'][mark]
    qx, qy, qz = F[12:15]
    N, My, Mz = [], [], []
    for k in range(npts):
        x = L * k / (npts - 1)
        N.append(-F[0] - qx * x)
        My.append(-(F[4] + x * F[2] + qz * x * x / 2))
        Mz.append(-(F[5] - x * F[1] - qy * x * x / 2))
    return dict(Nmin=min(N), Nmax=max(N), N=max(N, key=abs), My=max(My, key=abs), Mz=max(Mz, key=abs),
                T=F[3], Myi=My[0], Myj=My[-1], Mzi=Mz[0], Mzj=Mz[-1])


# ------------------------------------------------------------ model M2
SUPPORTS = {101: [0, 1, 2], 201: [2], 109: [1, 2], 209: [2]}


def m2():
    return Model(M.MEMBERS, SUPPORTS)


def marks(prefix):
    return [m[1] for m in M.MEMBERS if m[1].startswith(prefix)]


# ---------------- load cases ----------------
P = M.P
SW_FACTOR = 1.10
GSA = P['ts'] * P['gc'] + P['surf']
W2_OUT = round(GSA * 1.0 + P['par'] + P['serv'] + P['misc'] / 3, 3)
W2_MID = round(GSA * 1.2 + P['misc'] / 3, 3)
W3_OUT, W3_MID = round(M.qfk * 0.9, 3), round(M.qfk * 1.2, 3)
W5 = round(M.Qh / P['L'] / 3, 3)
AT, CT, SH = M.area_truss, M.CF_T, M.SHIELD
WY = dict(
    wt=round(0.45 * M.qp * AT * CT / 18, 3),
    wb=round((0.55 * M.qp * AT * CT + M.qp * (M.area_deck * M.CF_D + M.area_par * CT)) / 24, 3),
    lt=round(0.45 * M.qp * AT * CT * SH / 18, 3),
    lb=round((0.55 * M.qp * AT * CT * SH + M.qp * M.area_par * CT * SH) / 24, 3))
# overturning moment about the bottom chord axis, as used in Stage 2
MW_HAND = M.qp * (AT * CT * 1.2 + AT * CT * SH * 1.2 + M.area_deck * M.CF_D * 0.1 +
                  M.area_par * CT * 0.875 + M.area_par * CT * SH * 0.875)
MW_APPLIED = (WY['wt'] + WY['lt']) * 18 * P['h']
W_COUPLE = round((MW_HAND - MW_APPLIED) / P['B'] / P['L'], 3)
WX = round(M.Fwx / 48, 3)
BOV = P['B'] + 0.18
FZ_L = M.Fwz / P['L']
WZ_NEAR = round(FZ_L * (BOV / 4) / 1.2, 3)       # outer stringer on the eccentric side
WZ_MID = round(FZ_L - FZ_L * (BOV / 4) / 1.2, 3)
S_OUT, S_MID = round(M.snow * 1.0, 3), round(M.snow * 1.2, 3)


def deck(outer, mid, axis=2, sign=-1):
    d = {}
    for k, w in ((1, outer), (2, mid), (3, outer)):
        for mk in marks(f"ST{k}-"):
            v = [0.0, 0.0, 0.0]
            v[axis] = sign * w
            d[mk] = tuple(v)
    return d


def selfweight():
    return {m[1]: (0.0, 0.0, -SW_FACTOR * M.SEC[m[3]]['mass'] * 9.81 / 1000) for m in M.MEMBERS}


def wind_y(direction):
    """direction +1: wind blows toward +Y (left truss is leeward)."""
    wside, lside = ("R", "L") if direction > 0 else ("L", "R")
    d = {}
    for mk in marks(f"TC-{wside}"):
        d[mk] = (0.0, direction * WY['wt'], 0.0)
    for mk in marks(f"TC-{lside}"):
        d[mk] = (0.0, direction * WY['lt'], 0.0)
    for mk in marks(f"BC-{wside}"):
        d[mk] = (0.0, direction * WY['wb'], +W_COUPLE)
    for mk in marks(f"BC-{lside}"):
        d[mk] = (0.0, direction * WY['lb'], -W_COUPLE)
    return d


def wind_z(down, direction):
    """Vertical wind. Down: eccentric toward leeward side. Up: eccentric toward windward side."""
    side = direction if down else -direction   # +1 = toward +Y
    near, far = ("ST1-", "ST3-") if side > 0 else ("ST3-", "ST1-")
    sg = -1 if down else 1
    d = {mk: (0.0, 0.0, sg * WZ_NEAR) for mk in marks(near)}
    d.update({mk: (0.0, 0.0, sg * WZ_MID) for mk in marks("ST2-")})
    d.update({mk: (0.0, 0.0, 0.0) for mk in marks(far)})
    return d


def wind_x(direction=1):
    return {mk: (direction * WX, 0.0, 0.0) for mk in marks("BC-")}


CASES = [
    ("LC01", "Steel self-weight x 1.10", lambda: dict(udl=selfweight())),
    ("LC02", "Superimposed dead", lambda: dict(udl=deck(W2_OUT, W2_MID))),
    ("LC03", "Pedestrian uniform, full deck", lambda: dict(udl=deck(W3_OUT, W3_MID))),
    ("LC05", "Pedestrian longitudinal +X", lambda: dict(udl=deck(W5, W5, 0, 1))),
    ("LC6AP", "Wind toward +Y", lambda: dict(udl=wind_y(1))),
    ("LC6AM", "Wind toward -Y", lambda: dict(udl=wind_y(-1))),
    ("LC6B", "Wind along +X", lambda: dict(udl=wind_x())),
    ("LC6DP", "Vertical wind down, with +Y wind", lambda: dict(udl=wind_z(True, 1))),
    ("LC6DM", "Vertical wind down, with -Y wind", lambda: dict(udl=wind_z(True, -1))),
    ("LC6UP", "Vertical wind up, with +Y wind", lambda: dict(udl=wind_z(False, 1))),
    ("LC07", "Snow", lambda: dict(udl=deck(S_OUT, S_MID))),
    ("LC8P", "Temperature rise", lambda: dict(dT=round(M.dT_exp, 1))),
    ("LC8M", "Temperature fall", lambda: dict(dT=-round(M.dT_con, 1))),
    ("T1", "U-frame test: 1 kN outward at nodes 124 and 224", lambda: dict(nodal={124: (0, 1, 0, 0, 0, 0), 224: (0, -1, 0, 0, 0, 0)})),
]

G135 = [("LC01", 1.35), ("LC02", 1.35)]
COMBOS = [
    ("ULS-01", "gr1 leading", G135 + [("LC03", 1.35), ("LC05", 1.35)]),
    ("ULS-01W", "gr1 leading + wind +Y", G135 + [("LC03", 1.35), ("LC05", 1.35), ("LC6AP", 0.45), ("LC6DP", 0.45)]),
    ("ULS-02P", "Wind +Y leading", G135 + [("LC03", 0.54), ("LC05", 0.54), ("LC6AP", 1.5), ("LC6DP", 1.5)]),
    ("ULS-02M", "Wind -Y leading", G135 + [("LC03", 0.54), ("LC05", 0.54), ("LC6AM", 1.5), ("LC6DM", 1.5)]),
    ("ULS-02X", "Wind along the bridge leading", G135 + [("LC03", 0.54), ("LC05", 0.54), ("LC6B", 1.5)]),
    ("ULS-04", "Snow leading + wind +Y", G135 + [("LC07", 1.5), ("LC6AP", 0.45), ("LC6DP", 0.45)]),
    ("ULS-06", "Uplift, wind +Y", [("LC01", 1.0), ("LC02", 1.0), ("LC6AP", 1.5), ("LC6UP", 1.5)]),
    ("PERM", "Permanent, characteristic", [("LC01", 1.0), ("LC02", 1.0)]),
]


def run():
    mdl = m2()
    res = {}
    for key, name, fn in CASES:
        res[key] = mdl.solve(**fn())
    for key, name, parts in COMBOS:
        res[key] = combine([(f, res[c]) for c, f in parts])
    return mdl, res


def case_total(fn):
    """Total applied force and moment about origin for a load definition."""
    kw = fn()
    tot = [0.0] * 6
    for m in M.MEMBERS:
        w = kw.get('udl', {}).get(m[1])
        if not w:
            continue
        p, q = XYZ[m[4]], XYZ[m[5]]
        L = math.dist(p, q)
        F = [c * L for c in w]
        c = [(p[i] + q[i]) / 2 for i in range(3)]
        mom = [c[1] * F[2] - c[2] * F[1], c[2] * F[0] - c[0] * F[2], c[0] * F[1] - c[1] * F[0]]
        for i in range(3):
            tot[i] += F[i]
            tot[3 + i] += mom[i]
    for n, v in kw.get('nodal', {}).items():
        c = XYZ[n]
        F = v[:3]
        mom = [c[1] * F[2] - c[2] * F[1], c[2] * F[0] - c[0] * F[2], c[0] * F[1] - c[1] * F[0]]
        for i in range(3):
            tot[i] += F[i]
            tot[3 + i] += mom[i] + v[3 + i]
    return tot


# ---------------- checks ----------------
def check_m1():
    """3D solver reproduces the 2D pin-jointed M1 forces."""
    mem = [m for m in M.MEMBERS if m[1].split('-')[0] in ('BC', 'TC', 'DG', 'VT') and m[1].split('-')[1] == 'L']
    nodes = {m[4] for m in mem} | {m[5] for m in mem}
    extra = [(n, d) for n in nodes for d in (1, 3, 4, 5)]
    mdl = Model(mem, {101: [0, 2], 109: [2]}, rel_fn=lambda m: [4, 5, 10, 11], extra_fixed=extra)
    out = {}
    for name, w in (("G", M.g_tot / 2), ("Q", M.q_deck / 2)):
        loads = M.udl(w)
        f2, u2, r2 = M.solve(loads)
        r = mdl.solve(nodal={101 + i: (0, 0, -v, 0, 0, 0) for i, v in loads.items()})
        dmax = max(abs(-r['ends'][m[1]][0] - f2[m[1]]) for m in mem)
        out[name] = dict(dN=dmax, d4=-r['u'][105][2] * 1000, R=r['R'][(101, 2)])
    return out


def topchord_buckling(N_seg, k_spring, sub=4):
    """Top chord as a beam in the horizontal plane on springs at T1..T7; returns the critical load factor.
    N_seg: compression (kN, positive) in segments TC-01..06."""
    EI = E * M.SEC['TC']['Iz'] * 1e-8
    ne = 6 * sub
    le = 3.0 / sub
    n = 2 * (ne + 1)
    K = [[0.0] * n for _ in range(n)]
    Kg = [[0.0] * n for _ in range(n)]
    for e in range(ne):
        N = N_seg[e // sub]
        L = le
        k = [[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L], [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]]
        g = [[36, 3 * L, -36, 3 * L], [3 * L, 4 * L * L, -3 * L, -L * L], [-36, -3 * L, 36, -3 * L], [3 * L, -L * L, -3 * L, 4 * L * L]]
        for a in range(4):
            for b in range(4):
                K[2 * e + a][2 * e + b] += EI / L ** 3 * k[a][b]
                Kg[2 * e + a][2 * e + b] += N / (30 * L) * g[a][b]
    for j in range(7):
        K[2 * j * sub][2 * j * sub] += k_spring
    # inverse iteration for the largest mu in Kg x = mu K x ; factor = 1/mu
    x = [math.sin(0.7 * i + 0.3) for i in range(n)]
    lam = 0.0
    inv_cols = None
    Ch = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = K[i][j] - sum(Ch[i][p] * Ch[j][p] for p in range(j))
            Ch[i][j] = math.sqrt(s) if i == j else s / Ch[j][j]
    for it in range(600):
        b = [sum(Kg[i][j] * x[j] for j in range(n)) for i in range(n)]
        y = [0.0] * n
        for i in range(n):
            y[i] = (b[i] - sum(Ch[i][p] * y[p] for p in range(i))) / Ch[i][i]
        z = [0.0] * n
        for i in range(n - 1, -1, -1):
            z[i] = (y[i] - sum(Ch[p][i] * z[p] for p in range(i + 1, n))) / Ch[i][i]
        num = sum(z[i] * sum(Kg[i][j] * z[j] for j in range(n)) for i in range(n))
        den = sum(z[i] * sum(K[i][j] * z[j] for j in range(n)) for i in range(n))
        new = num / den
        nrm = max(abs(v) for v in z)
        x = [v / nrm for v in z]
        if abs(new - lam) < 1e-10:
            lam = new
            break
        lam = new
    mode = [x[2 * j * sub] for j in range(7)]
    return 1 / lam, mode, it


def rayleigh(mdl, axis, extra_deck=0.0):
    """Frequency estimate from a static solution with member weights lumped at the end nodes."""
    W = {n: 0.0 for n in mdl.nodes}
    loads = selfweight()
    d2 = deck(W2_OUT, W2_MID)
    d3 = deck(extra_deck * 0.9, extra_deck * 1.2) if extra_deck else {}
    for m in M.MEMBERS:
        L = math.dist(XYZ[m[4]], XYZ[m[5]])
        w = -loads[m[1]][2] - d2.get(m[1], (0, 0, 0))[2] - d3.get(m[1], (0, 0, 0))[2]
        for n in (m[4], m[5]):
            W[n] += w * L / 2
    nodal = {}
    for n, w in W.items():
        v = [0.0] * 6
        v[axis] = -w if axis == 2 else w
        nodal[n] = tuple(v)
    r = mdl.solve(nodal=nodal)
    num = sum(W[n] * abs(r['u'][n][axis]) for n in W)
    den = sum(W[n] * r['u'][n][axis] ** 2 for n in W)
    top = max(abs(r['u'][n][axis]) for n in W)
    where = max(W, key=lambda n: abs(r['u'][n][axis]))
    return math.sqrt(9.81 * num / den) / (2 * math.pi), sum(W.values()), top * 1000, where


if __name__ == '__main__':
    import time
    t = time.time()
    print("J cm4", {k: round(v, 1) for k, v in J_CM4.items()})
    print("M1 check", check_m1())
    mdl, res = run()
    print("solved in", round(time.time() - t, 1), "s; min pivot ratio", mdl.minpivot)
    print("loads", W2_OUT, W2_MID, W3_OUT, W3_MID, W5, WY, "couple", W_COUPLE, "MwHand", MW_HAND, "applied", MW_APPLIED, "WX", WX, "WZ", WZ_NEAR, WZ_MID, "S", S_OUT, S_MID)
    for key, name, fn in CASES:
        r = res[key]
        tot = case_total(fn)
        S = [sum(v for (n, d), v in r['R'].items() if d == a) for a in range(3)]
        Mo = [0.0] * 3
        for (n, d), v in r['R'].items():
            F = [0.0] * 3
            F[d] = v
            c = XYZ[n]
            mm = [c[1] * F[2] - c[2] * F[1], c[2] * F[0] - c[0] * F[2], c[0] * F[1] - c[1] * F[0]]
            Mo = [a + b for a, b in zip(Mo, mm)]
        err = max([abs(S[a] + tot[a]) for a in range(3)] + [abs(Mo[a] + tot[3 + a]) for a in range(3)])
        print(f"{key:6s} total F=({tot[0]:8.2f},{tot[1]:8.2f},{tot[2]:8.2f}) eqerr={err:.1e} res={r['residual']:.1e}")
        print("       R:", " ".join(f"{n}{'XYZ'[d]}={v:.2f}" for (n, d), v in sorted(r['R'].items())))
    L = {m[1]: math.dist(XYZ[m[4]], XYZ[m[5]]) for m in M.MEMBERS}
    for key in [c[0] for c in COMBOS] + ["LC01", "LC02", "LC03", "LC8P", "LC8M"]:
        r = res[key]
        print("=====", key)
        if key in [c[0] for c in COMBOS]:
            print(" R:", " ".join(f"{n}{'XYZ'[d]}={v:.1f}" for (n, d), v in sorted(r['R'].items())))
        for grp in ["TC", "BC", "DG-L-01", "DG-L-08", "DG-R-01", "DG", "VT", "LB", "CG", "ST"]:
            fs = [(mk, forces(r, mk, L[mk])) for mk in marks(grp)]
            lo = min(fs, key=lambda a: a[1]['Nmin'])
            hi = max(fs, key=lambda a: a[1]['Nmax'])
            my = max(fs, key=lambda a: abs(a[1]['My']))
            mz = max(fs, key=lambda a: abs(a[1]['Mz']))
            tq = max(fs, key=lambda a: abs(a[1]['T']))
            print(f"  {grp:8s} Nmin {lo[1]['Nmin']:8.1f} {lo[0]:9s} Nmax {hi[1]['Nmax']:8.1f} {hi[0]:9s} My {my[1]['My']:7.2f} {my[0]:9s} Mz {mz[1]['Mz']:7.2f} {mz[0]:9s} T {tq[1]['T']:6.2f}")
        uz = min(r['u'], key=lambda n: r['u'][n][2])
        uy = max(r['u'], key=lambda n: abs(r['u'][n][1]))
        ux = max(r['u'], key=lambda n: abs(r['u'][n][0]))
        print("  disp mm: uz", uz, round(r['u'][uz][2] * 1000, 3), "uy", uy, round(r['u'][uy][1] * 1000, 3), "ux", ux, round(r['u'][ux][0] * 1000, 3),
              "n105z", round(r['u'][105][2] * 1000, 3), "n405z", round(r['u'][405][2] * 1000, 3), "109x", round(r['u'][109][0] * 1000, 3), "201y", round(r['u'][201][1] * 1000, 3))
    T = res['T1']
    print("U-frame test: 124 uy", T['u'][124][1] * 1000, "224 uy", T['u'][224][1] * 1000, "bottom 104..106", T['u'][105][1] * 1000)
    for mk in ("VT-L-04", "VT-L-03"):
        print(mk, forces(T, mk, 2.4))
    for key in ("ULS-01", "ULS-02P", "ULS-02M"):
        for s in "LR":
            N = [-(forces(res[key], f"TC-{s}-{i:02d}", 3.0)['Nmin']) for i in range(1, 7)]
            k = 1 / M.UF['delta'] * 1.0
            a, mode, it = topchord_buckling(N, M.UF['Cd'])
            print("buckling", key, s, [round(v) for v in N], "alpha_cr", round(a, 3), "mode", [round(v, 2) for v in mode], it)
    print("uniform check", topchord_buckling([1000] * 6, M.UF['Cd'])[0] * 1000, "formula", M.UF['Ncr'], "Cd", M.UF['Cd'], M.UF['delta'])
    for ax, nm in ((2, "vertical"), (1, "lateral")):
        for q in (0.0, 0.7):
            print("rayleigh", nm, q, rayleigh(mdl, ax, q))
