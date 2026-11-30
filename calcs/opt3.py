"""Top chord options with the end effect and secondary moments."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M
import solver3d as S
import study3 as T

mdl, res = S.run()
base = dict(M.SEC['TC'])
for b, t in ((180, 8), (180, 10)):
    sec = M.shs(b, t)
    M.SEC['TC'] = sec
    S.J_CM4['TC'] = S.shs_J(b, t)
    T.WPL['TC'] = (T.wpl_shs(b, t),) * 2
    _, r = S.run()
    for kf in (1.0, 1.3):
        c = T.tc_check(r, "ULS-02P", "L", kf)
        # moments at the most loaded station of segments 3 and 4
        worst = (0, 0, 0)
        for mk in ("TC-L-03", "TC-L-04"):
            F = r["ULS-02P"]['ends'][mk]
            qx, qy, qz = F[12:15]
            for k in range(25):
                x = 3.0 * k / 24
                My = -(F[4] + x * F[2] + qz * x * x / 2)
                Mz = -(F[5] - x * F[1] - qy * x * x / 2)
                if abs(My) + abs(Mz) > worst[0]:
                    worst = (abs(My) + abs(Mz), My, Mz)
        Mpl = T.WPL['TC'][0] * 0.355
        print(sec['name'], "kf", kf, "N", round(c['N'], 1), "alpha", round(c['alpha'], 3), "Ncr", round(c['Ncr']), "Nb", round(c['Nb']), "u", round(c['u'], 3),
              "M", [round(v, 2) for v in worst], "Mpl", round(Mpl, 1), "sum", round(c['u'] + worst[0] / Mpl, 3),
              "extra mass kg", round((sec['mass'] - base['mass']) * 36))
