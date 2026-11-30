import os, sys, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
g = runpy.run_path(os.path.join(HERE, "stage3.py"), run_name="t")
from xl import In
bk = g['bk']
n = ok = bad = 0
for fac in (1.0, -1.0, 1.5):
    for sh in bk.sheets:
        if not sh.name.startswith("Check"): continue
        for r, (cells, _) in enumerate(sh.rows, 1):
            if len(cells) > 5 and isinstance(cells[2], In):
                cells[2].v = cells[1] * fac
    bk.cache.clear(); bk.formulas()
    res = {}
    for sh in bk.sheets:
        if not sh.name.startswith("Check"): continue
        for r, (cells, _) in enumerate(sh.rows, 1):
            if len(cells) > 5 and isinstance(cells[2], In):
                s = bk.cell(sh.name, f"F{r}"); res[s] = res.get(s, 0) + 1
    print("robot = expected x", fac, res)
