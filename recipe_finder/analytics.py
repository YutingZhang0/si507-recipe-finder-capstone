"""Collection browsing and recipe-similarity analysis."""

from __future__ import annotations

from collections import Counter
from typing import Iterable

from .models import Recipe


def filter_recipes(recipes: Iterable[Recipe], attribute: str, value: str) -> list[Recipe]:
    """Filter by category or area and return recipes in name order."""
    if attribute not in {"category", "area"}:
        raise ValueError("attribute must be 'category' or 'area'")
    return sorted(
        (recipe for recipe in recipes if getattr(recipe, attribute) == value),
        key=lambda recipe: recipe.name.casefold(),
    )


def group_counts(recipes: Iterable[Recipe], attribute: str) -> list[tuple[str, int]]:
    """Count recipes by category or area."""
    if attribute not in {"category", "area"}:
        raise ValueError("attribute must be 'category' or 'area'")
    counts = Counter(getattr(recipe, attribute) for recipe in recipes)
    return sorted(counts.items(), key=lambda item: (-item[1], item[0].casefold()))


def jaccard_similarity(left: Recipe, right: Recipe) -> float:
    """Return intersection-over-union similarity for ingredient sets."""
    union = left.ingredient_keys | right.ingredient_keys
    return len(left.ingredient_keys & right.ingredient_keys) / len(union) if union else 0.0


def most_similar(
    recipe: Recipe, candidates: Iterable[Recipe], limit: int = 5
) -> list[tuple[Recipe, float, tuple[str, ...]]]:
    """Return closest recipes with scores and shared ingredient evidence."""
    if limit < 0:
        raise ValueError("limit must be non-negative")
    ranked = []
    for candidate in candidates:
        if candidate.recipe_id == recipe.recipe_id:
            continue
        shared = tuple(sorted(recipe.ingredient_keys & candidate.ingredient_keys))
        score = jaccard_similarity(recipe, candidate)
        ranked.append((candidate, score, shared))
    ranked.sort(key=lambda item: (-item[1], item[0].name.casefold(), item[0].recipe_id))
    return ranked[:limit]
