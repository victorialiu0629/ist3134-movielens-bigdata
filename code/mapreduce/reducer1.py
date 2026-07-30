#!/usr/bin/env python3
"""
IST3134 Job 1 Reducer — aggregate ratings per movie.

Input  (stdin) : movieId \t rating   OR   movieId \t sum|count
                 (sorted by movieId)
Output (stdout): movieId \t count \t sum \t mean

Accepts both raw ratings and combiner partials, so the job is correct
whether Hadoop runs the combiner 0, 1, or many times.
"""
import sys


def emit(movie_id: str, count: int, total: float) -> None:
    """Write one aggregated record for a movie."""
    mean = total / count
    print(f"{movie_id}\t{count}\t{total:.1f}\t{mean:.6f}")


def main() -> None:
    current_id = None
    count = 0
    total = 0.0

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        try:
            movie_id, value = line.split("\t")
            if "|" in value:               # partial aggregate from combiner
                s, c = value.split("|")
                s, c = float(s), int(c)
            else:                           # raw rating from mapper
                s, c = float(value), 1
        except ValueError:
            continue

        if movie_id == current_id:
            # Same key as previous line -> accumulate
            count += c
            total += s
        else:
            # Key changed -> flush finished group, start new one
            if current_id is not None:
                emit(current_id, count, total)
            current_id = movie_id
            count = c
            total = s

    # CRITICAL: flush the final group.
    # Without this you silently lose the last movie in the file.
    if current_id is not None:
        emit(current_id, count, total)


if __name__ == "__main__":
    main()
