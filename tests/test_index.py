"""Discriminating tests for indexed search and its scan oracle."""

from pathlib import Path

import pytest

from recipe_finder.data import load_recipes
from recipe_finder.index import InvertedIngredientIndex, direct_scan_search
from recipe_finder.models import Ingredient, Recipe


def recipe(recipe_id: str, name: str, *ingredients: str) -> Recipe:
    return Recipe(
        recipe_id=recipe_id,
        name=name,
        category="Test",
        area="Test",
        instructions="Test instructions.",
        ingredients=tuple(Ingredient(item) for item in ingredients),
    )


@pytest.fixture
def tiny_recipes() -> list[Recipe]:
    return [
        recipe("1", "Pasta", "tomato", "garlic", "pasta"),
        recipe("2", "Soup", "tomato", "onion", "water"),
        recipe("3", "Toast", "bread", "garlic", "butter"),
    ]


def result_ids(results) -> list[str]:
    return [result.recipe.recipe_id for result in results]


def test_all_mode_requires_every_query_ingredient(tiny_recipes: list[Recipe]) -> None:
    index = InvertedIngredientIndex(tiny_recipes)
    assert result_ids(index.search(["tomato", "garlic"], mode="all")) == ["1"]


def test_any_mode_does_not_accidentally_use_intersection(tiny_recipes: list[Recipe]) -> None:
    index = InvertedIngredientIndex(tiny_recipes)
    assert set(result_ids(index.search(["tomato", "garlic"], mode="any"))) == {"1", "2", "3"}


def test_unknown_ingredient_and_empty_query_return_no_results(tiny_recipes: list[Recipe]) -> None:
    index = InvertedIngredientIndex(tiny_recipes)
    assert index.search(["dragon fruit"], mode="all") == []
    assert index.search([], mode="all") == []


def test_invalid_mode_is_rejected(tiny_recipes: list[Recipe]) -> None:
    index = InvertedIngredientIndex(tiny_recipes)
    with pytest.raises(ValueError, match="mode"):
        index.search(["tomato"], mode="sometimes")


def test_shared_ranking_is_deterministic(tiny_recipes: list[Recipe]) -> None:
    index = InvertedIngredientIndex(tiny_recipes)
    query = ["garlic", "tomato"]
    assert result_ids(index.search(query, mode="any")) == result_ids(
        direct_scan_search(tiny_recipes, query, mode="any")
    )


def test_falsification_line_index_matches_scan_on_checked_in_data() -> None:
    """Catch missing postings, wrong set operations, and normalization drift."""
    data_path = Path(__file__).parents[1] / "data" / "recipes.json"
    recipes = load_recipes(data_path)
    index = InvertedIngredientIndex(recipes)

    single_queries = [[ingredient] for ingredient in sorted(index.postings)]
    pair_queries = []
    for item in recipes[:30]:
        keys = sorted(item.ingredient_keys)
        if len(keys) >= 2:
            pair_queries.append(keys[:2])

    for mode in ("all", "any"):
        for query in single_queries + pair_queries:
            assert result_ids(index.search(query, mode=mode)) == result_ids(
                direct_scan_search(recipes, query, mode=mode)
            )
