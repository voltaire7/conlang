from concurrent.futures import ThreadPoolExecutor
from code_ import code
from sets import SETS, R
O = "model-O"
jobs = [(s, p) for s in R for p in ("a", "b", "c", "ha", "hb", "hc")] + [(s, p) for s in ("now", "four", "phys", "cold", "count", "warm") for p in ("ha", "hb", "hc")] + [(s, "s") for s in R]
with ThreadPoolExecutor(8) as ex: list(ex.map(lambda j: code(j[0], j[1], "model-S" if j[1] == "s" else O), jobs))
