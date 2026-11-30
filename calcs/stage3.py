"""ASTANA 24 - Stage 3 workbook: Robot input tables and result checks."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M
import solver3d as S
import study3 as T
from xl import Book, In, HDR, TITLE

here = os.path.dirname(os.path.abspath(__file__))
H2 = json.load(open(os.path.join(here, "results2.json")))
mdl, res = S.run()
smdl, slid = T.run_variant(T.slip)
L = {m[1]: math.dist(S.XYZ[m[4]], S.XYZ[m[5]]) for m in M.MEMBERS}
NO = {m[1]: m[0] for m in M.MEMBERS}
MARK = {m[0]: m for m in M.MEMBERS}


def ranges(nums):
    """Robot-style selection string: 1to8 17to22."""
    nums = sorted(nums)
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(str(nums[i]) if i == j else f"{nums[i]}to{nums[j]}")
        i = j + 1
    return " ".join(out)


bk = Book()
rd = bk.sheet("README", [20, 110], 0)
rd.row(["ASTANA 24 - Stage 3 Robot model: input and checks (revision A)"], TITLE)
for a, b in [("Status", "Study project, 2026-12-01. Nothing in this file was run in Robot. Expected values come from a separate Python frame solver."),
             ("Colours", "Yellow cells = enter your Robot results or tick marks. Differences and OK / CHECK are formulas."),
             ("Order", "Nodes, Bars, Sections > Loads > Combinations > ModelCheck > CheckLoads > CheckM1 > CheckM2 > CheckM2b"),
             ("Units", "Geometry m; forces kN; moments kNm; line loads kN/m; displacements mm."),
             ("Axes", "Global X along the span from bearing A, Y transverse (+ = left truss), Z up."),
             ("Signs", "Enter magnitudes (the check ignores the sign). Confirm tension or compression yourself: Robot's sign convention can differ from this project's."),
             ("Numbering", "Type or paste sheets Nodes and Bars so that numbers match. A DXF import numbers nodes and bars its own way, so supports, bar lists and checks would not match."),
             ("M2", "Chords continuous; diagonals, stringers and plan bracing pinned; posts rigid to cross girders about global X; slab is load only; linear static."),
             ("M2b", "M2 plus a free axial movement at one end of every stringer segment (slotted connection).")]:
    rd.row([a, b])

nd = bk.sheet("Nodes", [8, 10, 10, 10, 10, 22])
nd.row(["Node", "Label", "X m", "Y m", "Z m", "Support (global)"], HDR)
for n in M.NODES:
    nd.row([n[0], n[1], n[3] / 1000, n[4] / 1000, n[5] / 1000, n[6]])

REL = {"DG": ("Free Ry, Rz (local)", "Free Ry, Rz (local)"), "ST": ("Free Ry, Rz (local)", "Free Ry, Rz (local)"),
       "LB": ("Free Ry, Rz (local)", "Free Ry, Rz (local)"),
       "VT": ("Free only the rotation about the local axis parallel to global Y", "Free both bending rotations (local Ry, Rz)")}
br = bk.sheet("Bars", [7, 11, 8, 8, 16, 12, 52, 40])
br.row(["Bar", "Mark", "Node i", "Node j", "Section", "Material", "Release at node i (torsion stays fixed)", "Release at node j"], HDR)
for m in M.MEMBERS:
    rel = REL.get(m[1][:2], ("none", "none"))
    br.row([m[0], m[1], m[4], m[5], M.SEC[m[3]]['name'], "S355", rel[0], rel[1]])

se = bk.sheet("Sections", [8, 18, 22, 10, 12, 12, 12, 10])
se.row(["ID", "Profile", "Bar numbers", "A cm2", "Iy cm4", "Iz cm4", "J cm4", "kg/m"], HDR)
for key, s in M.SEC.items():
    se.row([key, s['name'], ranges([m[0] for m in M.MEMBERS if m[3] == key]), round(s['A'], 2), round(float(s['Iy']), 1),
            round(float(s['Iz']), 1), round(S.J_CM4[key], 1), s['mass']])
se.row(["Compare with the Robot catalogue. IPE: Iy is the strong axis and must resist vertical bending (web vertical)."])

# ------------------------------------------------------------ Loads
ld = bk.sheet("Loads", [8, 44, 48, 10, 12, 60])
ld.row(["Case", "Name", "Bar numbers", "Direction", "kN/m", "Note"], HDR)
NOTES = {"LC6AP": "Bottom chord Z values form the couple that restores the Stage 2 overturning moment",
         "LC6AM": "Mirror of LC6AP", "LC6DP": "Resultant at Y = +0.895 m; no load on stringer 3",
         "LC6DM": "Resultant at Y = -0.895 m; no load on stringer 1", "LC6UP": "Resultant at Y = -0.895 m; no load on stringer 1"}
for key, name, fn in S.CASES:
    kw = fn()
    if key == "LC01":
        ld.row([key, name, ranges([m[0] for m in M.MEMBERS]), "-Z", "auto", "Robot self-weight on the whole structure, coefficient 1.10"])
        continue
    if 'dT' in kw:
        ld.row([key, name, ranges([m[0] for m in M.MEMBERS]), "-", "", f"Uniform temperature change {kw['dT']:+.1f} K on all bars"])
        continue
    if 'nodal' in kw:
        for n, v in kw['nodal'].items():
            ld.row([key, name, f"node {n}", "+Y" if v[1] > 0 else "-Y", abs(v[1]), "Nodal force in kN. Test case only: not in any combination"])
        continue
    groups = {}
    for mk, w in kw['udl'].items():
        for ax in range(3):
            if w[ax]:
                groups.setdefault((ax, w[ax]), []).append(NO[mk])
    for (ax, v), bars in sorted(groups.items()):
        ld.row([key, name, ranges(bars), ("+" if v > 0 else "-") + "XYZ"[ax], abs(v), NOTES.get(key, "Uniform load in global axes")])

lcs = [c[0] for c in S.CASES if c[0] != "T1"]
cb = bk.sheet("Combinations", [12, 32] + [8] * len(lcs))
cb.row(["Combination", "Description"] + lcs, HDR)
for key, name, parts in S.COMBOS:
    d = dict((c, f) for c, f in parts)
    cb.row([key, name] + [d.get(c, "") for c in lcs])
cb.row(["Enter as manual combinations (linear). Temperature combinations are omitted: M2 gives no force from uniform temperature."])

mc = bk.sheet("ModelCheck", [6, 100, 12, 30])
mc.row(["No.", "Check before reading any result", "Done?", "Comment"], HDR)
for i, text in enumerate([
        "Exactly 59 nodes and 126 bars. More means bars were intersected: the plan bracing crosses the stringer lines but is NOT connected there.",
        "No duplicate nodes or bars; Robot structure verification reports no errors.",
        "Sections assigned as in sheet Sections; steel S355 with E = 210000 MPa.",
        "IPE cross girders and stringers shown in 3D with webs vertical.",
        "Releases exactly as in sheet Bars; chords and cross girders have none.",
        "Post local axes displayed; bottom release is about the local axis parallel to global Y.",
        "Supports: 101 UX UY UZ; 109 UY UZ; 201 and 209 UZ only; all rotations free.",
        "Self-weight appears only in LC01 (factor 1.10). LC02 does not contain steel weight.",
        "Calculation ends without instability or mechanism warnings."], 1):
    mc.row([i, text, In(""), In("")])


def check_sheet(name, head_note, rows):
    sh = bk.sheet(name, [56, 12, 12, 12, 12, 10, 8])
    sh.row(["Quantity (enter magnitude)", "Expected", "Robot", "Difference %", "Allowed +/-", "Status", "Unit"], HDR)
    for label, exp, pct, floor, unit in rows:
        if label is None:
            sh.row([exp])
            continue
        r = sh.next()
        diff = f'=IF(C{r}="","",(ABS(C{r})-B{r})/B{r}*100)' if exp else ""
        sh.row([label, round(exp, 3), In(""), diff, round(max(pct * exp, floor), 3),
                f'=IF(C{r}="","",IF(ABS(ABS(C{r})-B{r})<=E{r},"OK","CHECK"))', unit])
    sh.row([head_note])
    return sh


# ------------------------------------------------------------ load totals
rows = []
for key, name, fn in S.CASES:
    if key == "T1":
        continue
    tot = S.case_total(fn)
    nz = False
    for a in range(3):
        if abs(tot[a]) > 0.05:
            nz = True
            rows.append((f"{key} {name}: sum of reactions F{'XYZ'[a]}", abs(tot[a]), 0.01, 0.3, "kN"))
    if not nz:
        rows.append((f"{key} {name}: largest support reaction", 0.0, 0, 0.5, "kN"))
check_sheet("CheckLoads", "Do this first. A wrong total means a wrong load value, a missed bar or self-weight counted twice. LC01 may differ slightly if catalogue masses differ.", rows)

# ------------------------------------------------------------ M1
rows = [(None, "M1: left truss only, all pins, loads at nodes 101-109, support 101 UX UZ, support 109 UZ, self-weight OFF.", 0, 0, ""),
        (None, f"Loads per node (end nodes half): G = {H2['P_G']:.2f} kN; Q = {H2['P_Q']:.2f} kN; ULS-02 = {H2['P_U02']:.2f} kN.", 0, 0, "")]
for label, key, unit in [("Reaction, case Q", "rQ", "kN"), ("Reaction, case G", "rG", "kN"), ("TC-L-03 axial force, ULS-02 (compression)", "N_TC-03_U02", "kN"),
                         ("BC-L-04 axial force, ULS-02 (tension)", "N_BC-04_U02", "kN"), ("DG-L-01 axial force, ULS-02 (compression)", "N_DG-01_U02", "kN"),
                         ("DG-L-02 axial force, ULS-02 (tension)", "N_DG-02_U02", "kN"), ("VT-L-01 axial force, ULS-02 (tension)", "N_VT-01_U02", "kN"),
                         ("Node 105 vertical displacement, case G", "dG", "mm"), ("Node 105 vertical displacement, case Q", "dQ", "mm")]:
    rows.append((label, abs(H2[key]), 0.05, 0.0, unit))
check_sheet("CheckM1", "Project target for M1: within 5 percent of the Stage 2 hand values.", rows)


# ------------------------------------------------------------ M2
def N(r, combo, mark):
    f = S.forces(r[combo], mark, L[mark])
    return abs(f['N'])


def Mmax(r, combo, mark, ax):
    return abs(S.forces(r[combo], mark, L[mark], 49)[ax])


def Rn(r, combo, node, d):
    return abs(r[combo]['R'][(node, d)])


def U(r, combo, node, d):
    return abs(r[combo]['u'][node][d]) * 1000


def force_rows(r):
    out = []
    for combo, mk, kind in [("ULS-02P", "TC-L-04", "compression"), ("ULS-02P", "BC-L-03", "tension"), ("ULS-02M", "BC-R-04", "tension"),
                            ("ULS-02P", "DG-L-01", "compression"), ("ULS-02P", "DG-L-02", "tension"), ("ULS-02M", "DG-R-06", "compression"),
                            ("ULS-02M", "VT-R-01", "tension"), ("ULS-02M", "LB-01", "tension"), ("ULS-02P", "LB-08", "compression"),
                            ("ULS-02M", "ST3-04", "tension")]:
        v = N(r, combo, mk)
        out.append((f"{combo}: {mk} (bar {NO[mk]}) axial force, {kind}", v, 0.03, 2.0, "kN"))
    return out


c_cg = "CG-06b"
t4 = {s: T.tc_check(res, "ULS-02P", "L") for s in "L"}['L']
vert = S.rayleigh(mdl, 2)
lat = S.rayleigh(mdl, 1)
rows = [(None, "Reactions", 0, 0, "")]
for label, combo, node, d in [("PERM: node 101 FZ", "PERM", 101, 2), ("LC03: node 101 FZ", "LC03", 101, 2), ("ULS-02P: node 101 FZ (largest)", "ULS-02P", 101, 2),
                              ("ULS-06: node 201 FZ (smallest, still downward bearing load)", "ULS-06", 201, 2), ("ULS-02P: node 109 FY", "ULS-02P", 109, 1),
                              ("ULS-02M: node 101 FY", "ULS-02M", 101, 1), ("ULS-02X: node 101 FX", "ULS-02X", 101, 0)]:
    rows.append((label, Rn(res, combo, node, d), 0.03, 1.0, "kN"))
rows.append((None, "Axial forces", 0, 0, ""))
rows += force_rows(res)
rows.append((None, "Bending moments: largest value along the bar", 0, 0, ""))
for label, combo, mk, ax in [("ULS-01W: CG-06b moment in the vertical plane", "ULS-01W", c_cg, "My"),
                             ("ULS-02P: CG-02d moment in the horizontal plane", "ULS-02P", "CG-02d", "Mz"),
                             ("ULS-02M: ST3-01 moment in the vertical plane", "ULS-02M", "ST3-01", "My"),
                             ("ULS-02P: VT-R-04 post moment about global X, at the bottom", "ULS-02P", "VT-R-04", "Mz"),
                             ("T1: VT-L-04 post moment about global X, at the bottom", "T1", "VT-L-04", "Mz"),
                             ("ULS-01W: BC-R-01 moment in the horizontal plane", "ULS-01W", "BC-R-01", "Mz")]:
    rows.append((f"{label} (bar {NO[mk]})", Mmax(res, combo, mk, ax), 0.10, 0.2 if combo == "T1" else 0.5, "kNm"))
rows.append((None, "Displacements", 0, 0, ""))
for label, combo, node, d in [("PERM: node 105 UZ (truss, midspan)", "PERM", 105, 2), ("PERM: node 405 UZ (deck centre)", "PERM", 405, 2),
                              ("LC03: node 105 UZ", "LC03", 105, 2), ("ULS-02P: node 224 UY (top chord sway)", "ULS-02P", 224, 1),
                              ("T1: node 124 UY (U-frame test)", "T1", 124, 1), ("LC8P: node 109 UX", "LC8P", 109, 0),
                              ("LC8P: node 201 UY", "LC8P", 201, 1), ("LC8M: node 109 UX", "LC8M", 109, 0)]:
    rows.append((label, U(res, combo, node, d), 0.05, 0.1, "mm"))
rows.append(("LC8P: largest bar axial force (must be zero)", 0.0, 0, 1.0, "kN"))
rows.append((None, "Buckling and modes (estimates, wider bands)", 0, 0, ""))
rows.append(("ULS-02P: first critical load factor, top chord sway", t4['alpha'], 0.20, 0, "-"))
rows.append(("Modal: total mass", (87.35 + 400.8) / 9.81, 0.03, 0, "t"))
rows.append(("Modal: first mainly vertical frequency", vert[0], 0.15, 0, "Hz"))
rows.append(("Modal: first mainly lateral or torsional frequency", lat[0], 0.25, 0, "Hz"))
rows.append((None, "The two frequencies are static-shape estimates, likely on the high side. Report a lateral or torsional mode below 2.5 Hz even if the row says OK.", 0, 0, ""))
check_sheet("CheckM2", "Allowed differences are project choices: forces 3 %, moments 10 %, displacements 5 %. A CHECK means find the cause; do not change a value just to match.", rows)

rows = [(None, "M2b = M2 with local UX also released at node j of every stringer bar. Rerun, then enter results.", 0, 0, "")]
rows += force_rows(slid)[:-1]
rows.append(("ULS-02P: CG-02d moment in the horizontal plane (small: stringers no longer pull on it)", Mmax(slid, "ULS-02P", "CG-02d", "Mz"), 0.10, 1.0, "kNm"))
rows.append(("PERM: node 105 UZ", U(slid, "PERM", 105, 2), 0.05, 0.1, "mm"))
rows.append(("LC03: node 105 UZ", U(slid, "LC03", 105, 2), 0.05, 0.1, "mm"))
check_sheet("CheckM2b", "Design each member for the larger of M2 and M2b until the stringer connection is fixed in Stage 4.", rows)

if __name__ == '__main__':
    out = sys.argv[1]
    vals = bk.formulas()
    json.dump(vals, open(os.path.join(here, "expected3.json"), "w"))
    path = os.path.join(out, "ASTANA_24_BRIDGE", "03_ROBOT_ANALYSIS", "A24_stage3_robot_revA.xlsx")
    bk.save(path)
    print("formulas", sum(len(v) for v in vals.values()), os.path.getsize(("\\\\?\\" if os.name == "nt" else "") + os.path.abspath(path)))
    for sh in bk.sheets:
        if sh.name.startswith("Check") or sh.name in ("Loads", "Sections", "Combinations"):
            print("==", sh.name)
            for cells, _ in sh.rows:
                if sh.name.startswith("Check"):
                    print("  ", cells[0], "|", cells[1] if len(cells) > 1 else "", "|", cells[4] if len(cells) > 4 else "")
                else:
                    print("  ", " | ".join(str(c) for c in cells))
    print("vert", vert, "lat", lat, "alpha", t4)
