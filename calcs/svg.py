"""Portfolio SVG diagrams from the workbook results."""
import json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(os.path.join(here, "results2.json")))
OUT = sys.argv[1]
INK, GREY, BLUE, RED = "#1a1a1a", "#9a9a9a", "#1f6fd1", "#c8471f"


def save(name, w, h, body):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Arial, sans-serif" font-size="12">'
         f'<rect width="{w}" height="{h}" fill="#ffffff"/>{body}</svg>')
    p = os.path.abspath(os.path.join(OUT, "ASTANA_24_BRIDGE", "07_VISUALIZATION", name))
    open(("\\\\?\\" if os.name == "nt" else "") + p, "w", encoding="utf-8").write(s)
    open(os.path.join(here, name), "w", encoding="utf-8").write(s)
    print(name, len(s))


def T(x, y, s, a="middle", c=INK, sz=12, wt=400):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" fill="{c}" font-size="{sz}" font-weight="{wt}">{s}</text>'


def Ln(x1, y1, x2, y2, c=INK, w=1.2, d=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{d}"' if d else "") + '/>'


def arrow(x, y1, y2, c=INK):
    d = 6 if y2 > y1 else -6
    return Ln(x, y1, x, y2, c) + f'<path d="M{x:.1f} {y2:.1f}l-3.5 {-d}h7z" fill="{c}"/>'


X = lambda x: 60 + x * 27.5

# 1. load scheme
yb, yt = 250, 120
b = T(24, 28, f"Load scheme, one truss: ULS-02 joint loads P = {res['P_U02']:.1f} kN (end joints P/2)", "start", sz=15, wt=700)
pts = [0, 3, 6, 9, 12, 15, 18, 21, 24]
b += Ln(X(0), yb, X(24), yb, INK, 2.5) + Ln(X(3), yt, X(21), yt, INK, 2.5)
chain = [(0, yb), (3, yt), (6, yb), (9, yt), (12, yb), (15, yt), (18, yb), (21, yt), (24, yb)]
for (x1, y1), (x2, y2) in zip(chain, chain[1:]):
    b += Ln(X(x1), y1, X(x2), y2)
for x in pts[1:-1]:
    b += Ln(X(x), yt, X(x), yb)
for x in pts:
    P_ = res['P_U02'] * (0.5 if x in (0, 24) else 1)
    b += arrow(X(x), yb + 4, yb + 44, BLUE) + T(X(x), yb + 60, f"{P_:.1f}", c=BLUE)
for x in (0, 24):
    b += arrow(X(x) + (-22 if x == 0 else 22), yb + 70, yb + 6, RED) + T(X(x) + (-22 if x == 0 else 22), yb + 86, f"R = {res['w_U02'] * 12:.1f}", c=RED)
b += T(X(12), yb + 108, "8 panels x 3.0 m = 24.0 m; height 2.4 m (kN, vertical scale exaggerated)", c=GREY)
save("A24_load_scheme_ULS02.svg", 780, 380, b)

# 2. shear and moment, equivalent beam
b = T(24, 28, "Equivalent beam, one truss: shear force and bending moment", "start", sz=15, wt=700)
for row0, key, lab, y0, sc in [(0, "V", "Shear V, kN", 140, 70), (1, "M", "Moment M, kNm", 290, 140)]:
    top = max(abs(res[f"b{key}u{i}"]) for i in range(9))
    b += T(24, y0 - 90 if key == "V" else y0 - 36, lab, "start", wt=700) + Ln(X(0), y0, X(24), y0, GREY)
    for suf, c, name in (("u", BLUE, "ULS-02"), ("q", RED, "pedestrian characteristic")):
        vals = [res[f"b{key}{suf}{i}"] for i in range(9)]
        if key == "V":
            pts_ = [(X(3 * i), y0 - vals[i] / top * sc) for i in range(9)]
        else:
            q = res['w_U02'] if suf == "u" else res['q1']
            pts_ = [(X(k / 2), y0 + q * (k / 2) * (24 - k / 2) / 2 / top * sc) for k in range(49)]
        b += f'<polyline fill="none" stroke="{c}" stroke-width="2" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts_) + '"/>'
    if key == "V":
        b += T(X(0) + 6, y0 - sc - 6, f"+{res['bVu0']:.1f}", "start", BLUE) + T(X(24) - 6, y0 + sc + 14, f"-{res['bVu0']:.1f}", "end", BLUE)
        b += T(X(0) + 6, y0 - res['bVq0'] / top * sc + 14, f"+{res['bVq0']:.1f}", "start", RED) + T(X(24) - 6, y0 + res['bVq0'] / top * sc - 8, f"-{res['bVq0']:.1f}", "end", RED)
    else:
        b += T(X(12), y0 + sc + 16, f"{res['bMu4']:.0f}", c=BLUE) + T(X(12), y0 + res['bMq4'] / top * sc - 8, f"{res['bMq4']:.0f}", c=RED)
b += Ln(60, 480, 90, 480, BLUE, 2) + T(96, 484, "ULS-02", "start") + Ln(180, 480, 210, 480, RED, 2) + T(216, 484, "Pedestrian load, characteristic", "start")
save("A24_shear_moment.svg", 780, 500, b)

# 3. axial forces
yb, yt = 270, 90
b = T(24, 28, "Axial forces, ULS-02 vertical loads, kN (+ tension, - compression)", "start", sz=15, wt=700)
mem = []
tc = [1, 2, 3, 3, 2, 1]
bc = [1, 2, 3, 4, 4, 3, 2, 1]
dg = [1, 2, 3, 4, 4, 3, 2, 1]
vt = [1, 2, 3, 4, 3, 2, 1]
for i in range(6):
    mem.append((3 + 3 * i, yt, 6 + 3 * i, yt, res[f"N_TC-0{tc[i]}_U02"]))
for i in range(8):
    mem.append((3 * i, yb, 3 * i + 3, yb, res[f"N_BC-0{bc[i]}_U02"]))
for i, ((x1, y1), (x2, y2)) in enumerate(zip(chain, chain[1:])):
    mem.append((x1, yb if i % 2 == 0 else yt, x2, yt if i % 2 == 0 else yb, res[f"N_DG-0{dg[i]}_U02"]))
for i in range(7):
    mem.append((3 + 3 * i, yt, 3 + 3 * i, yb, res[f"N_VT-0{vt[i]}_U02"]))
for x1, y1, x2, y2, N in mem:
    c = GREY if abs(N) < 0.5 else (BLUE if N > 0 else RED)
    b += Ln(X(x1), y1, X(x2), y2, c, 1.5 + abs(N) / 130, "5 4" if abs(N) < 0.5 else "")
for x1, y1, x2, y2, N in mem:
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    if mx > 12.01:
        continue
    lab = "0" if abs(N) < 0.5 else f"{N:+.0f}"
    if y1 == y2:
        b += T(X(mx), y1 + (-12 if y1 == yt else 22), lab)
    elif x1 == x2:
        b += T(X(x1) + 7, yb - 28, lab, "start")
    else:
        rising = (y2 < y1)
        b += T(X(mx) + (-8 if rising else 8), my - 6, lab, "end" if rising else "start")
b += Ln(60, 330, 90, 330, BLUE, 3) + T(96, 334, "Tension", "start") + Ln(180, 330, 210, 330, RED, 3) + T(216, 334, "Compression", "start")
b += T(720, 334, "Right half mirrors left. Bottom chord wind forces are added separately.", "end", GREY)
save("A24_axial_forces_ULS02.svg", 780, 350, b)
