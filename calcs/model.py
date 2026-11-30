"""ASTANA 24 - Stage 1 model: geometry, loads, screening checks."""
import math

E = 210000.0  # MPa
FY = 355.0
GM0, GM1 = 1.00, 1.10
RHO = 7850.0
G_ACC = 9.81

P = dict(L=24.0, n=8, h=2.4, B=3.40, bw=3.00, bs=3.20, ts=0.15, gc=25.0, surf=1.00,
         par=0.50, serv=0.10, misc=0.30, conn=0.10, sk=1.5, mu=0.8, Ce=1.0, Ct=1.0,
         vb=35.0, rho_air=1.25, z=8.0, z0=0.05, Tmin=-41.0, Tmax=41.6, T0=10.0, S=20.0,
         alpha=12e-6, Fped_conc=10.0)
a = P['L'] / P['n']


def shs(b, t):
    """Hot-finished square hollow section, EN 10210-2 geometry (mm -> cm units)."""
    ro, ri = 1.5 * t, 1.0 * t
    hi = b - 2 * t
    A = 4 * t * (b - t) - (4 - math.pi) * (ro ** 2 - ri ** 2)

    def corner(r):
        Ac = (1 - math.pi / 4) * r ** 2
        e = (10 - 3 * math.pi) / (12 - 3 * math.pi) * r
        Ic = (1 / 3 - math.pi / 16 - 1 / (3 * (12 - 3 * math.pi))) * r ** 4
        return Ac, e, Ic

    Ag, eg, Ig = corner(ro)
    Ax, ex, Ix = corner(ri)
    I = b ** 4 / 12 - hi ** 4 / 12 - 4 * (Ig + Ag * (b / 2 - eg) ** 2) + 4 * (Ix + Ax * (hi / 2 - ex) ** 2)
    A_cm, I_cm = A / 100, I / 1e4
    return dict(name=f"SHS {b}x{b}x{t}", std="EN 10210-2", h=b, b=b, t=t, A=A_cm, Iy=I_cm, Iz=I_cm,
                i=math.sqrt(I / A), mass=A * 1e-6 * RHO, Wpl=None)


SEC = {
    'TC': shs(180, 8), 'BC': shs(150, 8), 'DGE': shs(120, 8), 'DG': shs(100, 6),
    'VT': shs(120, 8), 'LB': shs(90, 5),
    'CG': dict(name="IPE 270", std="EN 10365", h=270, b=135, t=6.6, A=45.9, Iy=5790, Iz=420, i=30.2, mass=36.1, Wpl=484),
    'ST': dict(name="IPE 160", std="EN 10365", h=160, b=82, t=5.0, A=20.1, Iy=869, Iz=68.3, i=18.4, mass=15.8, Wpl=124),
}

for _s in SEC.values():
    _s['mass'] = round(_s['mass'], 2)

# ---------------- geometry -----------------
NODES = []  # (no, label, truss, x, y, z, support)
ID = {}


def add(no, label, truss, x, y, z, sup=""):
    NODES.append((no, label, truss, x, y, z, sup))
    ID[label] = no


a_mm = int(round(a * 1000))
Y = int(round(P['B'] / 2 * 1000))
H = int(round(P['h'] * 1000))
SUP = {('L', 0): "A: UX UY UZ", ('R', 0): "B: UZ", ('L', 8): "C: UY UZ", ('R', 8): "D: UZ"}
for side, y, base in (('L', Y, 100), ('R', -Y, 200)):
    for i in range(9):
        add(base + 1 + i, f"{side}-B{i}", side, i * a_mm, y, 0, SUP.get((side, i), ""))
    for i in range(1, 8):
        add(base + 20 + i, f"{side}-T{i}", side, i * a_mm, y, H)
for k, (y, base) in enumerate(((1200, 300), (0, 400), (-1200, 500))):
    for i in range(9):
        add(base + 1 + i, f"S{k+1}-{i}", f"S{k+1}", i * a_mm, y, 0)

MEMBERS = []  # (bar, mark, group, sec, ni, nj, release)


def mem(mark, group, sec, i, j, rel):
    MEMBERS.append((len(MEMBERS) + 1, mark, group, sec, ID[i], ID[j], rel))


for s in "LR":
    for i in range(8):
        mem(f"BC-{s}-{i+1:02d}", "Bottom chord", 'BC', f"{s}-B{i}", f"{s}-B{i+1}", "Continuous")
    for i in range(1, 7):
        mem(f"TC-{s}-{i:02d}", "Top chord", 'TC', f"{s}-T{i}", f"{s}-T{i+1}", "Continuous")
    chain = ["B0", "T1", "B2", "T3", "B4", "T5", "B6", "T7", "B8"]
    for k in range(8):
        sec = 'DGE' if k in (0, 7) else 'DG'
        mem(f"DG-{s}-{k+1:02d}", "End diagonal" if sec == 'DGE' else "Diagonal", sec,
            f"{s}-{chain[k]}", f"{s}-{chain[k+1]}", "Pinned both ends")
    for i in range(1, 8):
        mem(f"VT-{s}-{i:02d}", "Vertical (U-frame post)", 'VT', f"{s}-B{i}", f"{s}-T{i}",
            "Bottom: rigid about X, pinned about Y; top: pinned")
for i in range(9):
    chain = [f"R-B{i}", f"S3-{i}", f"S2-{i}", f"S1-{i}", f"L-B{i}"]
    for k in range(4):
        end = []
        mem(f"CG-{i+1:02d}{'abcd'[k]}", "Cross girder", 'CG', chain[k], chain[k+1],
            "Rigid to U-frame post about X" if 0 < i < 8 else "End girder")
for k in (1, 2, 3):
    for i in range(8):
        mem(f"ST{k}-{i+1:02d}", "Stringer", 'ST', f"S{k}-{i}", f"S{k}-{i+1}", "Pinned both ends")
plan = [("L", 0, "R", 1), ("R", 1, "L", 2), ("L", 2, "R", 3), ("R", 3, "L", 4),
        ("L", 4, "R", 5), ("R", 5, "L", 6), ("L", 6, "R", 7), ("R", 7, "L", 8)]
for k, (s1, i1, s2, i2) in enumerate(plan):
    mem(f"LB-{k+1:02d}", "Plan bracing", 'LB', f"{s1}-B{i1}", f"{s2}-B{i2}", "Pinned both ends")

XYZ = {n[0]: n[3:6] for n in NODES}


def length(m):
    return math.dist(XYZ[m[4]], XYZ[m[5]])


# ---------------- quantities and loads -----------------
QTY = {}
for m in MEMBERS:
    g = QTY.setdefault((m[2], m[3]), [0, 0.0, 0.0])
    g[0] += 1
    g[1] += length(m) / 1000
    g[2] += length(m) / 1000 * SEC[m[3]]['mass']
steel_mass = sum(v[2] for v in QTY.values())
L = P['L']
g_steel = steel_mass * (1 + P['conn']) * G_ACC / 1000 / L
g_slab = P['ts'] * P['bs'] * P['gc']
g_surf = P['surf'] * P['bs']
g_par = 2 * P['par']
g_serv = 2 * P['serv']
g_sdl = g_slab + g_surf + g_par + g_serv + P['misc']
g_tot = g_steel + g_sdl
qfk = min(5.0, max(2.5, 2 + 120 / (L + 30)))
q_deck = qfk * P['bw']
Qped = q_deck * L
Qh = 0.10 * Qped
snow = P['mu'] * P['Ce'] * P['Ct'] * P['sk']
kr = 0.19 * (P['z0'] / 0.05) ** 0.07
cr = kr * math.log(P['z'] / P['z0'])
Iv = 1 / math.log(P['z'] / P['z0'])
vm = cr * P['vb']
qp = (1 + 7 * Iv) * 0.5 * P['rho_air'] * vm ** 2 / 1000
# preliminary exposed areas, m2
area_truss = (18 * SEC['TC']['h'] + 24 * SEC['BC']['h']) / 1000 + (2 * 3.842 * 0.12 + 6 * 3.842 * 0.10 + 7 * 2.4 * 0.12)
area_truss *= 1.10
area_deck = 0.31 * L
area_par = 0.30 * 1.1 * L
CF_T, CF_D, SHIELD = 1.6, 1.3, 0.8
wind_items = [
    ("Windward truss", area_truss, CF_T), ("Leeward truss (shielded x0.8)", area_truss, CF_T * SHIELD),
    ("Deck edge below/above bottom chord", area_deck, CF_D), ("Windward parapet (30% solid)", area_par, CF_T),
    ("Leeward parapet (shielded x0.8)", area_par, CF_T * SHIELD)]
Fwy = sum(qp * A * c for _, A, c in wind_items)
Fwx = 0.50 * Fwy
Fwz = 0.9 * qp * L * (P['B'] + 0.18)
Te_min = P['Tmin'] - 3
Te_max = P['Tmax'] + 16 - 3
dT_exp = Te_max - P['T0']
dT_con = P['T0'] - Te_min
mv_exp = P['alpha'] * L * 1000 * (dT_exp + P['S'])
mv_con = P['alpha'] * L * 1000 * (dT_con + P['S'])


# ---------------- 2D pin-jointed screening solver (one truss) ----------
def solve(loads):
    """loads: {bottom node index: downward kN}. Returns bar forces (kN, +tension), displacements (m), reactions."""
    names = [f"L-B{i}" for i in range(9)] + [f"L-T{i}" for i in range(1, 8)]
    idx = {ID[nm]: k for k, nm in enumerate(names)}
    bars = [m for m in MEMBERS if m[1].split('-')[0] in ('BC', 'TC', 'DG', 'VT') and m[1].split('-')[1] == 'L']
    n = 2 * len(names)
    K = [[0.0] * n for _ in range(n)]
    F = [0.0] * n
    geo = []
    for m in bars:
        (x1, _, z1), (x2, _, z2) = XYZ[m[4]], XYZ[m[5]]
        Lb = math.hypot(x2 - x1, z2 - z1) / 1000
        c, s = (x2 - x1) / 1000 / Lb, (z2 - z1) / 1000 / Lb
        EA = E * 1000 * SEC[m[3]]['A'] * 1e-4
        d = [2 * idx[m[4]], 2 * idx[m[4]] + 1, 2 * idx[m[5]], 2 * idx[m[5]] + 1]
        v = [-c, -s, c, s]
        for i in range(4):
            for j in range(4):
                K[d[i]][d[j]] += EA / Lb * v[i] * v[j]
        geo.append((m, d, v, EA / Lb))
    for i, p in loads.items():
        F[2 * i + 1] -= p
    fixed = [0, 1, 2 * 8 + 1]
    free = [i for i in range(n) if i not in fixed]
    A = [[K[i][j] for j in free] + [F[i]] for i in free]
    N = len(free)
    for c in range(N):
        p = max(range(c, N), key=lambda r: abs(A[r][c]))
        A[c], A[p] = A[p], A[c]
        for r in range(c + 1, N):
            f = A[r][c] / A[c][c]
            if f:
                for k in range(c, N + 1):
                    A[r][k] -= f * A[c][k]
    x = [0.0] * N
    for r in range(N - 1, -1, -1):
        x[r] = (A[r][N] - sum(A[r][k] * x[k] for k in range(r + 1, N))) / A[r][r]
    u = [0.0] * n
    for i, v_ in zip(free, x):
        u[i] = v_
    forces = {m[1]: k * sum(v[i] * u[d[i]] for i in range(4)) for m, d, v, k in geo}
    react = {i: sum(K[i][j] * u[j] for j in range(n)) - F[i] for i in fixed}
    return forces, u, react


def udl(w):
    return {i: w * a * (0.5 if i in (0, 8) else 1.0) for i in range(9)}


g1, uG, rG = solve(udl(g_tot / 2))
q1, uQ, rQ = solve(udl(q_deck / 2))
dG = -uG[2 * 4 + 1] * 1000
dQ = -uQ[2 * 4 + 1] * 1000
# Rayleigh estimate, self-weight shape, vertical
w_nodes = udl(g_tot / 2)
disp = {i: -uG[2 * i + 1] for i in range(9)}
f1 = math.sqrt(G_ACC * sum(w_nodes[i] * disp[i] for i in range(9)) /
               sum(w_nodes[i] * disp[i] ** 2 for i in range(9))) / (2 * math.pi)

# ULS screening envelope: 1.35 G + 1.35 gr1, full and pattern loading
env = {}
patterns = [list(range(9))] + [list(range(0, k + 1)) for k in range(1, 8)] + [list(range(k, 9)) for k in range(1, 8)]
for pat in patterns:
    q = {i: v for i, v in udl(q_deck / 2).items() if i in pat}
    qf, _, _ = solve(q)
    for mk in g1:
        v = 1.35 * g1[mk] + 1.35 * qf[mk]
        lo, hi = env.get(mk, (0.0, 0.0))
        env[mk] = (min(lo, v), max(hi, v))


def group_env(prefix, nums):
    names = [f"{prefix}-L-{k:02d}" for k in nums]
    return min(env[n][0] for n in names), max(env[n][1] for n in names)


def chi(lbar, alpha=0.21):
    phi = 0.5 * (1 + alpha * (lbar - 0.2) + lbar ** 2)
    return min(1.0, 1 / (phi + math.sqrt(phi ** 2 - lbar ** 2)))


def Nb(sec, Lcr):
    s = SEC[sec]
    Npl = s['A'] * 100 * FY / 1000
    lbar = (Lcr / s['i']) / (math.pi * math.sqrt(E / FY))
    c = chi(lbar)
    return c * Npl / GM1, lbar, c


def uframe(factor=1.0, tc='TC', vt='VT'):
    hv = P['h']
    EIv = E * 1000 * SEC[vt]['Iy'] * 1e-8
    EIq = E * 1000 * SEC['CG']['Iy'] * 1e-8
    delta = (hv ** 3 / (3 * EIv) + hv ** 2 * P['B'] / (2 * EIq)) * factor
    Cd = 1 / delta
    c = Cd / a
    EIc = E * 1000 * SEC[tc]['Iz'] * 1e-8
    Ncr = 2 * math.sqrt(c * EIc)
    half = math.pi * (EIc / c) ** 0.25
    Npl = SEC[tc]['A'] * 100 * FY / 1000
    lbar = math.sqrt(Npl / Ncr)
    return dict(delta=delta, Cd=Cd, Ncr=Ncr, half=half, Lcr=math.pi * math.sqrt(EIc / Ncr),
                lbar=lbar, chi=chi(lbar), Nb=chi(lbar) * Npl / GM1)


UF = uframe()
UF_soft = uframe(1.3)

CHECKS = []  # (group, section, N_Ed, mode, Lcr_mm, resistance, utilisation)


def chk(group, sec, N, mode, Lcr, R):
    CHECKS.append((group, SEC[sec]['name'], N, mode, Lcr, R, abs(N) / R))


def tens(sec):
    return SEC[sec]['A'] * 100 * FY / 1000 / GM0


tc_lo, _ = group_env("TC", range(1, 7))
_, bc_hi = group_env("BC", range(1, 9))
end_lo, _ = group_env("DG", (1, 8))
dg_lo, dg_hi = group_env("DG", range(2, 8))
vt_lo, vt_hi = group_env("VT", range(1, 8))
chk("Top chord, in plane", 'TC', tc_lo, "buckling", 0.9 * 3000, Nb('TC', 2700)[0])
chk("Top chord, out of plane (U-frame)", 'TC', tc_lo, "buckling", UF['Lcr'] * 1000, UF['Nb'])
chk("Bottom chord", 'BC', bc_hi, "tension, gross", 0, tens('BC'))
ld = math.hypot(3000, 2400)
chk("End diagonal", 'DGE', end_lo, "buckling", ld, Nb('DGE', ld)[0])
chk("Inner diagonal, compression", 'DG', dg_lo, "buckling", ld, Nb('DG', ld)[0])
chk("Inner diagonal, tension", 'DG', dg_hi, "tension, gross", 0, tens('DG'))
chk("Vertical, tension", 'VT', vt_hi, "tension, gross", 0, tens('VT'))

# local members: loaded length is short, q = 5.0 kN/m2 (cap of the formula)
q_loc = 5.0
st_w = 1.35 * ((g_slab + g_surf) / P['bs'] * 1.2 + SEC['ST']['mass'] * 0.00981) + 1.35 * q_loc * 1.2
st_M = st_w * a ** 2 / 8
st_R = SEC['ST']['Wpl'] * FY / 1000 / GM0
# cross girder: three stringer reactions on a 3.40 m span
outer = 1.35 * a * ((g_slab + g_surf) / P['bs'] * 1.0 + g_par / 2 + g_serv / 2 + q_loc * 0.9)
inner = 1.35 * a * ((g_slab + g_surf) / P['bs'] * 1.2 + q_loc * 1.2)
cg_self = 1.35 * SEC['CG']['mass'] * 0.00981
cg_Ra = outer + inner / 2
cg_M = cg_Ra * 1.7 - outer * 1.2 + cg_self * P['B'] ** 2 / 8
cg_R = SEC['CG']['Wpl'] * FY / 1000 / GM0
# plan bracing end diagonal from transverse wind
lb_len = math.hypot(3000, 3400)
lb_N = 1.5 * Fwy / 2 * (1 - 1 / P['n']) / (3400 / lb_len)
lb_R = Nb('LB', lb_len)[0]

R_end_G = g_tot * L / 4
R_end_Q = Qped / 4

if __name__ == '__main__':
    for k, v in SEC.items():
        print(k, v['name'], round(v['A'], 1), round(v['Iy']), round(v['i'], 1), round(v['mass'], 1))
    print('nodes', len(NODES), 'members', len(MEMBERS))
    print('steel mass', round(steel_mass), 'g_steel', round(g_steel, 2), 'g_sdl', round(g_sdl, 2), 'g_tot', round(g_tot, 2))
    print('slab', g_slab, 'surf', g_surf, 'qfk', qfk, 'Q', Qped, 'Qh', Qh)
    print('snow', snow, 'qp', qp, 'cr', cr, 'Iv', Iv, 'areas', area_truss, area_deck, area_par, 'F', Fwy, Fwx, Fwz)
    for n_, A_, c_ in wind_items:
        print('  ', n_, round(A_, 1), round(c_, 2), round(qp * A_ * c_, 1))
    print('Te', Te_min, Te_max, dT_exp, dT_con, mv_exp, mv_con)
    print('dG', dG, 'dQ', dQ, 'f1', f1, 'react Q', rQ, 'react G', rG)
    for mk in sorted(q1):
        print(f"  {mk} Q={q1[mk]:8.1f} G={g1[mk]:8.1f} ULS=({env[mk][0]:7.1f},{env[mk][1]:7.1f})")
    print(UF)
    print(UF_soft)
    for c in CHECKS:
        print([round(x, 2) if isinstance(x, float) else x for x in c])
    print('stringer', st_w, st_M, st_R, st_M / st_R)
    print('crossgirder', outer, inner, cg_Ra, cg_M, cg_R, cg_M / cg_R)
    print('bracing', lb_len, lb_N, lb_R, lb_N / lb_R)
    print('bearing', R_end_G, R_end_Q, 1.35 * (R_end_G + R_end_Q))
    for (g, s), v in QTY.items():
        print(g, SEC[s]['name'], v[0], round(v[1], 2), round(v[2]))
