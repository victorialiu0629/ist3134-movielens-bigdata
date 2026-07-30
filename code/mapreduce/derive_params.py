#!/usr/bin/env python3
"""
IST3134 Driver helper — derive Bayesian prior parameters from Job 1 output.

Prints "C m" where:
  C = global mean rating (total sum / total count)
  m = 75th percentile of per-movie rating counts (minimum-votes prior)

Deriving rather than hard-coding means the pipeline re-calibrates itself
automatically when pointed at a larger MovieLens release.

Usage: python3 derive_params.py job1_movie_stats.tsv
"""
import sys

counts, total_sum, total_cnt = [], 0.0, 0

with open(sys.argv[1]) as fh:
    for line in fh:
        _mid, c, s, _m = line.split("\t")
        counts.append(int(c))
        total_sum += float(s)
        total_cnt += int(c)

counts.sort()
m = counts[int(0.75 * len(counts))]

print(f"{total_sum / total_cnt:.6f} {m}")
