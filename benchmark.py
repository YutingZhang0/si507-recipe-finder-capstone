"""Benchmark repeated indexed ingredient searches against direct scans."""

from __future__ import annotations

from statistics import median
from time import perf_counter

from recipe_finder.data import load_recipes
from recipe_finder.index import InvertedIngredientIndex, direct_scan_search


def measure(action, rounds: int = 5) -> float:
    """Return median elapsed seconds for one benchmark action."""
    samples = []
    for _ in range(rounds):
        started = perf_counter()
        action()
        samples.append(perf_counter() - started)
    return median(samples)


def main() -> None:
    """Run a deterministic query workload and print timing evidence."""
    recipes = load_recipes()
    index = InvertedIngredientIndex(recipes)
    popular = [name for name, _ in index.popular_ingredients(30)]
    queries = [[name] for name in popular]
    queries += [[popular[i], popular[i + 1]] for i in range(0, 20, 2)]

    def indexed_workload() -> None:
        for _ in range(10):
            for query in queries:
                index.search(query, mode="any")

    def scan_workload() -> None:
        for _ in range(10):
            for query in queries:
                direct_scan_search(recipes, query, mode="any")

    indexed_seconds = measure(indexed_workload)
    scan_seconds = measure(scan_workload)
    speedup = scan_seconds / indexed_seconds if indexed_seconds else float("inf")
    print(f"Recipes: {len(recipes)}")
    print(f"Distinct ingredients: {len(index.postings)}")
    print(f"Queries per round: {len(queries) * 10}")
    print(f"Indexed median: {indexed_seconds:.6f} seconds")
    print(f"Direct-scan median: {scan_seconds:.6f} seconds")
    print(f"Observed speedup: {speedup:.2f}x")


if __name__ == "__main__":
    main()
