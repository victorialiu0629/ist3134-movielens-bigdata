#!/usr/bin/env python3
"""IST3134 - Generate the two report figures from real pipeline output."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

stats = pd.read_csv("../output/job1_movie_stats.tsv", sep="\t",
                    names=["movieId", "v", "sum", "R"])
C, m = 3.581564, 350
stats["WR"] = stats["v"] / (stats["v"] + m) * stats["R"] + m / (stats["v"] + m) * C

# --- Figure 1: Bayesian shrinkage -----------------------------------------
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

# --- Figure 2: measured runtimes on EC2 t3.medium -------------------------
# Measured 2026-07-31 on Amazon EC2 t3.medium, MovieLens 1M:
#   MapReduce  Job1 1.958s + Job2 0.049s = 2.007s
#   pandas     Total 3.66s  (of which 3.57s is file parsing)
#   Spark      Elapsed 21.7s
fig, ax = plt.subplots(figsize=(7.5, 4.4))
labels = ["Hadoop Streaming\nMapReduce (2 jobs)", "pandas\n(single machine)",
          "Apache Spark\n(DataFrame API)"]
times = [2.0, 3.66, 21.7]
bars = ax.bar(labels, times, color=["#e8a33d", "#3572a5", "#e25a1c"])
for b, t in zip(bars, times):
    ax.text(b.get_x() + b.get_width() / 2, t + 0.4, f"{t:.2f}s",
            ha="center", fontweight="bold")
# hatched overlay showing how much of the pandas bar is parsing
ax.bar(labels[1], 3.57, color="#3572a5", alpha=0.45, hatch="//", edgecolor="white")
ax.text(1, 1.7, "3.57 s\nparsing", ha="center", fontsize=8,
        color="white", fontweight="bold")
ax.set_ylabel("Wall-clock time (s), EC2 t3.medium, 1M ratings")
ax.set_title("Runtime of the three implementations on MovieLens 1M")
ax.set_ylim(0, 24)
fig.tight_layout()
fig.savefig("fig2_runtime.png", dpi=150)

print("figures written")
