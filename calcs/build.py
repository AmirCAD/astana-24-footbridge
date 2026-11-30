"""Writes the Stage 1 input workbook (.xlsx, stdlib only) and the 3D wireframe (.dxf)."""
import os, sys, zipfile, math
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import *

OUT = sys.argv[1]
LONG = lambda p: "\\\\?\\" + os.path.abspath(p) if os.name == 'nt' else p

HDR, INP, CALC, NUM, TITLE, TXT = 1, 2, 3, 4, 5, 0


def col(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


class F:  # formula with cached value
    def __init__(self, f, v):
        self.f, self.v = f, v


class In:  # editable input
    def __init__(self, v):
        self.v = v


class Sheet:
    def __init__(self, name, widths, freeze=1):
        self.name, self.widths, self.rows, self.freeze = name, widths, [], freeze

    def row(self, cells, style=None):
        self.rows.append((cells, style))
        return len(self.rows)

    def xml(self):
        out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
               '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">']
        if self.freeze:
            out.append(f'<sheetViews><sheetView workbookViewId="0"><pane ySplit="{self.freeze}" topLeftCell="A{self.freeze+1}" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>')
        out.append('<cols>' + ''.join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(self.widths, 1)) + '</cols><sheetData>')
        for r, (cells, style) in enumerate(self.rows, 1):
            out.append(f'<row r="{r}">')
            for c, v in enumerate(cells, 1):
                ref = f"{col(c)}{r}"
                if v is None or v == "":
                    continue
                if isinstance(v, F):
                    s = style if style is not None else CALC
                    if isinstance(v.v, str):
                        out.append(f'<c r="{ref}" s="{s}" t="str"><f>{escape(v.f)}</f><v>{escape(v.v)}</v></c>')
                    else:
                        out.append(f'<c r="{ref}" s="{s}"><f>{escape(v.f)}</f><v>{v.v!r}</v></c>')
                    continue
                s = style
                if isinstance(v, In):
                    v, s = v.v, INP
                if isinstance(v, str):
                    out.append(f'<c r="{ref}" s="{s or 0}" t="inlineStr"><is><t xml:space="preserve">{escape(v)}</t></is></c>')
                else:
                    if s is None:
                        s = 0 if isinstance(v, int) else NUM
                    out.append(f'<c r="{ref}" s="{s}"><v>{v!r}</v></c>')
            out.append('</row>')
        out.append('</sheetData></worksheet>')
        return ''.join(out)


STYLES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<numFmts count="1"><numFmt numFmtId="164" formatCode="#,##0.00"/></numFmts>
<fonts count="4"><font><sz val="10"/><name val="Calibri"/></font><font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
<font><sz val="10"/><color rgb="FF0000FF"/><name val="Calibri"/></font><font><b/><sz val="13"/><name val="Calibri"/></font></fonts>
<fills count="4"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FF1F3A5F"/></patternFill></fill><fill><patternFill patternType="solid"><fgColor rgb="FFFFF4CC"/></patternFill></fill></fills>
<borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs>
<cellXfs count="6"><xf/><xf fontId="1" fillId="2" applyFont="1" applyFill="1"/><xf numFmtId="0" fontId="2" fillId="3" applyFont="1" applyFill="1"/>
<xf numFmtId="164" applyNumberFormat="1"/><xf numFmtId="164" applyNumberFormat="1"/><xf fontId="3" applyFont="1"/></cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>'''

sheets = []

# ---- README
rd = Sheet("README", [22, 90], 0)
rd.row(["ASTANA 24 - Stage 1 input data"], TITLE)
for k, v in [("Status", "Preliminary study project, revision A, 2026-11-30, updated: bearing B free in X and Y. Not for construction."),
             ("Colours", "Yellow cell with blue text = editable input. Other numbers are formulas or model data."),
             ("Units", "Geometry mm; forces kN; line loads kN/m; area loads kN/m2; section A cm2, I cm4; mass kg."),
             ("Axes", "X along span (0 at fixed end), Y transverse (+ = left truss), Z up (0 = bottom chord axis)."),
             ("Linking", "Inputs, Members and Quantities are linked by formulas. LoadCases, NodalLoads_2D and Combinations are values taken at revision A: re-check them if inputs change."),
             ("Sections", "Preliminary. Properties of SHS computed from EN 10210-2 geometry; IPE from section tables. Verify against supplier tables.")]:
    rd.row([k, v])
sheets.append(rd)

# ---- Inputs (cells referenced by key)
inp = Sheet("Inputs", [16, 44, 10, 13, 10, 70])
sheets.append(inp)
inp.row(["Group", "Parameter", "Symbol", "Value", "Unit", "Source / status"], HDR)
REF = {}


def I(group, key, label, sym, val, unit, src, formula=None):
    if formula is None:
        v = In(val)
    else:
        v = F(formula.format(**REF), val)
    r = inp.row([group, label, sym, v, unit, src])
    REF[key] = f"D{r}"


I("Geometry", "L", "Span between bearing axes", "L", P['L'], "m", "Brief")
I("Geometry", "n", "Number of panels", "n", P['n'], "-", "Brief")
I("Geometry", "a", "Panel length", "a", a, "m", "L/n", "{L}/{n}")
I("Geometry", "h", "Truss height, chord axis to chord axis", "h", P['h'], "m", "Brief")
I("Geometry", "B", "Truss centre spacing", "B", P['B'], "m", "Design Basis decision")
I("Geometry", "bw", "Clear walkway width", "b_w", P['bw'], "m", "Brief")
I("Geometry", "bs", "Deck slab width", "b_s", P['bs'], "m", "Design Basis decision")
I("Dead", "ts", "Slab thickness", "t", P['ts'], "m", "Preliminary; cover check in Stage 4")
I("Dead", "gc", "Unit weight of reinforced concrete", "gamma_c", P['gc'], "kN/m3", "EN 1991-1-1")
I("Dead", "surf", "Surfacing + waterproofing", "g_surf", P['surf'], "kN/m2", "Assumed")
I("Dead", "par", "Parapet, per side", "g_par", P['par'], "kN/m", "Assumed")
I("Dead", "serv", "Lighting and cables, per side", "g_serv", P['serv'], "kN/m", "Assumed")
I("Dead", "misc", "Miscellaneous permanent", "g_misc", P['misc'], "kN/m", "Assumed")
I("Dead", "conn", "Steel allowance for joints", "-", P['conn'], "-", "Assumed")
r_gsteel = len(inp.rows) + 1
inp.row([])  # placeholder, filled after Quantities rows are known
REF['gsteel'] = f"D{r_gsteel}"
I("Dead", "gslab", "Slab", "G3", g_slab, "kN/m", "t x b_s x gamma_c", "{ts}*{bs}*{gc}")
I("Dead", "gsdl", "Superimposed dead load, whole bridge", "G3-G7", g_sdl, "kN/m", "slab + surfacing + parapets + services + misc",
  "{gslab}+{surf}*{bs}+2*{par}+2*{serv}+{misc}")
I("Dead", "gtot", "Total permanent load, whole bridge", "g_k", g_tot, "kN/m", "G1-G7", "{gsteel}+{gsdl}")
I("Pedestrian", "qfk", "Uniform load, global (L = span)", "q_fk", qfk, "kN/m2", "NTP RK 01-02.1-2012 cl. 6.1.2",
  "MIN(5,MAX(2.5,2+120/({L}+30)))")
I("Pedestrian", "Q", "Total on walkway", "Q_ped", Qped, "kN", "q_fk x b_w x L", "{qfk}*{bw}*{L}")
I("Pedestrian", "q1", "Per truss", "q_1", q_deck / 2, "kN/m", "symmetric", "{qfk}*{bw}/2")
I("Pedestrian", "R1", "Reaction per bearing from q_1", "R", qfk * P['bw'] * P['L'] / 4, "kN", "qL/2", "{q1}*{L}/2")
I("Pedestrian", "M1", "Equivalent beam moment per truss", "M", q_deck / 2 * P['L'] ** 2 / 8, "kNm", "qL^2/8", "{q1}*{L}^2/8")
I("Pedestrian", "Qfwk", "Concentrated load, 0.10 x 0.10 m", "Q_fwk", P['Fped_conc'], "kN", "NTP cl. 6.1.3")
I("Pedestrian", "Qh", "Longitudinal force at deck level", "Q_flk", Qh, "kN", "NTP cl. 6.2: 10% of total uniform load", "0.1*{Q}")
I("Snow", "sk", "Ground snow load, region III", "s_k", P['sk'], "kN/m2", "NTP RK 01-01-3.1 as quoted in Astana project docs; verify")
I("Snow", "mu", "Shape coefficient", "mu", P['mu'], "-", "Preliminary; drifting between trusses open")
I("Snow", "s", "Snow on deck (Ce = Ct = 1)", "s", snow, "kN/m2", "mu x s_k", "{mu}*{sk}")
I("Wind", "vb", "Basic wind velocity, region IV", "v_b", P['vb'], "m/s", "NTP RK 01-01-4.1 as quoted in Astana project docs; verify")
I("Wind", "rho", "Air density", "rho", P['rho_air'], "kg/m3", "EN 1991-1-4 recommended")
I("Wind", "z", "Reference height", "z_e", P['z'], "m", "Assumed: top chord about 8 m above road")
I("Wind", "z0", "Roughness length, terrain II", "z_0", P['z0'], "m", "EN 1991-1-4 Table 4.1")
I("Wind", "cr", "Roughness factor", "c_r", cr, "-", "0.19 ln(z/z0)", "0.19*LN({z}/{z0})")
I("Wind", "Iv", "Turbulence intensity", "I_v", Iv, "-", "1/ln(z/z0)", "1/LN({z}/{z0})")
I("Wind", "qp", "Peak velocity pressure", "q_p", qp, "kN/m2", "(1+7Iv) 0.5 rho vm^2",
  "(1+7*{Iv})*0.5*{rho}*({cr}*{vb})^2/1000")
I("Temperature", "Tmin", "Minimum shade air temperature", "T_min", P['Tmin'], "degC", "NTP RK 01-01-5.1-2013 Table B.1")
I("Temperature", "Tmax", "Maximum shade air temperature (envelope)", "T_max", P['Tmax'], "degC",
  "Project choice: absolute max, SP RK 2.04-01-2017 (Table B.1 gives 29.5)")
I("Temperature", "T0", "Installation temperature", "T_0", P['T0'], "degC", "Assumed")
I("Temperature", "Temin", "Min uniform bridge temperature, deck type 1", "Te_min", Te_min, "degC", "T_min - 3", "{Tmin}-3")
I("Temperature", "Temax", "Max uniform bridge temperature, steel truss", "Te_max", Te_max, "degC", "T_max + 16 - 3", "{Tmax}+16-3")
I("Temperature", "S", "Bearing setting margin (T0 not controlled)", "S", P['S'], "K", "NTP RK 01-01-5.1 cl. 9.4.5")
I("Temperature", "al", "Coefficient of thermal expansion", "alpha", P['alpha'], "1/K", "EN 1993-1-1")
I("Temperature", "dexp", "Bearing movement, expansion", "d_exp", mv_exp, "mm", "alpha L (Te_max - T0 + S)",
  "{al}*{L}*1000*({Temax}-{T0}+{S})")
I("Temperature", "dcon", "Bearing movement, contraction", "d_con", mv_con, "mm", "alpha L (T0 - Te_min + S)",
  "{al}*{L}*1000*({T0}-{Temin}+{S})")
for m_ in [("Steel", "E", "Modulus of elasticity", "E", 210000, "MPa"), ("Steel", "G", "Shear modulus", "G", 81000, "MPa"),
           ("Steel", "nu", "Poisson ratio", "nu", 0.3, "-"), ("Steel", "rho_s", "Density", "rho", 7850, "kg/m3"),
           ("Steel", "fy", "Yield strength, t <= 16 mm (345 for 16-40)", "f_y", 355, "MPa"),
           ("Steel", "fu", "Ultimate strength", "f_u", 470, "MPa"),
           ("Concrete", "fck", "C35/45 cylinder strength", "f_ck", 35, "MPa"), ("Concrete", "Ecm", "C35/45 modulus", "E_cm", 34000, "MPa"),
           ("Rebar", "fyk", "B500B", "f_yk", 500, "MPa"),
           ("Partial", "gM0", "Cross-section resistance", "gM0", 1.00, "-"), ("Partial", "gM1", "Member buckling (bridges)", "gM1", 1.10, "-"),
           ("Partial", "gM2", "Net section, bolts, welds", "gM2", 1.25, "-"), ("Partial", "gc_", "Concrete", "gC", 1.5, "-"),
           ("Partial", "gs_", "Reinforcement", "gS", 1.15, "-")]:
    I(m_[0], m_[1], m_[2], m_[3], m_[4], m_[5], "EN 1993-1-1 / 1993-2 / 1992-1-1; confirm national annex")

# ---- Sections
sec = Sheet("Sections", [8, 18, 12, 8, 8, 8, 10, 10, 10, 10, 12])
sheets.append(sec)
sec.row(["ID", "Profile", "Standard", "h mm", "b mm", "t mm", "A cm2", "Iy cm4", "Iz cm4", "i_min mm", "mass kg/m"], HDR)
SROW = {}
for k, s in SEC.items():
    imin = s['i']
    SROW[k] = sec.row([k, s['name'], s['std'], s['h'], s['b'], s['t'], round(s['A'], 2), round(float(s['Iy']), 1),
                       round(float(s['Iz']), 1), round(imin, 1), In(round(s['mass'], 2))])

# ---- Nodes
nd = Sheet("Nodes", [10, 10, 8, 10, 10, 10, 18])
sheets.append(nd)
nd.row(["Node", "Label", "Line", "X mm", "Y mm", "Z mm", "Bearing"], HDR)
NROW = {}
for n_ in NODES:
    NROW[n_[0]] = nd.row(list(n_[:3]) + [n_[3], n_[4], n_[5], n_[6]])

# ---- Members
mb = Sheet("Members", [7, 11, 24, 9, 17, 8, 8, 11, 10, 11, 48])
sheets.append(mb)
mb.row(["Bar", "Mark", "Group", "Sec ID", "Profile", "Node i", "Node j", "Length mm", "Material", "Mass kg", "End condition (3D model)"], HDR)
for m in MEMBERS:
    r = len(mb.rows) + 1
    ri, rj = NROW[m[4]], NROW[m[5]]
    ln = length(m)
    mat = "S355J2H" if m[3] not in ('CG', 'ST') else "S355J2+N"
    s = SEC[m[3]]
    smass = round(s['mass'], 2)
    mb.row([m[0], m[1], m[2], m[3], F(f"Sections!B{SROW[m[3]]}", s['name']), m[4], m[5],
            F(f"SQRT((Nodes!D{rj}-Nodes!D{ri})^2+(Nodes!E{rj}-Nodes!E{ri})^2+(Nodes!F{rj}-Nodes!F{ri})^2)", ln),
            mat, F(f"H{r}/1000*Sections!K{SROW[m[3]]}", ln / 1000 * smass), m[6]])
nm = len(mb.rows)

# ---- Quantities
qt = Sheet("Quantities", [26, 8, 18, 8, 12, 12])
sheets.append(qt)
qt.row(["Group", "Sec ID", "Profile", "Count", "Length m", "Mass kg"], HDR)
tot_c = tot_l = tot_m = 0
for (g, s), v in QTY.items():
    r = len(qt.rows) + 1
    crit = f"Members!$C$2:$C${nm},A{r},Members!$D$2:$D${nm},B{r}"
    mass = v[1] * round(SEC[s]['mass'], 2)
    tot_c += v[0]; tot_l += v[1]; tot_m += mass
    qt.row([g, s, SEC[s]['name'], F(f"COUNTIFS({crit})", v[0]),
            F(f"SUMIFS(Members!$H$2:$H${nm},{crit})/1000", v[1]), F(f"SUMIFS(Members!$J$2:$J${nm},{crit})", mass)])
last = len(qt.rows)
rt = qt.row(["TOTAL (without joints, deck, parapets)", "", "", F(f"SUM(D2:D{last})", tot_c), F(f"SUM(E2:E{last})", tot_l), F(f"SUM(F2:F{last})", tot_m)])
gs_val = tot_m * (1 + P['conn']) * 9.81 / 1000 / P['L']
inp.rows[r_gsteel - 1] = (["Dead", "Steel self-weight incl. joint allowance", "G1+G2",
                           F(f"Quantities!F{rt}*(1+{REF['conn']})*9.81/1000/{REF['L']}", gs_val), "kN/m", "from Quantities"], None)

# ---- Supports
sp = Sheet("Supports", [8, 8, 34, 6, 6, 6, 6, 6, 6])
sheets.append(sp)
sp.row(["Bearing", "Node", "Type", "UX", "UY", "UZ", "RX", "RY", "RZ"], HDR)
for b, node, t, u in [("A", ID['L-B0'], "Fixed", (1, 1, 1)), ("B", ID['R-B0'], "Free sliding", (0, 0, 1)),
                      ("C", ID['L-B8'], "Guided, free in X", (0, 1, 1)), ("D", ID['R-B8'], "Free sliding", (0, 0, 1))]:
    sp.row([b, node, t] + list(u) + [0, 0, 0])
sp.row(["1 = restrained, 0 = free"])

# ---- Load cases
lc = Sheet("LoadCases", [8, 30, 34, 12, 8, 70])
sheets.append(lc)
lc.row(["LC", "Name", "Applied to", "Value", "Unit", "Note"], HDR)
w_s = lambda q, t: round(q * t, 3)
gsa = P['ts'] * P['gc'] + P['surf']
for row in [
    ("LC01", "Steel self-weight", "All bars (automatic)", 1.10, "factor", "Robot self-weight x 1.10 for joints. Do not add G1/G2 again in LC02."),
    ("LC02", "Superimposed dead", "Stringers S1 and S3, -Z", round(gsa * 1.0 + P['par'] + P['serv'] + P['misc'] / 3, 3), "kN/m", "Slab + surfacing 1.0 m strip, parapet, services, misc/3"),
    ("LC02", "Superimposed dead", "Stringer S2, -Z", round(gsa * 1.2 + P['misc'] / 3, 3), "kN/m", "Slab + surfacing 1.2 m strip, misc/3"),
    ("LC03", "Pedestrian uniform (gr1)", "Stringers S1 and S3, -Z", w_s(qfk, 0.9), "kN/m", "Load adverse lengths only for pattern cases"),
    ("LC03", "Pedestrian uniform (gr1)", "Stringer S2, -Z", w_s(qfk, 1.2), "kN/m", "For stringers and cross girders alone use q = 5.0 kN/m2"),
    ("LC04", "Concentrated Qfwk", "Any deck position", 10.0, "kN", "Local checks only; not combined with LC03"),
    ("LC05", "Horizontal Qflk (gr1)", "Each stringer, +X and -X", round(Qh / P['L'] / 3, 3), "kN/m", "Acts together with LC03"),
    ("LC06a", "Wind transverse, +Y and -Y", "Windward top chord", round(0.45 * qp * area_truss * CF_T / 18, 3), "kN/m", "Mirror values for opposite wind"),
    ("LC06a", "Wind transverse", "Windward bottom chord", round((0.55 * qp * area_truss * CF_T + qp * (area_deck * CF_D + area_par * CF_T)) / 24, 3), "kN/m", "Includes deck edge and parapet"),
    ("LC06a", "Wind transverse", "Leeward top chord", round(0.45 * qp * area_truss * CF_T * SHIELD / 18, 3), "kN/m", "Shielding 0.8 assumed"),
    ("LC06a", "Wind transverse", "Leeward bottom chord", round((0.55 * qp * area_truss * CF_T * SHIELD + qp * area_par * CF_T * SHIELD) / 24, 3), "kN/m", ""),
    ("LC06b", "Wind longitudinal", "Both bottom chords, +/-X", round(Fwx / 48, 3), "kN/m", "50% of transverse total (truss bridge)"),
    ("LC06c", "Wind vertical, +/-Z", "Stringers S1 and S3", round(Fwz / 24 / 3.2, 3), "kN/m", "c_fz = +/-0.9 on deck plan area"),
    ("LC06c", "Wind vertical, +/-Z", "Stringer S2", round(Fwz / 24 * 1.2 / 3.2, 3), "kN/m", ""),
    ("LC07", "Snow", "Stringers S1 and S3, -Z", w_s(snow, 1.0), "kN/m", "Drift case still open"),
    ("LC07", "Snow", "Stringer S2, -Z", w_s(snow, 1.2), "kN/m", ""),
    ("LC08+", "Temperature rise", "All steel bars", round(dT_exp, 1), "K", "Te_max - T0"),
    ("LC08-", "Temperature fall", "All steel bars", -round(dT_con, 1), "K", "T0 - Te_min"),
    ("LC09", "Seismic", "-", 0, "-", "Not applied: Astana reported non-seismic (SP RK 2.03-30-2017); verify"),
    ("LC10", "Vehicle impact on superstructure", "Soffit", 0, "kN", "Zero only if soffit clearance >= 6.0 m (open decision)"),
    ("LC11", "Construction load", "Deck area", 1.0, "kN/m2", "Assumed; staging defined in Stage 4"),
]:
    lc.row(list(row))

# ---- Nodal loads for 2D check
nl = Sheet("NodalLoads_2D", [8, 10, 14, 14, 18])
sheets.append(nl)
nl.row(["Node", "Label", "Gk kN (-Z)", "qk kN (-Z)", "1.35Gk+1.35qk kN"], HDR)
for i in range(9):
    r = len(nl.rows) + 1
    k = 0.5 if i in (0, 8) else 1.0
    nl.row([ID[f"L-B{i}"], f"L-B{i}",
            F(f"Inputs!{REF['gtot']}/2*Inputs!{REF['a']}*{k}", g_tot / 2 * a * k),
            F(f"Inputs!{REF['q1']}*Inputs!{REF['a']}*{k}", q_deck / 2 * a * k),
            F(f"1.35*(C{r}+D{r})", 1.35 * (g_tot / 2 + q_deck / 2) * a * k)])
nl.row(["2D model: left truss only, pin joints. Support node B0: UX, UZ. Support node B8: UZ."])

# ---- Combinations
cb = Sheet("Combinations", [11, 34, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 52])
sheets.append(cb)
cb.row(["Combo", "Description", "LC01", "LC02", "LC03", "LC04", "LC05", "LC06", "LC07", "LC08", "LC10", "LC11", "Note"], HDR)
G = 1.35
for c in [
    ("ULS-01", "gr1 leading", G, G, 1.35, 0, 1.35, 0, 0, 0, 0, 0, "Full and pattern loading"),
    ("ULS-01T", "gr1 leading + temperature", G, G, 1.35, 0, 1.35, 0, 0, 0.9, 0, 0, "1.5 x 0.6"),
    ("ULS-01W", "gr1 leading + wind", G, G, 1.35, 0, 1.35, 0.45, 0, 0, 0, 0, "1.5 x 0.3"),
    ("ULS-02", "Wind leading", G, G, 0.54, 0, 0.54, 1.5, 0, 0, 0, 0, "gr1: 1.35 x 0.4"),
    ("ULS-03", "Temperature leading", G, G, 0.54, 0, 0.54, 0, 0, 1.5, 0, 0, "gr1: 1.35 x 0.4"),
    ("ULS-04", "Snow leading + wind", G, G, 0, 0, 0, 0.45, 1.5, 0, 0, 0, "Snow not combined with gr1 (confirm national annex)"),
    ("ULS-05", "Concentrated load", G, G, 0, 1.35, 0, 0, 0, 0, 0, 0, "Local effects"),
    ("ULS-06", "Uplift / overturning", 1.0, 1.0, 0, 0, 0, 1.5, 0, 0, 0, 0, "Favourable G; also check EQU 0.95 / 1.05"),
    ("ACC-01", "Vehicle impact", 1.0, 1.0, 0.4, 0, 0.4, 0, 0, 0, 1.0, 0, "Only if clearance < 6.0 m"),
    ("STAGE-01", "Construction stage", G, G, 0, 0, 0, 1.2, 0, 0, 0, 1.5, "Wind 1.5 x 0.8; use stage-dependent G"),
    ("SLS-01", "Characteristic: gr1 + temperature", 1, 1, 1, 0, 1, 0, 0, 0.6, 0, 0, ""),
    ("SLS-01W", "Characteristic: gr1 + wind", 1, 1, 1, 0, 1, 0.3, 0, 0, 0, 0, ""),
    ("SLS-02", "Frequent: gr1", 1, 1, 0.4, 0, 0.4, 0, 0, 0.5, 0, 0, "psi1 gr1 = 0.4; psi2 T = 0.5"),
    ("SLS-02W", "Frequent: wind", 1, 1, 0, 0, 0, 0.2, 0, 0.5, 0, 0, ""),
    ("SLS-02T", "Frequent: temperature", 1, 1, 0, 0, 0, 0, 0, 0.6, 0, 0, ""),
    ("SLS-03", "Quasi-permanent", 1, 1, 0, 0, 0, 0, 0, 0.5, 0, 0, ""),
    ("MODAL-01", "Modal: mass from permanent loads", 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, "Mass source, not a load combination"),
]:
    cb.row(list(c))


def write_xlsx(path):
    n = len(sheets)
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
          '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
          '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
          + ''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1, n + 1))
          + '</Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    wb = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
          + ''.join(f'<sheet name="{s.name}" sheetId="{i}" r:id="rId{i}"/>' for i, s in enumerate(sheets, 1))
          + '</sheets><calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>')
    wr = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
          + ''.join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1, n + 1))
          + f'<Relationship Id="rId{n+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
    with zipfile.ZipFile(LONG(path), 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', ct)
        z.writestr('_rels/.rels', rels)
        z.writestr('xl/workbook.xml', wb)
        z.writestr('xl/_rels/workbook.xml.rels', wr)
        z.writestr('xl/styles.xml', STYLES)
        for i, s in enumerate(sheets, 1):
            z.writestr(f'xl/worksheets/sheet{i}.xml', s.xml())


def write_dxf(path):
    layer_of = {'BC': 'BOTTOM_CHORD', 'TC': 'TOP_CHORD', 'DG': 'DIAGONALS', 'VT': 'VERTICALS',
                'CG': 'CROSS_GIRDERS', 'ST': 'STRINGERS', 'LB': 'PLAN_BRACING'}
    colors = [('BOTTOM_CHORD', 1), ('TOP_CHORD', 5), ('DIAGONALS', 3), ('VERTICALS', 4),
              ('CROSS_GIRDERS', 2), ('STRINGERS', 6), ('PLAN_BRACING', 8), ('NODE_NUMBERS', 7)]
    o = []
    w = lambda *p: o.extend(str(x) for x in p)
    w(0, 'SECTION', 2, 'HEADER', 9, '$ACADVER', 1, 'AC1009', 9, '$INSUNITS', 70, 4, 0, 'ENDSEC')
    w(0, 'SECTION', 2, 'TABLES', 0, 'TABLE', 2, 'LTYPE', 70, 1, 0, 'LTYPE', 2, 'CONTINUOUS', 70, 0, 3, 'Solid', 72, 65, 73, 0, 40, 0.0, 0, 'ENDTAB')
    w(0, 'TABLE', 2, 'LAYER', 70, len(colors))
    for nm_, c in colors:
        w(0, 'LAYER', 2, nm_, 70, 0, 62, c, 6, 'CONTINUOUS')
    w(0, 'ENDTAB', 0, 'ENDSEC', 0, 'SECTION', 2, 'ENTITIES')
    for m in MEMBERS:
        p, q = XYZ[m[4]], XYZ[m[5]]
        w(0, 'LINE', 8, layer_of[m[1][:2]], 10, p[0], 20, p[1], 30, p[2], 11, q[0], 21, q[1], 31, q[2])
    for n_ in NODES:
        w(0, 'TEXT', 8, 'NODE_NUMBERS', 10, n_[3] + 40, 20, n_[4], 30, n_[5] + 40, 40, 100, 1, n_[0])
    w(0, 'ENDSEC', 0, 'EOF')
    with open(LONG(path), 'w', newline='\r\n', encoding='ascii') as f:
        f.write('\n'.join(o) + '\n')


root = os.path.join(OUT, "ASTANA_24_BRIDGE")
for d in ["01_DESIGN_BASIS", "02_MANUAL_CALCULATIONS", "03_ROBOT_ANALYSIS", "04_REVIT_BIM", "05_AUTOCAD_DRAWINGS",
          "06_CONNECTION_DESIGN", "07_VISUALIZATION", "08_REPORTS"]:
    os.makedirs(LONG(os.path.join(root, d)), exist_ok=True)
x = os.path.join(root, "01_DESIGN_BASIS", "A24_inputs_revA.xlsx")
d = os.path.join(root, "03_ROBOT_ANALYSIS", "A24_wireframe_revA.dxf")
write_xlsx(x)
write_dxf(d)
# expected values for independent verification in Excel
import json
exp = {s.name: {f"{col(c)}{r}": v.v for r, (cells, _) in enumerate(s.rows, 1) for c, v in enumerate(cells, 1) if isinstance(v, F)} for s in sheets}
json.dump(exp, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "expected.json"), "w"))
print(x, os.path.getsize(LONG(x)))
print(d, os.path.getsize(LONG(d)))
print("formulas", sum(len(v) for v in exp.values()), "gs", gs_val)
