#!/usr/bin/env python3
"""
IST3134 Job 1 Mapper — parse ratings.

Input  (stdin) : UserID::MovieID::Rating::Timestamp
Output (stdout): movieId \t rating

The framework shuffles these pairs so all ratings for one movie arrive
at the same reducer.
"""
import sys


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        parts = line.split("::")

        # Defensive parsing: skip malformed records rather than crashing.
        # On a multi-GB input, one bad line must not kill an hour-long job.
        if len(parts) != 4:
            continue

        _user_id, movie_id, rating, _ts = parts

        try:
            float(rating)          # validate numeric
        except ValueError:
            continue

        # Emit: key = movieId, value = rating
        print(f"{movie_id}\t{rating}")


if __name__ == "__main__":
    main()
