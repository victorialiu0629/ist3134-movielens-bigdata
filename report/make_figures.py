#!/usr/bin/env python3
"""
IST3134 - Generate the two report figures.

Figure 1 is computed from output/job1_movie_stats.tsv.
Figure 2 is computed from report/runtimes.tsv, produced by measure_runtimes.sh.
No runtime is hard-coded here: if runtimes.tsv is missing the script stops
rather than inventing numbers.

Usage: python3 make_figures.py   (run from the report/ directory)
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

STATS_FILE = "../output/job1_movie_stats.tsv"
TIMES_FILE = "runtimes.tsv"

# --- Figure 1: Bayesian shrinkage -----------------------------------------
if not os.path.exists(STATS_FILE):
    sys.exit(f"ERROR: {STATS_FILE} not found. Run the MapReduce pipeline first.")

stats = pd.read_csv(STATS_FILE, sep="\t", names=["movieId", "v", "sum", "R"])

# C and m derived from the data, exactly as the pipeline does - not typed in.
C = stats["sum"].sum() / stats["v"].sum()
m = stats["v"].quantile(0.75)
stats["WR"] = stats["v"] / (stats["v"] + m) * stats["R"] + m / (stats["v"] + m) * C

fig, ax = plt.subplots(figsize=(8, 5))
ax.scatter(stats["v"], stats["R"], s=6, alpha=0.35, label="Raw mean rating (R)")
ax.scatter(stats["v"], stats["WR"], s=6, alpha=0.35, color="darkorange",
           label="Bayesian weighted rating (WR)")
ax.axhline(C, color="red", ls="--", lw=1, label=f"Global mean C = {C:.2f}")
ax.set_xscale("log")
ax.set_xlabel("Number of ratings per movie (v, log scale)")
ax.set_ylabel("Rating")
ax.set_title("Effect of Bayesian shrinkage on MovieLens 1M movie ratings")
ax.legend(loc="lower right")
fig.tight_layout()
fig.savefig("fig1_shrinkage.png", dpi=150)
print(f"fig1_shrinkage.png written  (C={C:.6f}, m={m:.0f})")

# --- Figure 2: measured runtimes ------------------------------------------
if not os.path.exists(TIMES_FILE):
    sys.exit(
        f"ERROR: {TIMES_FILE} not found.\n"
        "Figure 2 plots measured runtimes and this script will not invent them.\n"
        "Run:  cd .. && ./measure_runtimes.sh"
    )

times = pd.read_csv(TIMES_FILE, sep="\t", comment="#")
t = dict(zip(times["implementation"], times["seconds"].astype(float)))

for key in ("mapreduce", "pandas", "spark"):
    if key not in t:
        sys.exit(f"ERROR: '{key}' missing from {TIMES_FILE}. Re-run measure_runtimes.sh")

labels = ["Hadoop Streaming\nMapReduce (2 jobs)",
          "pandas\n(single machine)",
          "Apache Spark\n(DataFrame API)"]
values = [t["mapreduce"], t["pandas"], t["spark"]]

fig, ax = plt.subplots(figsize=(7.5, 4.4))
bars = ax.bar(labels, values, color=["#e8a33d", "#3572a5", "#e25a1c"])
for b, v in zip(bars, values):
    ax.text(b.get_x() + b.get_width() / 2, v + max(values) * 0.02,
            f"{v:.2f}s", ha="center", fontweight="bold")

if "pandas_parsing" in t:
    ax.bar(labels[1], t["pandas_parsing"], color="#3572a5", alpha=0.45,
           hatch="//", edgecolor="white")
    ax.text(1, t["pandas_parsing"] / 2, f"{t['pandas_parsing']:.2f} s\nparsing",
            ha="center", fontsize=8, color="white", fontweight="bold")

ax.set_ylabel("Wall-clock time (s), MovieLens 1M")
ax.set_title("Runtime of the three implementations on MovieLens 1M")
ax.set_ylim(0, max(values) * 1.15)
fig.tight_layout()
fig.savefig("fig2_runtime.png", dpi=150)
print(f"fig2_runtime.png written  (MapReduce {values[0]}s, pandas {values[1]}s, Spark {values[2]}s)")
