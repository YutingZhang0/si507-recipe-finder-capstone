# Indexed Search Benchmark

Recorded on December 11, 2026 using Python 3.11 on the development Windows computer.

## Workload

- 790 checked-in real TheMealDB recipes
- 946 distinct normalized ingredient keys
- 400 queries per timing round: 30 popular single-ingredient queries and 10 two-ingredient queries, repeated 10 times
- Five rounds per implementation; the reported value is the median
- Both implementations construct identical match evidence and apply the same deterministic ranking

## Result

```text
Recipes: 790
Distinct ingredients: 946
Queries per round: 400
Indexed median: 1.575374 seconds
Direct-scan median: 5.439619 seconds
Observed speedup: 3.45x
```

## Interpretation

For this repeated mixed-query workload, the inverted index was about 3.45 times faster than scanning all 790 recipes for every query. The result supports using a one-time index in an interactive app. It does not prove the index is always faster: a single query on a tiny collection can favor the simpler direct scan once index-build time is included. Exact timings depend on hardware, Python version, data snapshot, and query distribution; run `python benchmark.py` to measure the current environment.
