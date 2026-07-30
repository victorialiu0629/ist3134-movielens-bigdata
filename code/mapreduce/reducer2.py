#!/usr/bin/env python3
"""
IST3134 Job 2 Reducer — top-N movies per genre by weighted rating.

Input  (stdin) : genre \t weighted_rating \t count \t mean \t movieId \t title
Output (stdout): genre \t rank \t weighted_rating \t count \t mean \t movieId \t title

Only a fixed-size min-heap of N items is kept per genre, so reducer
memory stays O(N) no matter how many movies a genre contains.
"""
import heapq
import os
import sys

TOP_N = int(os.environ.get("TOP_N", "10"))


def flush(genre: str, heap: list) -> None:
    """Emit the heap contents in descending rank order."""
    for rank, (wr, count, mean, movie_id, title) in enumerate(
        sorted(heap, reverse=True), start=1
    ):
        print(f"{genre}\t{rank}\t{wr:.4f}\t{count}\t{mean}\t{movie_id}\t{title}")


def main() -> None:
    current_genre = None
    heap = []                      # min-heap of (weighted_rating, ...) tuples

    for line in sys.stdin:
        parts = line.rstrip("\n").split("\t")
        if len(parts) != 6:
            continue

        genre, wr, count, mean, movie_id, title = parts
        # Tuple order matters: wr first, so the heap orders by weighted rating
        record = (float(wr), int(count), float(mean), movie_id, title)

        if genre != current_genre:
            if current_genre is not None:
                flush(current_genre, heap)
            current_genre = genre
            heap = []

        if len(heap) < TOP_N:
            heapq.heappush(heap, record)
        else:
            # Push then pop smallest in one operation - only keeps `record`
            # if it beats the current worst.
            heapq.heappushpop(heap, record)

    if current_genre is not None:
        flush(current_genre, heap)


if __name__ == "__main__":
    main()
