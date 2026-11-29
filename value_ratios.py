"""Prints greedy value / optimal value for module A and module C on the same pooled inputs as run_a.py and run_c.py.
Run from the repo root: python value_ratios.py   (it reads data/master if it exists)"""
import sys
sys.path.insert(0, ".")
from src.experiments import harness
from src.modules import a_inventory as A, c_scheduling as C

data = harness.load_data(None)
pool = harness.pooled(data)
crates, windows = pool["crates"], pool["windows"]
print("Module A, greedy value / DP value")
for n in (100, 200, 400, 800, 1600):
    c = crates[:n]
    inst = {"crates": c, "capacity": max(20, min(7462, int(0.35 * sum(x["weight"] for x in c))))}
    dp, gr = A.solve_primary(inst)["value"], A.solve_baseline(inst)["value"]
    print("n=%d  DP %d  greedy %d  ratio %.4f" % (n, dp, gr, gr / dp))
print("Module C, greedy by value / weighted DP value")
for n in (100, 200, 400, 800, 1600):
    inst = {"windows": windows[:n]}
    dp, gr = C.solve_primary(inst)["value"], C.solve_baseline(inst)["value"]
    print("n=%d  DP %d  greedy %d  ratio %.4f" % (n, dp, gr, gr / dp))
