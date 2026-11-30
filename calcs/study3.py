"""Sensitivity and screening studies on model M2."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M
import solver3d as S

L = {m[1]: math.dist(S.XYZ[m[4]], S.XYZ[m[5]]) for m in M.MEMBERS}
WPL = {'TC': (None, None), 'CG': (484.0, 96.95), 'ST': (124.0, 26.1)}


def wpl_shs(b, t):
    ro, ri, hi = 1.5 * t, t, b - 2 * t

    def cor(r):
        return (1 - math.pi / 4) * r ** 2, (10 - 3 * math.pi) / (12 - 3 * math.pi) * r
    Ag, eg = cor(ro)
    Ax, ex = cor(ri)
    return (b ** 3 / 4 - hi ** 3 / 4 - 4 * Ag * (b / 2 - eg) + 4 * Ax * (hi / 2 - ex)) / 1000


for k, s in M.SEC.items():
    if k not in ('CG', 'ST'):
        w = wpl_shs(s['b'], s['t'])
        WPL[k] = (w, w)

ULS = ["ULS-01", "ULS-01W", "ULS-02P", "ULS-02M", "ULS-02X", "ULS-04", "ULS-06"]
GROUPS = [("Top chord", "TC", None), ("Bottom chord", "BC", None), ("End diagonal", "DG", (1, 8)), ("DG-02", "DG", (2, 7)),
          ("DG-03", "DG", (3, 6)), ("DG-04", "DG", (4, 5)), ("Vertical", "VT", None), ("Bracing", "LB", None),
          ("Cross girder", "CG", None), ("Stringer", "ST", None)]


def members(prefix, nums):
    out = []
    for m in M.MEMBERS:
        if m[1].startswith(prefix + "-") or (prefix == "ST" and m[1].startswith("ST")):
            if nums and int(m[1].split('-')[-1]) not in nums:
                continue
            out.append(m)
    return out


def screen(res, combos=ULS):
    """Per group: axial envelope, moment maxima, and linear cross-section interaction N/Npl + My/Mply + Mz/Mplz."""
    out = {}
    for name, p, nums in GROUPS:
        g = dict(Nmin=(0, "", ""), Nmax=(0, "", ""), My=(0, "", ""), Mz=(0, "", ""), u=(0, "", "", 0, 0, 0))
        for m in members(p, nums):
            sec = m[3]
            Npl = M.SEC[sec]['A'] * 100 * 355 / 1000
            wy, wz = WPL[sec]
            for c in combos:
                F = res[c]['ends'][m[1]]
                qx, qy, qz = F[12:15]
                for k in range(25):
                    x = L[m[1]] * k / 24
                    N = -F[0] - qx * x
                    My = -(F[4] + x * F[2] + qz * x * x / 2)
                    Mz = -(F[5] - x * F[1] - qy * x * x / 2)
                    if N < g['Nmin'][0]:
                        g['Nmin'] = (N, m[1], c)
                    if N > g['Nmax'][0]:
                        g['Nmax'] = (N, m[1], c)
                    if abs(My) > abs(g['My'][0]):
                        g['My'] = (My, m[1], c)
                    if abs(Mz) > abs(g['Mz'][0]):
                        g['Mz'] = (Mz, m[1], c)
                    u = abs(N) / Npl + abs(My) / (wy * 0.355) + abs(Mz) / (wz * 0.355)
                    if u > g['u'][0]:
                        g['u'] = (u, m[1], c, N, My, Mz)
        out[name] = g
    return out


def run_variant(rel_fn, sec_override=None):
    mdl = S.Model(M.MEMBERS, S.SUPPORTS, rel_fn=rel_fn)
    res = {k: mdl.solve(**fn()) for k, n, fn in S.CASES}
    for key, name, parts in S.COMBOS:
        res[key] = S.combine([(f, res[c]) for c, f in parts])
    return mdl, res


def slip(m):
    r = S.releases(m)
    if m[1].startswith('ST'):
        r = r + [6]
    return r


def beam_springs(k, load_at=3, sub=4):
    """Deflection (mm) of the top chord on springs under 1 kN at T(load_at+1)."""
    EI = S.E * M.SEC['TC']['Iz'] * 1e-8
    ne, le = 6 * sub, 3.0 / sub
    n = 2 * (ne + 1)
    K = [[0.0] * n for _ in range(n)]
    for e in range(ne):
        c = [[12, 6 * le, -12, 6 * le], [6 * le, 4 * le * le, -6 * le, 2 * le * le], [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le * le, -6 * le, 4 * le * le]]
        for a in range(4):
            for b in range(4):
                K[2 * e + a][2 * e + b] += EI / le ** 3 * c[a][b]
    for j in range(7):
        K[2 * j * sub][2 * j * sub] += k
    F = [0.0] * n
    F[2 * load_at * sub] = 1.0
    x = S.gauss(K, [F])[0]
    return x[2 * load_at * sub] * 1000


def chi(lb):
    phi = 0.5 * (1 + 0.21 * (lb - 0.2) + lb ** 2)
    return 1 / (phi + math.sqrt(phi ** 2 - lb ** 2))


def tc_check(res, combo, side, kfac=1.0):
    N = [-(S.forces(res[combo], f"TC-{side}-{i:02d}", 3.0)['Nmin']) for i in range(1, 7)]
    a = S.topchord_buckling(N, M.UF['Cd'] / kfac)[0]
    Ncr = a * max(N)
    Npl = M.SEC['TC']['A'] * 100 * 355 / 1000
    lb = math.sqrt(Npl / Ncr)
    Nb = chi(lb) * Npl / 1.1
    return dict(N=max(N), alpha=a, Ncr=Ncr, lb=lb, Nb=Nb, u=max(N) / Nb)


if __name__ == '__main__':
    base_mdl, base = S.run()
    _, sl = run_variant(slip)
    for tag, res in (("M2", base), ("M2 stringers free to slide at one end", sl)):
        print("=====", tag)
        for name, g in screen(res).items():
            u = g['u']
            print(f"{name:13s} N {g['Nmin'][0]:7.1f} ({g['Nmin'][1]} {g['Nmin'][2]}) / {g['Nmax'][0]:7.1f} ({g['Nmax'][1]} {g['Nmax'][2]}) My {g['My'][0]:6.1f} Mz {g['Mz'][0]:6.1f} | u {u[0]:.3f} {u[1]} {u[2]} N={u[3]:.0f} My={u[4]:.1f} Mz={u[5]:.1f}")
        for c in ("PERM", "LC03", "ULS-02P", "ULS-02M", "ULS-06"):
            print("  ", c, "n105", round(res[c]['u'][105][2] * 1000, 2), "n405", round(res[c]['u'][405][2] * 1000, 2), "R", {f"{n}{'XYZ'[d]}": round(v, 1) for (n, d), v in sorted(res[c]['R'].items()) if abs(v) > 0.05})
        for s in "LR":
            for c in ("ULS-02P", "ULS-02M"):
                for kf in (1.0, 1.3):
                    t = tc_check(res, c, s, kf)
                    if t['N'] > 700:
                        print("  TC", c, s, "kfac", kf, {k: round(v, 3) for k, v in t.items()})
    print("1D spring beam, 1 kN at T4:", beam_springs(M.UF['Cd']), "mm; M2:", base['T1']['u'][124][1] * 1000)
    # design post moments per combo
    for c in ULS:
        best = max(((abs(S.forces(base[c], mk, 2.4)['Mz']), mk) for mk in S.marks('VT')))
        print("post", c, best)
    for mk in ("VT-L-01", "VT-L-04"):
        print("PERM post", mk, S.forces(base['PERM'], mk, 2.4)['Mz'])
