"""Tests for browsing and ingredient-set similarity."""

from recipe_finder.analytics import filter_recipes, jaccard_similarity, most_similar
from recipe_finder.models import Ingredient, Recipe


def make_recipe(recipe_id: str, name: str, area: str, *ingredients: str) -> Recipe:
    return Recipe(
        recipe_id=recipe_id,
        name=name,
        category="Main",
        area=area,
        instructions="Cook.",
        ingredients=tuple(Ingredient(item) for item in ingredients),
    )


def test_jaccard_uses_union_not_left_recipe_size() -> None:
    left = make_recipe("1", "Left", "A", "a", "b")
    right = make_recipe("2", "Right", "B", "b", "c", "d")
    assert jaccard_similarity(left, right) == 1 / 4


def test_most_similar_excludes_reference_and_orders_by_score() -> None:
    reference = make_recipe("1", "Reference", "A", "a", "b", "c")
    close = make_recipe("2", "Close", "B", "a", "b", "x")
    distant = make_recipe("3", "Distant", "B", "z")
    ranked = most_similar(reference, [reference, distant, close])
    assert [item[0].recipe_id for item in ranked] == ["2", "3"]
    assert ranked[0][2] == ("a", "b")


def test_filter_recipes_is_exact_and_sorted() -> None:
    recipes = [
        make_recipe("1", "Zulu", "A", "x"),
        make_recipe("2", "Alpha", "A", "y"),
        make_recipe("3", "Other", "B", "z"),
    ]
    assert [item.name for item in filter_recipes(recipes, "area", "A")] == ["Alpha", "Zulu"]
