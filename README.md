# IST3134 Big Data Analytics in the Cloud — Group Assignment (May 2026)

**Project:** Fair Ranking of Movies per Genre on MovieLens using Bayesian Weighted Ratings — a MapReduce vs Spark vs Single-Machine Comparison

**Team:** Victoria Liu (22065676) · Tai Xui Yiu (22038756)

## Problem

Ranking movies by raw average rating is statistically dishonest. In MovieLens 1M
several movies hold a perfect 5.0 average from a single rating, while The
Shawshank Redemption averages 4.55 from 2,227 ratings. We instead compute the
Bayesian weighted rating used by the IMDb Top 250:

    WR = v/(v+m) * R  +  m/(v+m) * C

where v = number of ratings, R = the movie mean, C = the global mean (3.581564),
and m = a minimum-votes prior (75th percentile of counts = 350). Both C and m are
derived from the data at runtime, so the pipeline re-calibrates on any release.

## Dataset

MovieLens — https://grouplens.org/datasets/movielens/
MovieLens 1M: 1,000,209 ratings, 3,883 movies, 6,040 users.
Data files are NOT committed (GroupLens licence). Download and place
ratings.dat and movies.dat in data/.

## Layout

    code/mapreduce/       Hadoop Streaming pipeline (2 chained jobs, Python)
    code/spark/           PySpark DataFrame implementation
    code/baseline/        pandas single-machine comparison
    output/               Results (all three implementations agree exactly)
    report/               Figures
    measure_runtimes.sh   Times all three implementations, writes report/runtimes.tsv

## How to run

    cd code/mapreduce && ./run_local.sh ../../data ../../output
    python3 code/spark/spark_top_genre.py data output/spark
    python3 code/baseline/pandas_baseline.py data output

## Cloud

Developed on Amazon EC2 with code and data staged through Amazon S3.
`run_emr.sh` contains the Hadoop Streaming commands for Amazon EMR, using
`-files` for the distributed cache and `-cmdenv` to pass C and m to the mappers.

Job 1 was executed on a three-node EMR cluster (1 primary + 2 core m5.xlarge,
emr-7.3.0) on 13 August 2026, completing in 48.83 s. Three reducers ran in
parallel and wrote three part files plus a `_SUCCESS` marker. The cluster output
matched the single-node run exactly: 3,706 movie summaries, C = 3.581564,
m = 350. Job 2 and the Spark program were validated on a single node only.

## Results

All three implementations produce identical rankings: C = 3.581564, m = 350,
180 rows (18 genres x top 10). Genre winners include Shawshank Redemption
(Drama, WR 4.4224), The Godfather (Action, WR 4.3966), and Schindler's List
(War, WR 4.3879). 74.9 percent of movies have fewer than m = 350 ratings and are
correctly shrunk toward the global mean.
Measured on a single EC2 t3.medium (median of 3 runs): MapReduce 2.03 s,
pandas 3.98 s, Spark 20.00 s. See report/runtimes.tsv and report/fig2_runtime.png.

## Citation

Harper, F.M. and Konstan, J.A. (2015). The MovieLens Datasets: History and
Context. ACM Transactions on Interactive Intelligent Systems 5(4), Article 19.
https://doi.org/10.1145/2827872
