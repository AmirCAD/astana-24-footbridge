"""Negative tests behind the troubleshooting table."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M
import solver3d as S


def wrong_post(m):
    return [5, 10, 11] if m[1].startswith('VT') else S.releases(m)


def torsion(m):
    return S.releases(m) + ([3, 9] if m[1].startswith(('DG', 'ST', 'LB')) else [])


def stiff_post(m):
    return [10, 11] if m[1].startswith('VT') else S.releases(m)


for name, fn in (("post bottom free about global X", wrong_post), ("torsion released both ends", torsion), ("post bottom fully rigid", stiff_post)):
    try:
        mdl = S.Model(M.MEMBERS, S.SUPPORTS, rel_fn=fn)
        r = mdl.solve(**S.CASES[-1][2]())
        print(name, "-> solves; T1 uy124 mm", r['u'][124][1] * 1000)
    except Exception as e:
        print(name, "->", e)
