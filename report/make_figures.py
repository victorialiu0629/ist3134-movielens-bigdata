#!/usr/bin/env python3
"""IST3134 - Generate the two report figures from real pipeline output."""
import matplotlib
matplotlib.use("Agg")           # no display on a server
import matplotlib.pyplot as plt
import pandas as pd

stats = pd.read_csv("../output/job1_movie_stats.tsv", sep="\t",
                    names=["movieId", "v", "sum", "R"])
C, m = 3.581564, 350
stats["WR"] = stats["v"] / (stats["v"] + m) * stats["R"] + m / (stats["v"] + m) * C

# --- Figure 1: the shrinkage effect ---------------------------------------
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

# --- Figure 2: runtime comparison -----------------------------------------
# REPLACE these three numbers with YOUR measured times
fig, ax = plt.subplots(figsize=(7, 4.2))
labels = ["Hadoop Streaming\nMapReduce (2 jobs)", "Apache Spark\n(DataFrame API)",
          "pandas\n(single machine)"]
times = [6.2, 35.2, 3.1]
bars = ax.bar(labels, times, color=["#e8a33d", "#e25a1c", "#3572a5"])
for b, t in zip(bars, times):
    ax.text(b.get_x() + b.get_width() / 2, t + 0.5, f"{t:.1f}s", ha="center")
ax.set_ylabel("Wall-clock time (s), single node, 1M ratings")
ax.set_title("Runtime of the three implementations on MovieLens 1M")
fig.tight_layout()
fig.savefig("fig2_runtime.png", dpi=150)

print("figures written")
