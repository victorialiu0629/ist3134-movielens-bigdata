#!/usr/bin/env python3
"""
IST3134 Job 2 Mapper — map-side join + Bayesian weighted rating.

Input  (stdin) : movieId \t count \t sum \t mean      (Job 1 output)
Side data      : movies.dat via distributed cache (-files)
Env vars       : MOVIES_FILE, GLOBAL_MEAN (C), MIN_VOTES (m)
Output (stdout): genre \t weighted_rating \t count \t mean \t movieId \t title

Weighted rating (the IMDb Top 250 Bayesian formula):
    WR = (v/(v+m)) * R  +  (m/(v+m)) * C
A movie with few ratings is pulled toward the global mean C, so a 5.0
average from 3 users cannot beat a 4.5 average from 2,000 users.
"""
import os
import sys

MOVIES_FILE = os.environ.get("MOVIES_FILE", "movies.dat")
GLOBAL_MEAN = float(os.environ.get("GLOBAL_MEAN", "3.5"))
MIN_VOTES = float(os.environ.get("MIN_VOTES", "500"))


def load_movies(path: str) -> dict:
    """Load the small movies table into memory for the map-side join.

    movies.dat is ~170 KB, so replicating it to every mapper via the
    distributed cache is far cheaper than a reduce-side join.
    """
    movies = {}
    with open(path, encoding="latin-1") as fh:      # latin-1, NOT utf-8
        for line in fh:
            parts = line.strip().split("::")
            if len(parts) != 3:
                continue
            movie_id, title, genres = parts
            movies[movie_id] = (title, genres.split("|"))
    return movies


def main() -> None:
    movies = load_movies(MOVIES_FILE)      # loaded ONCE, before the loop

    for line in sys.stdin:
        parts = line.strip().split("\t")
        if len(parts) != 4:
            continue

        movie_id, count, _total, mean = parts
        if movie_id not in movies:
            continue                        # rating for an unknown movie

        v = float(count)
        r = float(mean)

        wr = (v / (v + MIN_VOTES)) * r + (MIN_VOTES / (v + MIN_VOTES)) * GLOBAL_MEAN

        title, genres = movies[movie_id]

        # Explode: one record per genre -> shuffle groups by genre
        for genre in genres:
            print(f"{genre}\t{wr:.6f}\t{int(v)}\t{r}\t{movie_id}\t{title}")


if __name__ == "__main__":
    main()
