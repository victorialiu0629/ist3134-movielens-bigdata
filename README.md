# IST3134 Big Data Analytics in the Cloud - Group Assignment (May 2026)

**Project:** Fair Ranking of Movies per Genre on MovieLens using Bayesian
Weighted Ratings - a MapReduce vs Spark vs Single-Machine Comparison

**Team:** <Name 1, ID> - <Name 2, ID>

## Problem
Ranking movies by raw average rating is statistically dishonest: in MovieLens 1M
several movies hold a perfect 5.0 average from a single rating, while The
Shawshank Redemption averages 4.55 from 2,227 ratings. We compute the Bayesian
weighted rating used by the IMDb Top 250:

    WR = v/(v+m) * R  +  m/(v+m) * C

where v = number of ratings, R = movie mean, C = global mean (3.581564),
m = minimum-votes prior (75th percentile of counts = 350). Both C and m are
derived from the data at runtime, so the pipeline re-calibrates on any release.

## Dataset
MovieLens - https://grouplens.org/datasets/movielens/
Development used MovieLens 1M (1,000,209 ratings, 3,883 movies, 6,040 users).
Data files are NOT committed (GroupLens licence) - download and place
ratings.dat / movies.dat in data/.

## Layout
    code/mapreduce/   Hadoop Streaming pipeline (2 chained jobs, Python)
    code/spark/       PySpark DataFrame implementation
    code/baseline/    pandas single-machine comparison
    output/           Results (all three implementations agree exactly)

## Run
    cd code/mapreduce && ./run_local.sh ../../data ../../output
    python3 code/spark/spark_top_genre.py data output/spark
    python3 code/baseline/pandas_baseline.py data output

## Cloud deployment
Developed on Amazon EC2, executed on Amazon EMR (Hadoop 3.4.2, Spark 3.5.6)
via hadoop-streaming.jar with -files (distributed cache) and -cmdenv, plus
spark-submit. Data and code staged through Amazon S3.

## Result
All three implementations produce identical rankings (C=3.581564, m=350,
180 rows = 18 genres x top 10). Genre winners include Shawshank Redemption
(Drama, WR 4.4224), The Godfather (Action, WR 4.3966), Schindler's List
(War, WR 4.3879). 74.9% of movies have fewer than m=350 ratings and are
correctly shrunk toward the global mean.

## Citation
Harper, F.M. & Konstan, J.A. (2015). The MovieLens Datasets: History and
Context. ACM TiiS 5(4), Article 19. https://doi.org/10.1145/2827872
