import json, os
r = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results2.json")))
N, Fw, h = abs(r['N_TC']), r['Fw'], 2.4
axial = r['uPost'] - r['MU'] / r['MplV']
print("stage2 N", N, "Fw", Fw, "Fimp", r['Fimp'], "MU", r['MU'], "Mpl", r['MplV'], "uPost", r['uPost'], "uCG", r['uCG'], "Mdeck", r['Mdeck'], "MplQ", r['MplQ'])
for name, Ncr in (("stage2", r['Ncr']), ("180x8", 1329), ("180x8 soft", 1178), ("180x10", 1483), ("180x10 soft", 1227)):
    F = N / 100 + Fw / (1 - N / Ncr)
    M = F * h
    print(f"{name:12s} Ncr {Ncr:7.0f} F {F:6.2f} M {M:6.2f} post {M / r['MplV'] + axial:.3f} cg {(r['Mdeck'] + M) / r['MplQ']:.3f}")
