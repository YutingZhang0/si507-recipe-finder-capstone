"""Inverted-index and direct-scan implementations for ingredient search."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import reduce
from operator import and_, or_
from typing import Iterable, Literal

from .models import Recipe, normalize_ingredient


MatchMode = Literal["all", "any"]


@dataclass(frozen=True, slots=True)
class SearchResult:
    """A recipe together with deterministic query-match evidence."""

    recipe: Recipe
    matched: tuple[str, ...]
    missing: tuple[str, ...]

    @property
    def query_coverage(self) -> float:
        """Return the fraction of normalized query ingredients matched."""
        total = len(self.matched) + len(self.missing)
        return len(self.matched) / total if total else 0.0


class InvertedIngredientIndex:
    """Map normalized ingredients to recipe IDs for repeated search.

    Invariants:
    - Every posting-list ID exists in ``recipes_by_id``.
    - Every recipe ID appears once in ``recipes_by_id``.
    - A posting contains an ID exactly when that recipe contains the key.
    """

    def __init__(self, recipes: Iterable[Recipe]) -> None:
        self.recipes_by_id: dict[str, Recipe] = {}
        mutable_postings: defaultdict[str, set[str]] = defaultdict(set)
        for recipe in recipes:
            if recipe.recipe_id in self.recipes_by_id:
                raise ValueError(f"duplicate recipe id: {recipe.recipe_id}")
            self.recipes_by_id[recipe.recipe_id] = recipe
            for key in recipe.ingredient_keys:
                mutable_postings[key].add(recipe.recipe_id)
        self.postings: dict[str, frozenset[str]] = {
            key: frozenset(ids) for key, ids in mutable_postings.items()
        }

    def search(self, ingredients: Iterable[str], mode: MatchMode = "all") -> list[SearchResult]:
        """Return deterministically ranked matches using posting-set operations."""
        query = _normalize_query(ingredients)
        if not query:
            return []
        _validate_mode(mode)
        sets = [self.postings.get(key, frozenset()) for key in query]
        recipe_ids = reduce(and_ if mode == "all" else or_, sets)
        return _build_results((self.recipes_by_id[item] for item in recipe_ids), query)

    def popular_ingredients(self, limit: int = 20) -> list[tuple[str, int]]:
        """Return ingredient keys ordered by recipe frequency then name."""
        if limit < 0:
            raise ValueError("limit must be non-negative")
        ranked = sorted(self.postings.items(), key=lambda item: (-len(item[1]), item[0]))
        return [(key, len(ids)) for key, ids in ranked[:limit]]


def direct_scan_search(
    recipes: Iterable[Recipe], ingredients: Iterable[str], mode: MatchMode = "all"
) -> list[SearchResult]:
    """Return the same contract as the index by scanning every recipe."""
    query = _normalize_query(ingredients)
    if not query:
        return []
    _validate_mode(mode)
    query_set = set(query)
    matches = []
    for recipe in recipes:
        overlap = query_set & recipe.ingredient_keys
        if (mode == "all" and overlap == query_set) or (mode == "any" and overlap):
            matches.append(recipe)
    return _build_results(matches, query)


def _normalize_query(ingredients: Iterable[str]) -> tuple[str, ...]:
    """Normalize, de-duplicate, and preserve query order."""
    normalized = (normalize_ingredient(item) for item in ingredients)
    return tuple(dict.fromkeys(item for item in normalized if item))


def _validate_mode(mode: str) -> None:
    if mode not in {"all", "any"}:
        raise ValueError("mode must be 'all' or 'any'")


def _build_results(recipes: Iterable[Recipe], query: tuple[str, ...]) -> list[SearchResult]:
    """Attach match evidence and apply one shared deterministic ranking."""
    results = []
    for recipe in recipes:
        matched = tuple(item for item in query if item in recipe.ingredient_keys)
        missing = tuple(item for item in query if item not in recipe.ingredient_keys)
        results.append(SearchResult(recipe=recipe, matched=matched, missing=missing))
    return sorted(
        results,
        key=lambda result: (
            -len(result.matched),
            len(result.missing),
            result.recipe.name.casefold(),
            result.recipe.recipe_id,
        ),
    )


def ingredient_frequencies(recipes: Iterable[Recipe]) -> Counter[str]:
    """Return recipe-level occurrence counts for each normalized ingredient."""
    counts: Counter[str] = Counter()
    for recipe in recipes:
        counts.update(recipe.ingredient_keys)
    return counts
