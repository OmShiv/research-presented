"""Run the paper's reid_sim functions exactly as its main() does and dump the series to JSON."""
import sys, json, numpy as np
sys.path.insert(0, sys.argv[1])
import reid_sim as R
n, s, f = R.sample_population(R.N)
bins = [(1, 19), (20, 99), (100, 499), (500, 4999), (5000, 50_000)]
edges = np.unique(np.logspace(0, np.log10(50_000), 22).astype(int))
centers = np.sqrt(edges[:-1] * edges[1:])
out = {"edges": edges.tolist(), "centers": centers.tolist(), "mechs": []}
for name, kw in R.MECHS:
    pu = np.zeros(R.N); ea = np.zeros(R.N)
    for i in range(R.N):
        pu[i], ea[i] = R.person(int(n[i]), int(s[i]), int(f[i]), **kw)
    by_bin = [float(pu[(n >= lo) & (n <= hi)].mean() * 100) for lo, hi in bins]
    ys = [float(pu[(n >= a) & (n < b)].mean()) if np.any((n >= a) & (n < b)) else None for a, b in zip(edges[:-1], edges[1:])]
    cnt = [int(np.sum((n >= a) & (n < b))) for a, b in zip(edges[:-1], edges[1:])]
    rec = {"name": name, "unique_pct": float(pu.mean() * 100), "smallset_pct": float(np.mean(ea < 10) * 100),
           "by_class": by_bin, "series": ys, "counts": cnt}
    out["mechs"].append(rec)
    print(f"{name:60s} {rec['unique_pct']:6.2f} {rec['smallset_pct']:6.2f} | " + " ".join(f"{x:6.2f}" for x in by_bin), flush=True)
json.dump(out, open(sys.argv[2], "w"), indent=1)
print("wrote", sys.argv[2])
