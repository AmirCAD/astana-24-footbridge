"""ASTANA 24 - Stage 2 hand-calculation workbook. All results come from the workbook formulas."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M
from xl import Book, In, HDR, TITLE, col

P = M.P
bk = Book()
R = bk.R

rd = bk.sheet("README", [20, 100], 0)
rd.row(["ASTANA 24 - Stage 2 hand calculations (revision A)"], TITLE)
for a_, b_ in [("Status", "Study project, 2026-11-30. Not for construction."),
               ("Colours", "Yellow with blue text = input. Everything else is a live formula or a label."),
               ("Signs", "Axial force: + tension, - compression. Loads downward positive. Units kN, m, mm, MPa."),
               ("Order", "Loads > Joints > Plan > Forces > Pattern > Design > UFrame > Options > Deflection > Reactions > RobotCompare"),
               ("Model", "M1: one plane truss, pin joints, all permanent load applied at bottom chord joints. Members named for the left half; the right half mirrors it."),
               ("Source", "Load values and sections from the Stage 1 Design Basis. Inputs here are copies: change them here if Stage 1 changes.")]:
    rd.row([a_, b_])

# ------------------------------------------------------------ Loads
ld = bk.sheet("Loads", [44, 14, 12, 12, 12, 14, 14, 14, 14])


def inp(sh, key, label, val, unit):
    sh.row([label, In(val), unit], keys={2: key})


def calc(sh, key, label, f, unit):
    sh.row([label, "=" + f, unit], keys={2: key})


ld.row(["Quantity", "Value", "Unit"], HDR)
inp(ld, "L", "Span", P['L'], "m")
inp(ld, "a", "Panel length", M.a, "m")
inp(ld, "h", "Truss height", P['h'], "m")
inp(ld, "B", "Truss centres", P['B'], "m")
inp(ld, "bw", "Clear walkway", P['bw'], "m")
inp(ld, "gtot", "Permanent load, whole bridge (Stage 1)", round(M.g_tot, 4), "kN/m")
inp(ld, "snow", "Snow on deck", 1.2, "kN/m2")
inp(ld, "bs", "Slab width", P['bs'], "m")
inp(ld, "qp", "Peak wind pressure (Stage 1)", round(M.qp, 4), "kN/m2")
inp(ld, "wov", "Overall width", P['B'] + 0.18, "m")
calc(ld, "qfk", "Pedestrian load, L = span", f"MIN(5,MAX(2.5,2+120/({R('L')}+30)))", "kN/m2")
calc(ld, "g1", "g: permanent per truss", f"{R('gtot')}/2", "kN/m")
calc(ld, "q1", "q: pedestrian per truss", f"{R('qfk')}*{R('bw')}/2", "kN/m")
calc(ld, "s1", "s: snow per truss", f"{R('snow')}*{R('bs')}/2", "kN/m")
calc(ld, "Qflk", "Longitudinal pedestrian force per truss", f"0.1*{R('qfk')}*{R('bw')}*{R('L')}/2", "kN")
ld.row([])
ld.row(["Wind item (transverse)", "Area m2", "c_f", "Force kN", "Lever m"], HDR)
rows = []
for name, A_, c_, z_ in [("Windward truss", M.area_truss, 1.6, 1.2), ("Leeward truss", M.area_truss, 1.28, 1.2),
                         ("Deck edge", M.area_deck, 1.3, 0.1), ("Windward parapet", M.area_par, 1.6, 0.875),
                         ("Leeward parapet", M.area_par, 1.28, 0.875)]:
    r = ld.next()
    ld.row([name, In(round(A_, 3)), In(c_), f"={R('qp')}*B{r}*C{r}", In(z_), f"=D{r}*E{r}"])
    rows.append(r)
calc(ld, "Fy", "Total transverse wind Fy", f"SUM(D{rows[0]}:D{rows[-1]})", "kN")
calc(ld, "Mw", "Overturning moment about bottom chord level", f"SUM(F{rows[0]}:F{rows[-1]})", "kNm")
ld.book.keys['Fwt'] = f"Loads!D{rows[0]}"
calc(ld, "Fz", "Vertical wind (c_fz = 0.9)", f"0.9*{R('qp')}*{R('L')}*{R('wov')}", "kN")
calc(ld, "wz", "Per truss: vertical wind", f"{R('Fz')}/2/{R('L')}", "kN/m")
calc(ld, "wot", "Per truss: overturning from Fy", f"{R('Mw')}/{R('B')}/{R('L')}", "kN/m")
calc(ld, "wecc", "Per truss: Fz at eccentricity b/4", f"{R('Fz')}*{R('wov')}/4/{R('B')}/{R('L')}", "kN/m")
calc(ld, "wv", "w: total vertical wind on the loaded truss", f"{R('wz')}+{R('wot')}+{R('wecc')}", "kN/m")
ld.row([])
ld.row(["Combination (vertical, one truss)", "gamma g", "gamma q", "gamma w", "gamma s", "load kN/m", "joint load P kN", "gamma wind horiz", "gamma Qflk"], HDR)
COMBOS = [("G", "Permanent, characteristic", 1, 0, 0, 0, 0, 0),
          ("Q", "Pedestrian, characteristic", 0, 1, 0, 0, 0, 1),
          ("U01", "ULS-01 gr1 leading", 1.35, 1.35, 0, 0, 0, 1.35),
          ("U01W", "ULS-01W gr1 + wind", 1.35, 1.35, 0.45, 0, 0.45, 1.35),
          ("U02", "ULS-02 wind leading", 1.35, 0.54, 1.5, 0, 1.5, 0.54),
          ("U04", "ULS-04 snow + wind", 1.35, 0, 0.45, 1.5, 0.45, 0),
          ("U06", "ULS-06 uplift (wind upward)", 1.0, 0, -1.5, 0, 1.5, 0),
          ("LM4", "Check: ULS-01W with 5.0 kN/m2 crowd", 1.35, f"=1.35*5/{R('qfk')}", 0.45, 0, 0.45, 1.35)]
for k, name, gg, gq, gw, gs, gh, gf in COMBOS:
    r = ld.next()
    cv = lambda v: v if isinstance(v, str) else In(v)
    ld.row([name, cv(gg), cv(gq), cv(gw), cv(gs),
            f"=B{r}*{R('g1')}+C{r}*{R('q1')}+D{r}*{R('wv')}+E{r}*{R('s1')}", f"=F{r}*{R('a')}", cv(gh), cv(gf)],
           keys={6: f"w_{k}", 7: f"P_{k}", 8: f"gh_{k}", 9: f"gf_{k}"})

# ------------------------------------------------------------ Joints
jt = bk.sheet("Joints", [10, 52, 14, 16, 14])
jt.row(["Item", "Equilibrium used (forces per unit joint load P)", "N / P", "Section check", "Difference"], HDR)
jt.row(["sin", "h / diagonal length", f"={R('h')}/SQRT({R('a')}^2+{R('h')}^2)"], keys={3: "sin"})
jt.row(["cos", "a / diagonal length", f"={R('a')}/SQRT({R('a')}^2+{R('h')}^2)"], keys={3: "cos"})
jt.row(["Rnet", "Support reaction minus load at B0: 4 - 0.5", 3.5], keys={3: "Rn"})
s, c = R('sin'), R('cos')
sec_check = {"BC-01": f"{R('Rn')}*{R('a')}/{R('h')}", "BC-03": f"({R('Rn')}*3*{R('a')}-(2+1)*{R('a')})/{R('h')}",
             "TC-01": f"-({R('Rn')}*2*{R('a')}-1*{R('a')})/{R('h')}", "TC-03": f"-({R('Rn')}*4*{R('a')}-(3+2+1)*{R('a')})/{R('h')}",
             "DG-01": f"-{R('Rn')}/{s}", "DG-02": f"({R('Rn')}-1)/{s}", "DG-03": f"-({R('Rn')}-2)/{s}", "DG-04": f"({R('Rn')}-3)/{s}"}


def J(mk, text, f):
    r = jt.next()
    chk = sec_check.get(mk)
    jt.row([mk, text, "=" + f] + (["=" + chk, f"=C{r}-D{r}"] if chk else []), keys={3: mk})


J("DG-01", "Joint B0, sum Fy: DG01 sin + 3.5 = 0", f"-{R('Rn')}/{s}")
J("BC-01", "Joint B0, sum Fx: BC01 + DG01 cos = 0", f"-{R('DG-01')}*{c}")
J("BC-02", "Joint B1, sum Fx: BC02 = BC01", R('BC-01'))
J("VT-01", "Joint B1, sum Fy: VT01 = 1", "1")
J("DG-02", "Joint T1, sum Fy: DG02 = -DG01 - VT01/sin", f"-{R('DG-01')}-{R('VT-01')}/{s}")
J("TC-01", "Joint T1, sum Fx: TC01 = cos (DG01 - DG02)", f"{c}*({R('DG-01')}-{R('DG-02')})")
J("VT-02", "Joint T2, sum Fy: VT02 = 0", "0")
J("TC-02", "Joint T2, sum Fx: TC02 = TC01", R('TC-01'))
J("DG-03", "Joint B2, sum Fy: (DG02 + DG03) sin + VT02 = 1", f"(1-{R('VT-02')})/{s}-{R('DG-02')}")
J("BC-03", "Joint B2, sum Fx: BC03 = BC02 + cos (DG02 - DG03)", f"{R('BC-02')}+{c}*({R('DG-02')}-{R('DG-03')})")
J("VT-03", "Joint B3, sum Fy: VT03 = 1", "1")
J("BC-04", "Joint B3, sum Fx: BC04 = BC03", R('BC-03'))
J("DG-04", "Joint T3, sum Fy: DG04 = -DG03 - VT03/sin", f"-{R('DG-03')}-{R('VT-03')}/{s}")
J("TC-03", "Joint T3, sum Fx: TC03 = TC02 + cos (DG03 - DG04)", f"{R('TC-02')}+{c}*({R('DG-03')}-{R('DG-04')})")
J("VT-04", "Joint T4, sum Fy: VT04 = 0", "0")
jt.row(["Check", "Joint B4, sum Fy: 2 DG04 sin - 1 = 0 (unused equation)", f"=2*{R('DG-04')}*{s}-1"], keys={3: "chkB4"})
MEMS = ["TC-01", "TC-02", "TC-03", "BC-01", "BC-02", "BC-03", "BC-04", "DG-01", "DG-02", "DG-03", "DG-04", "VT-01", "VT-02", "VT-03", "VT-04"]

# ------------------------------------------------------------ Plan truss (A holds X and Y, C holds Y)
pl = bk.sheet("Plan", [10, 14, 14, 14, 16, 16, 16, 14, 14, 14])
pl.row(["Quantity", "Value", "Unit"], HDR)
calc(pl, "wh", "w_h", f"{R('Fy')}/{R('L')}", "kN/m")
calc(pl, "sina", "sin a", f"{R('B')}/SQRT({R('a')}^2+{R('B')}^2)", "-")
pl.row(["Panel", "x for left chord m", "x for right chord m", "Wind shear V kN", "Wind: left chord kN", "Wind: right chord kN",
        "Wind: diagonal kN", "Per H: left chord", "Per H: right chord", "Per H: diagonal"], HDR)
a_, L_, B_ = R('a'), R('L'), R('B')
for i in range(1, 9):
    r = pl.next()
    odd = i % 2 == 1
    xl_ = f"={i}*{a_}" if odd else f"=({i}-1)*{a_}"
    xw_ = f"=({i}-1)*{a_}" if odd else f"={i}*{a_}"
    pl.row([i, xl_, xw_, f"={R('Fy')}/2-{R('wh')}*{a_}*({i}-0.5)",
            f"={R('wh')}*B{r}*({L_}-B{r})/2/{B_}", f"=-{R('wh')}*C{r}*({L_}-C{r})/2/{B_}",
            ("=-" if odd else "=") + f"D{r}/{R('sina')}",
            f"=1-B{r}/(2*{L_})-({i}-0.5)/16", f"=C{r}/(2*{L_})-({i}-0.5)/16",
            ("=" if odd else "=-") + f"({B_}/2)/{L_}/{R('sina')}"],
           keys={4: f"PV{i}", 5: f"PL{i}", 6: f"PW{i}", 7: f"PD{i}", 8: f"kL{i}", 9: f"kR{i}", 10: f"kD{i}"})
pl.row(["Wind columns: wind toward +Y, + is tension; reverse all signs for wind toward -Y. Per H columns: forces for a total longitudinal force H = 1 on the deck."])
calc(pl, "PDmax", "Largest wind diagonal force", "MAX(" + ",".join(f"ABS({R(f'PD{i}')})" for i in range(1, 9)) + ")", "kN")
calc(pl, "HQ", "Pedestrian longitudinal force acting with ULS-02", f"0.54*2*{R('Qflk')}", "kN")
calc(pl, "HW", "Longitudinal wind, 1.5 x 0.5 Fy", f"1.5*0.5*{R('Fy')}", "kN")

# ------------------------------------------------------------ Forces
fo = bk.sheet("Forces", [34] + [12] * 9)
KEYS = [c_[0] for c_ in COMBOS]
fo.row(["Member (vertical loads)"] + KEYS, HDR)
for mk in MEMS:
    r = fo.next()
    fo.row([mk] + [f"={R(mk)}*{R('P_' + k)}" for k in KEYS], keys={i + 2: f"N_{mk}_{k}" for i, k in enumerate(KEYS)})
bcm = [1, 2, 3, 4, 4, 3, 2, 1]
fo.row([])
fo.row(["Bottom chord as leeward chord"] + KEYS, HDR)
for side, tag, wsign, kk, col_ in [("L", "BCL", "+", "kL", "PL"), ("R", "BCR", "-", "kR", "PW")]:
    for i in range(1, 9):
        name = f"{side} panel {i}, wind toward {'+Y' if side == 'L' else '-Y'}"
        fo.row([name] + [f"={R(f'N_BC-0{bcm[i-1]}_{k}')}{wsign}{R('gh_' + k)}*{R(f'{col_}{i}')}+{R('gf_' + k)}*2*{R('Qflk')}*ABS({R(f'{kk}{i}')})" for k in KEYS],
               keys={j + 2: f"{tag}{i}_{k}" for j, k in enumerate(KEYS)})
fo.row([])
fo.row(["Bottom chord as windward chord, uplift", "U06"], HDR)
for side, sign_, col_ in [("L", "-", "PL"), ("R", "+", "PW")]:
    for i in range(1, 9):
        fo.row([f"{side} panel {i}"] + [f"={R(f'N_BC-0{bcm[i-1]}_U06')}{sign_}{R('gh_U06')}*{R(f'{col_}{i}')}"], keys={2: f"BCW{side}{i}"})
fo.row([])
fo.row(["Longitudinal wind check", "Upper (ULS-02 vertical + H)", "Lower (uplift - H)"], HDR)
for i in range(1, 9):
    fo.row([f"Left chord panel {i}", f"={R(f'N_BC-0{bcm[i-1]}_U02')}+ABS({R(f'kL{i}')})*({R('HW')}+{R('HQ')})",
            f"={R(f'N_BC-0{bcm[i-1]}_U06')}-ABS({R(f'kL{i}')})*{R('HW')}"], keys={2: f"BCXu{i}", 3: f"BCXl{i}"})
fo.row(["Most compressive chord force", "=MIN(" + ",".join(R(f"BCW{s_}{i}") for s_ in "LR" for i in range(1, 9)) + "," + ",".join(R(f"BCXl{i}") for i in range(1, 9)) + ")"], keys={2: "BCWmin"})

# ------------------------------------------------------------ Pattern loading
pt = bk.sheet("Pattern", [8, 10, 12, 12, 10, 10, 10, 10, 12, 12, 12, 12])
pt.row(["Panel", "x0 m", "Area + m", "Area - m", "L+ m", "L- m", "q+ kN/m", "q- kN/m", "V max kN", "V min kN", "N from Vmax", "N from Vmin"], HDR)
a_, L_ = R('a'), R('L')
for k in range(1, 5):
    r = pt.next()
    x0 = f"={a_}*({k}-1)+{a_}*({k}-1)/7"
    ap = f"=0.5*({a_}*{k}-B{r})*(1-{k}/8)+0.5*({L_}-{a_}*{k})*(1-{k}/8)"
    an = f"=0.5*{a_}*({k}-1)*({k}-1)/8+0.5*(B{r}-{a_}*({k}-1))*({k}-1)/8"
    qq = lambda Lc: f"=MIN(5,MAX(2.5,2+120/({Lc}{r}+30)))*{R('bw')}/2"
    vmax = f"=1.35*{R('g1')}*(C{r}-D{r})+1.35*G{r}*C{r}"
    vmin = f"=1.0*{R('g1')}*(C{r}-D{r})-1.35*H{r}*D{r}"
    sg = "-" if k % 2 == 1 else ""
    pt.row([f"{k}", x0, ap, an, f"={L_}-B{r}", f"=B{r}", qq("E"), qq("F") if k > 1 else 0, vmax, vmin,
            f"={sg}I{r}/{s}", f"={sg}J{r}/{s}"], keys={9: f"Vmax{k}", 10: f"Vmin{k}", 11: f"Na{k}", 12: f"Nb{k}", 2: f"x0_{k}", 3: f"Ap{k}", 4: f"An{k}", 7: f"qp{k}", 8: f"qn{k}"})
pt.row(["Verticals VT-01, 03: influence area = a, loaded length = 2a"])
calc(pt, "qv", "q for L = 6 m, per truss", f"MIN(5,MAX(2.5,2+120/(2*{a_}+30)))*{R('bw')}/2", "kN/m")
calc(pt, "Nvt", "N max, ULS-01", f"1.35*{R('g1')}*{a_}+1.35*{R('qv')}*{a_}", "kN")

# ------------------------------------------------------------ Design
SH = {}
for key, (b_, t_) in {"S180x8": (180, 8), "S150x10": (150, 10), "S150x8": (150, 8), "S120x8": (120, 8), "S120x6": (120, 6),
                      "S100x6": (100, 6), "S90x5": (90, 5), "S80x6": (80, 6)}.items():
    sec = M.shs(b_, t_)
    ro, ri, hi = 1.5 * t_, t_, b_ - 2 * t_

    def cor(r_):
        return (1 - math.pi / 4) * r_ ** 2, (10 - 3 * math.pi) / (12 - 3 * math.pi) * r_

    Ag, eg = cor(ro)
    Ax, ex = cor(ri)
    sec['Wpl'] = (b_ ** 3 / 4 - hi ** 3 / 4 - 4 * Ag * (b_ / 2 - eg) + 4 * Ax * (hi / 2 - ex)) / 1000
    SH[key] = sec
sx = bk.sheet("SectionData", [10, 18, 8, 8, 10, 10, 10, 10, 10])
sx.row(["ID", "Profile", "b mm", "t mm", "A cm2", "I cm4", "i mm", "Wpl cm3", "kg/m"], HDR)
for key, s_ in SH.items():
    sx.row([key, s_['name'], s_['b'], s_['t'], In(round(s_['A'], 2)), In(round(s_['Iy'], 1)), In(round(s_['i'], 2)),
            In(round(s_['Wpl'], 1)), In(round(s_['mass'], 2))],
           keys={2: f"{key}.n", 3: f"{key}.b", 4: f"{key}.t", 5: f"{key}.A", 6: f"{key}.I", 7: f"{key}.i", 8: f"{key}.W", 9: f"{key}.m"})

ds = bk.sheet("Design", [30, 17, 11, 8, 9, 9, 9, 9, 8, 11, 11, 9])
inp(ds, "fy", "f_y", 355, "MPa")
inp(ds, "E", "E", 210000, "MPa")
inp(ds, "gM0", "gamma M0", 1.0, "-")
inp(ds, "gM1", "gamma M1", 1.1, "-")
inp(ds, "alfa", "Imperfection factor, curve a", 0.21, "-")
calc(ds, "lam1", "lambda 1", f"PI()*SQRT({R('E')}/{R('fy')})", "-")
calc(ds, "c33", "Class 1 limit for c/t, 33 epsilon", f"33*SQRT(235/{R('fy')})", "-")


def gov(key, label, f, unit="kN"):
    calc(ds, key, label, f, unit)


U = ["U01", "U01W", "U02", "U04"]
lst = lambda mk: ",".join(R(f"N_{mk}_{k}") for k in U)
gov("N_TC", "Governing top chord compression (TC-03)", f"MIN({lst('TC-03')})")
gov("N_BC", "Governing bottom chord tension", "MAX(" + ",".join(R(f"{t_}{i}_{k}") for t_ in ("BCL", "BCR") for i in range(1, 9) for k in U) + "," + ",".join(R(f"BCXu{i}") for i in range(1, 9)) + ")")
gov("N_DG1", "End diagonal compression", f"MIN({lst('DG-01')},{R('Na1')})")
gov("N_DGc", "Inner diagonal compression (DG-03, 04)", f"MIN({lst('DG-03')},{R('Na3')},{R('Nb4')})")
gov("N_DGt", "Inner diagonal tension (DG-02, 04)", f"MAX({lst('DG-02')},{R('Na2')},{R('Na4')})")
gov("N_DG4rev", "DG-04 stress reversal (compression)", f"MIN(0,{R('Nb4')})")
gov("N_VT", "Vertical tension (VT-01, 03)", f"MAX({lst('VT-01')},{R('Nvt')})")
gov("N_LB", "Plan bracing: 1.5 W + pedestrian longitudinal", f"1.5*{R('PDmax')}+{R('HQ')}*ABS({R('kD1')})")
ds.row([])
ds.row(["Check", "Section", "N_Ed kN", "c/t", "L_cr m", "lambda", "lam bar", "Phi", "chi", "N_Rd kN", "N_pl kN", "Ratio"], HDR)


def buckle(key, label, sid, Nkey, Lf):
    r = ds.next()
    ct = f"=({R(sid + '.b')}-3*{R(sid + '.t')})/{R(sid + '.t')}"
    ds.row([label, f"={R(sid + '.n')}", f"={R(Nkey)}", ct, "=" + Lf, f"=E{r}*1000/{R(sid + '.i')}", f"=F{r}/{R('lam1')}",
            f"=0.5*(1+{R('alfa')}*(G{r}-0.2)+G{r}^2)", f"=MIN(1,1/(H{r}+SQRT(H{r}^2-G{r}^2)))", f"=I{r}*K{r}/{R('gM1')}",
            f"={R(sid + '.A')}*{R('fy')}/10", f"=ABS(C{r})/J{r}"], keys={6: key + "l", 7: key + "lb", 8: key + "phi", 9: key + "chi", 10: key + "R", 11: key + "pl", 12: key + "u", 4: key + "ct"})


def tension(key, label, sid, Nkey):
    r = ds.next()
    ds.row([label, f"={R(sid + '.n')}", f"={R(Nkey)}", "", "", "", "", "", "", f"=K{r}/{R('gM0')}", f"={R(sid + '.A')}*{R('fy')}/10", f"=ABS(C{r})/J{r}"],
           keys={10: key + "R", 12: key + "u"})


diag = f"SQRT({a_}^2+{R('h')}^2)"
buckle("TCi", "Top chord, in plane (0.9 a)", "S180x8", "N_TC", f"0.9*{a_}")
buckle("D1", "End diagonal, out of plane", "S120x8", "N_DG1", diag)
buckle("Dc", "Inner diagonal, compression", "S100x6", "N_DGc", diag)
buckle("LB", "Plan bracing end diagonal", "S90x5", "N_LB", f"SQRT({a_}^2+{R('B')}^2)")
buckle("BCw", "Bottom chord, windward, uplift", "S150x8", "BCWmin", a_)
tension("BCt", "Bottom chord, gross tension", "S150x8", "N_BC")
tension("Dt", "Inner diagonal, gross tension", "S100x6", "N_DGt")
tension("Vt", "Vertical, gross tension", "S120x8", "N_VT")
inp(ds, "knet", "Assumed A_net / A at bolted chord splice", 0.85, "-")
inp(ds, "fu", "f_u", 470, "MPa")
inp(ds, "gM2", "gamma M2", 1.25, "-")
calc(ds, "NuRd", "Net section resistance 0.9 A_net f_u / gM2", f"0.9*{R('knet')}*{R('S150x8.A')}*{R('fu')}/10/{R('gM2')}", "kN")
calc(ds, "BCnetu", "Bottom chord net-section ratio", f"{R('N_BC')}/{R('NuRd')}", "-")

# ------------------------------------------------------------ U-frame
uf = bk.sheet("UFrame", [50, 14, 10])
uf.row(["Quantity", "Value", "Unit"], HDR)
inp(uf, "Iq", "Cross girder IPE 270, Iy", 5790, "cm4")
inp(uf, "Wq", "Cross girder IPE 270, Wpl", 484, "cm3")
inp(uf, "Mdeck", "Cross girder midspan moment from deck, ULS (Stage 1)", round(M.cg_M, 1), "kNm")
inp(uf, "soft", "Extra flexibility for joint rotation (sensitivity)", 1.3, "-")
hv = R('h')
calc(uf, "delta", "Flexibility: h^3/(3 E Iv) + h^2 B/(2 E Iq)",
     f"{hv}^3/(3*{R('E')}*{R('S120x8.I')}*0.00001)+{hv}^2*{R('B')}/(2*{R('E')}*{R('Iq')}*0.00001)", "m/kN")
calc(uf, "Cd", "Frame stiffness C_d", f"1/{R('delta')}", "kN/m")
calc(uf, "cc", "Distributed stiffness c = C_d / a", f"{R('Cd')}/{a_}", "kN/m2")
calc(uf, "EIc", "Top chord E I", f"{R('E')}*{R('S180x8.I')}*0.00001", "kNm2")
calc(uf, "Ncr", "N_cr = 2 sqrt(c EI)", f"2*SQRT({R('cc')}*{R('EIc')})", "kN")
calc(uf, "half", "Half wavelength", f"PI()*SQRT(SQRT({R('EIc')}/{R('cc')}))", "m")
calc(uf, "Lcr", "Equivalent buckling length", f"PI()*SQRT({R('EIc')}/{R('Ncr')})", "m")


def chi_rows(prefix, label, Ncr_key):
    calc(uf, prefix + "lb", f"lambda bar ({label})", f"SQRT({R('S180x8.A')}*{R('fy')}/10/{R(Ncr_key)})", "-")
    calc(uf, prefix + "phi", f"Phi ({label})", f"0.5*(1+{R('alfa')}*({R(prefix + 'lb')}-0.2)+{R(prefix + 'lb')}^2)", "-")
    calc(uf, prefix + "chi", f"chi ({label})", f"1/({R(prefix + 'phi')}+SQRT({R(prefix + 'phi')}^2-{R(prefix + 'lb')}^2))", "-")
    calc(uf, prefix + "Nb", f"N_b,Rd ({label})", f"{R(prefix + 'chi')}*{R('S180x8.A')}*{R('fy')}/10/{R('gM1')}", "kN")
    calc(uf, prefix + "u", f"Top chord ratio ({label})", f"ABS({R('N_TC')})/{R(prefix + 'Nb')}", "-")


chi_rows("U_", "base", "Ncr")
calc(uf, "NcrS", "N_cr with extra flexibility", f"{R('Ncr')}/SQRT({R('soft')})", "kN")
chi_rows("S_", "softer joints", "NcrS")
calc(uf, "Fimp", "Imperfection force per frame, N/100", f"ABS({R('N_TC')})/100", "kN")
calc(uf, "Fw", "Wind on top chord per frame, 1.5 W (45% of windward truss over 18 m)", f"1.5*0.45*{R('Fwt')}/18*{a_}", "kN")
calc(uf, "amp", "Amplification 1/(1 - N/N_cr)", f"1/(1-ABS({R('N_TC')})/{R('Ncr')})", "-")
calc(uf, "FU", "Design force at top of post", f"{R('Fimp')}+{R('amp')}*{R('Fw')}", "kN")
calc(uf, "MU", "Post and joint moment F x h", f"{R('FU')}*{hv}", "kNm")
calc(uf, "MplV", "Post M_pl,Rd", f"{R('S120x8.W')}*{R('fy')}/1000/{R('gM0')}", "kNm")
calc(uf, "uPost", "Post ratio M/M_pl + N/N_pl", f"{R('MU')}/{R('MplV')}+{R('N_VT')}/({R('S120x8.A')}*{R('fy')}/10)", "-")
calc(uf, "MplQ", "Cross girder M_pl,Rd", f"{R('Wq')}*{R('fy')}/1000/{R('gM0')}", "kNm")
calc(uf, "uCG", "Cross girder (deck moment + U-frame moment) / M_pl", f"({R('Mdeck')}+{R('MU')})/{R('MplQ')}", "-")

# ------------------------------------------------------------ Options (section selection)
op = bk.sheet("Options", [24, 17, 11, 11, 11, 11])
op.row(["Member", "Section tried", "N_Ed kN", "N_Rd kN", "Ratio", "kg/m"], HDR)


def nb_f(sid, Lf):
    lb = f"(({Lf})*1000/{R(sid + '.i')}/{R('lam1')})"
    phi = f"(0.5*(1+{R('alfa')}*({lb}-0.2)+{lb}^2))"
    return f"MIN(1,1/({phi}+SQRT({phi}^2-{lb}^2)))*{R(sid + '.A')}*{R('fy')}/10/{R('gM1')}"


def tc_f(ch, post):
    d_ = f"({hv}^3/(3*{R('E')}*{R(post + '.I')}*0.00001)+{hv}^2*{R('B')}/(2*{R('E')}*{R('Iq')}*0.00001))"
    ncr = f"(2*SQRT(1/{d_}/{a_}*{R('E')}*{R(ch + '.I')}*0.00001))"
    lb = f"SQRT({R(ch + '.A')}*{R('fy')}/10/{ncr})"
    phi = f"(0.5*(1+{R('alfa')}*({lb}-0.2)+{lb}^2))"
    return f"1/({phi}+SQRT({phi}^2-({lb})^2))*{R(ch + '.A')}*{R('fy')}/10/{R('gM1')}"


def option(key, label, sid, Nkey, Rf, shown=None):
    r = op.next()
    op.row([label, shown or f"={R(sid + '.n')}", f"=ABS({R(Nkey)})", "=" + Rf, f"=C{r}/D{r}", f"={R(sid + '.m')}"],
           keys={4: key + "R", 5: key + "u"})


option("o1", "Top chord (U-frame)", "S150x8", "N_TC", tc_f("S150x8", "S120x8"))
option("o2", "Top chord (U-frame)", "S150x10", "N_TC", tc_f("S150x10", "S120x8"))
option("o3", "Top chord (U-frame)", "S180x8", "N_TC", tc_f("S180x8", "S120x8"))
option("o4", "Top chord, 120x6 posts", "S120x6", "N_TC", tc_f("S180x8", "S120x6"), "SHS 180 on 120x6")
option("o5", "End diagonal", "S100x6", "N_DG1", nb_f("S100x6", diag))
option("o6", "End diagonal", "S120x6", "N_DG1", nb_f("S120x6", diag))
option("o7", "End diagonal", "S120x8", "N_DG1", nb_f("S120x8", diag))
option("o8", "Inner diagonal compr.", "S80x6", "N_DGc", nb_f("S80x6", diag))
option("o9", "Inner diagonal compr.", "S100x6", "N_DGc", nb_f("S100x6", diag))
option("o10", "Bottom chord, net", "S120x8", "N_BC", f"0.9*{R('knet')}*{R('S120x8.A')}*{R('fu')}/10/{R('gM2')}")
option("o11", "Bottom chord, net", "S150x8", "N_BC", f"{R('NuRd')}")
r = op.next()
op.row(["Post bending, U-frame", f"={R('S120x6.n')}", f"={R('MU')}", f"={R('S120x6.W')}*{R('fy')}/1000", f"=C{r}/D{r}", f"={R('S120x6.m')}"], keys={5: "o12u", 4: "o12R"})
op.row(["For the post row N_Ed and N_Rd are moments in kNm."])

# ------------------------------------------------------------ Deflection
de = bk.sheet("Deflection", [10, 6, 10, 10, 12, 12, 12, 14, 14])
de.row(["Member", "Qty", "L m", "A cm2", "N_G kN", "N_Q kN", "n (1 kN at B4)", "dG mm", "dQ mm"], HDR)
unit = {"TC-01": f"-0.5*2*{a_}/{R('h')}", "TC-02": f"-0.5*2*{a_}/{R('h')}", "TC-03": f"-0.5*4*{a_}/{R('h')}",
        "BC-01": f"0.5*{a_}/{R('h')}", "BC-02": f"0.5*{a_}/{R('h')}", "BC-03": f"0.5*3*{a_}/{R('h')}", "BC-04": f"0.5*3*{a_}/{R('h')}",
        "DG-01": f"-0.5/{s}", "DG-02": f"0.5/{s}", "DG-03": f"-0.5/{s}", "DG-04": f"0.5/{s}",
        "VT-01": "0", "VT-02": "0", "VT-03": "0", "VT-04": "0"}
first = de.next()
for mk in MEMS:
    r = de.next()
    grp = mk[:2]
    sid = {"TC": "S180x8", "BC": "S150x8", "VT": "S120x8"}.get(grp) or ("S120x8" if mk == "DG-01" else "S100x6")
    Lf = {"TC": a_, "BC": a_, "VT": R('h'), "DG": diag}[grp]
    qty = 1 if mk == "VT-04" else 2
    de.row([mk, qty, "=" + Lf, f"={R(sid + '.A')}", f"={R('N_' + mk + '_G')}", f"={R('N_' + mk + '_Q')}", "=" + unit[mk],
            f"=B{r}*E{r}*G{r}*C{r}/({R('E')}*D{r}/10)*1000", f"=B{r}*F{r}*G{r}*C{r}/({R('E')}*D{r}/10)*1000"])
last = de.next() - 1
de.row(["Sum", f"=SUM(B{first}:B{last})", "", "", "", "", "", f"=SUM(H{first}:H{last})", f"=SUM(I{first}:I{last})"], keys={2: "nmem", 8: "dG", 9: "dQ"})
chord_G = "+".join(f"H{first + MEMS.index(m_)}" for m_ in MEMS if m_[:2] in ("TC", "BC"))
de.row(["Chords only", "", "", "", "", "", "", "=" + chord_G], keys={8: "dGch"})
calc(de, "Ieq", "Equivalent beam I = A1 A2 h^2/(A1+A2)", f"{R('S180x8.A')}*{R('S150x8.A')}/({R('S180x8.A')}+{R('S150x8.A')})*{R('h')}^2*0.0001", "m4")
calc(de, "dGb", "Beam formula 5 g L^4/(384 E I)", f"5*{R('g1')}*{L_}^4/(384*{R('E')}*1000*{R('Ieq')})*1000", "mm")
calc(de, "dQb", "Beam formula, pedestrian", f"5*{R('q1')}*{L_}^4/(384*{R('E')}*1000*{R('Ieq')})*1000", "mm")
calc(de, "dlim", "Limit L/400 (project criterion)", f"{L_}*1000/400", "mm")
calc(de, "dw", "Characteristic vertical wind deflection (scaled from G)", f"{R('dG')}*{R('wv')}/{R('g1')}", "mm")
calc(de, "dSLS", "Pedestrian + 0.3 wind", f"{R('dQ')}+0.3*{R('dw')}", "mm")
calc(de, "f1", "Frequency estimate 17.8 / sqrt(dG)", f"17.8/SQRT({R('dG')})", "Hz")
calc(de, "f1p", "With 0.7 kN/m2 pedestrians added to mass", f"17.8/SQRT({R('dG')}*(1+0.7*{R('bw')}/2/{R('g1')}))", "Hz")

# ------------------------------------------------------------ Reactions
re_ = bk.sheet("Reactions", [40, 12, 12, 12, 12])
re_.row(["Load case (characteristic), kN", "A", "B", "C", "D"], HDR)
half = f"*{L_}/2"
for key, label, f in [("rG", "Permanent, vertical", R('g1') + half), ("rQ", "Pedestrian, vertical", R('q1') + half),
                      ("rS", "Snow, vertical", R('s1') + half), ("rW", "Wind vertical, loaded side (+/-)", R('wv') + half)]:
    re_.row([label] + ["=" + f] * 4, keys={2: key})
re_.row(["Wind transverse, horizontal Y", f"={R('Fy')}/2", 0, f"={R('Fy')}/2", 0], keys={2: "rY"})
re_.row(["Pedestrian longitudinal, X (A alone)", f"=2*{R('Qflk')}", 0, 0, 0], keys={2: "rX"})
re_.row(["Pedestrian longitudinal, Y couple", f"=2*{R('Qflk')}*{R('B')}/2/{R('L')}", 0, f"=-2*{R('Qflk')}*{R('B')}/2/{R('L')}", 0], keys={2: "rXY"})
re_.row(["Wind longitudinal, X (A alone)", f"=0.5*{R('Fy')}", 0, 0, 0], keys={2: "rWx"})
re_.row([])
re_.row(["Factored", "Value", "Unit"], HDR)
calc(re_, "Vmax", "Max vertical per bearing", "MAX(" + ",".join(R('w_' + k) for k in U) + f"){half}", "kN")
calc(re_, "V01", "ULS-01 vertical per bearing", R('w_U01') + half, "kN")
calc(re_, "Vmin", "Min vertical, ULS-06", R('w_U06') + half, "kN")
calc(re_, "VminEQU", "Min vertical, static equilibrium 0.95 G - 1.5 W", f"(0.95*{R('g1')}-1.5*{R('wv')}){half}", "kN")
calc(re_, "Hx", "Max horizontal X at A", f"MAX(1.35*{R('rX')},1.5*{R('rWx')}+0.54*{R('rX')})", "kN")
calc(re_, "Hy", "Max horizontal Y at A (and C)", f"MAX(1.5*{R('rY')}+0.54*{R('rXY')},{R('Hx')}*{R('B')}/2/{R('L')})", "kN")
calc(re_, "HxT", "X at A while transverse wind leads (ULS-02)", f"0.54*{R('rX')}", "kN")
calc(re_, "HyL", "Y at A while longitudinal force is largest", f"{R('Hx')}*{R('B')}/2/{R('L')}", "kN")
re_.row([])
re_.row(["Equivalent beam, one truss: x m", "V pedestrian kN", "M pedestrian kNm", "V ULS-02 kN", "M ULS-02 kNm"], HDR)
for i in range(9):
    r = re_.next()
    re_.row([i * 3, f"={R('q1')}*({L_}/2-A{r})", f"={R('q1')}*A{r}*({L_}-A{r})/2", f"={R('w_U02')}*({L_}/2-A{r})", f"={R('w_U02')}*A{r}*({L_}-A{r})/2"],
            keys={2: f"bVq{i}", 3: f"bMq{i}", 4: f"bVu{i}", 5: f"bMu{i}"})

# ------------------------------------------------------------ Robot comparison
rc = bk.sheet("RobotCompare", [52, 14, 14, 14, 10])
rc.row(["Quantity (model M1)", "Hand", "Robot", "Difference %", "Unit"], HDR)
for label, f, unit_ in [("Support reaction, pedestrian load", R('rQ'), "kN"), ("Support reaction, permanent load", R('rG'), "kN"),
                        ("TC-03 axial force, ULS-02 vertical", R('N_TC-03_U02'), "kN"), ("BC-04 axial force, ULS-02 vertical only", R('N_BC-04_U02'), "kN"),
                        ("DG-01 axial force, ULS-02 vertical", R('N_DG-01_U02'), "kN"), ("DG-02 axial force, ULS-02 vertical", R('N_DG-02_U02'), "kN"),
                        ("VT-01 axial force, ULS-02 vertical", R('N_VT-01_U02'), "kN"), ("Midspan deflection, permanent", R('dG'), "mm"),
                        ("Midspan deflection, pedestrian", R('dQ'), "mm"), ("First vertical frequency (estimate)", R('f1'), "Hz")]:
    r = rc.next()
    rc.row([label, "=" + f, In(""), f'=IF(C{r}="","",(C{r}-B{r})/B{r}*100)', unit_])
rc.row(["Enter Robot values in column C. Internal quality target for M1: difference within 5 percent."])


# ---------- evaluator needs In("") treated as empty ----------
def results():
    return {k: bk.value(k) for k in bk.keys if not k.endswith('.n')}


if __name__ == '__main__':
    out = sys.argv[1]
    vals = bk.formulas()
    res = results()
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(vals, open(os.path.join(here, "expected2.json"), "w"))
    json.dump(res, open(os.path.join(here, "results2.json"), "w"))
    bk.save(os.path.join(out, "ASTANA_24_BRIDGE", "02_MANUAL_CALCULATIONS", "A24_stage2_revA.xlsx"))
    print("formulas", sum(len(v) for v in vals.values()))
    for k in ["qfk", "g1", "q1", "s1", "Qflk", "Fy", "Mw", "Fz", "wz", "wot", "wecc", "wv"]:
        print(k, round(res[k], 3))
    for k in KEYS:
        print(k, "w", round(res['w_' + k], 3), "P", round(res['P_' + k], 2))
    print("sin cos", res['sin'], res['cos'], "chkB4", res['chkB4'])
    for m_ in MEMS:
        print(m_, round(res[m_], 4), " ".join(f"{k}={res[f'N_{m_}_{k}']:.1f}" for k in KEYS))
    for i in range(1, 9):
        print("plan", i, *(round(res[f"{p}{i}"], 3) for p in ("PL", "PW", "PD", "kL", "kR", "kD")), "BC U02", round(res[f"BCL{i}_U02"], 1), round(res[f"BCR{i}_U02"], 1))
    for i in range(1, 5):
        print("pat", i, *(round(res[f"{p}{i}"], 3) for p in ("x0_", "Ap", "An", "qp", "qn", "Vmax", "Vmin", "Na", "Nb")))
    print("qv", res['qv'], "Nvt", res['Nvt'])
    for k in ["N_TC", "N_BC", "N_DG1", "N_DGc", "N_DGt", "N_DG4rev", "N_VT", "N_LB", "BCWmin", "NuRd", "BCnetu", "c33"]:
        print(k, round(res[k], 3))
    for k in ["TCi", "D1", "Dc", "LB", "BCw"]:
        print(k, *(round(res[k + p], 3) for p in ("ct", "l", "lb", "phi", "chi", "pl", "R", "u")))
    for k in ["BCt", "Dt", "Vt"]:
        print(k, round(res[k + 'R'], 1), round(res[k + 'u'], 3))
    for k in ["delta", "Cd", "cc", "EIc", "Ncr", "half", "Lcr", "U_lb", "U_phi", "U_chi", "U_Nb", "U_u", "NcrS", "S_Nb", "S_u",
              "Fimp", "Fw", "amp", "FU", "MU", "MplV", "uPost", "MplQ", "uCG", "Mdeck"]:
        print(k, round(res[k], 5))
    for i in range(1, 13):
        print("opt", i, round(res.get(f"o{i}R", 0), 1), round(res[f"o{i}u"], 3))
    for k, s_ in SH.items():
        print(k, round(s_['A'], 2), round(s_['Iy']), round(s_['i'], 1), round(s_['Wpl'], 1), round(s_['mass'], 2))
    for k in ["PDmax", "HQ", "HW", "HxT", "HyL", "rXY", "nmem", "dG", "dQ", "dGch", "Ieq", "dGb", "dQb", "dlim", "dw", "dSLS", "f1", "f1p", "rG", "rQ", "rS", "rW", "rY", "rX", "rWx", "Vmax", "V01", "Vmin", "VminEQU", "Hy", "Hx"]:
        print(k, round(res[k], 3))
