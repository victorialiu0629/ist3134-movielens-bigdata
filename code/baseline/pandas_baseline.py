#!/usr/bin/env python3
"""
IST3134 - Non-big-data baseline (pandas, single machine).

The comparison implementation required by the marking scheme: fast and
simple at 1M ratings, but it must load the entire dataset into one
machine's RAM, so it stops scaling exactly where MapReduce/Spark begin.

Usage: python3 pandas_baseline.py <data_dir> <output_dir>
"""
import sys
import time

import pandas as pd

DATA_DIR = sys.argv[1] if len(sys.argv) > 1 else "../../data"
OUT_DIR = sys.argv[2] if len(sys.argv) > 2 else "../../output"
TOP_N = 10

t0 = time.time()

# --- Load ------------------------------------------------------------------
# engine="python" because "::" is multi-character (the fast C engine
# only handles single-character separators).
ratings = pd.read_csv(
    f"{DATA_DIR}/ratings.dat", sep="::", engine="python",
    names=["userId", "movieId", "rating", "ts"], usecols=["movieId", "rating"],
)
movies = pd.read_csv(
    f"{DATA_DIR}/movies.dat", sep="::", engine="python",
    names=["movieId", "title", "genres"], encoding="latin-1",
)
t_load = time.time() - t0

# --- Per-movie aggregation (== MapReduce Job 1) ----------------------------
stats = ratings.groupby("movieId")["rating"].agg(v="count", R="mean").reset_index()

# --- Bayesian parameters derived from the data (== driver step) ------------
C = ratings["rating"].mean()
m = stats["v"].quantile(0.75)

# --- Join + explode genres + weighted rating (== Job 2) --------------------
df = stats.merge(movies, on="movieId")
df["genre"] = df["genres"].str.split("|")
df = df.explode("genre")
df["weighted_rating"] = df["v"] / (df["v"] + m) * df["R"] + m / (df["v"] + m) * C

# --- Top-N per genre -------------------------------------------------------
top = (
    df.sort_values(["genre", "weighted_rating"], ascending=[True, False])
    .groupby("genre")
    .head(TOP_N)
    .assign(rank=lambda x: x.groupby("genre").cumcount() + 1)
    [["genre", "rank", "weighted_rating", "v", "R", "movieId", "title"]]
)

elapsed = time.time() - t0
top.to_csv(f"{OUT_DIR}/pandas_top10_per_genre.tsv", sep="\t", index=False)

print(f"C={C:.6f}  m={m:.0f}  rows={len(top)}")
print(f"Load time: {t_load:.2f}s   Total time: {elapsed:.2f}s")
print(top.head(10).to_string(index=False))
