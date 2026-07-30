#!/usr/bin/env python3
"""
IST3134 Job 1 Combiner — local pre-aggregation before the shuffle.

Input  (stdin) : movieId \t rating       (from mapper1.py)
Output (stdout): movieId \t sum|count    (partial aggregate)

Runs on the mapper's own machine, so far fewer bytes cross the network.
Hadoop guarantees NOTHING about how often a combiner runs, so
reducer1.py accepts both raw ratings and partials.
"""
import sys

current_id, count, total = None, 0, 0.0


def flush() -> None:
    if current_id is not None:
        print(f"{current_id}\t{total:.4f}|{count}")


def parse(value: str):
    """Return (sum, count) for either a raw rating or a partial."""
    if "|" in value:
        s, c = value.split("|")
        return float(s), int(c)
    return float(value), 1


for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        movie_id, value = line.split("\t")
        s, c = parse(value)
    except ValueError:
        continue

    if movie_id == current_id:
        count += c
        total += s
    else:
        flush()
        current_id, count, total = movie_id, c, s

flush()
