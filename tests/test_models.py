"""Tests for recipe model invariants and normalization."""

import pytest

from recipe_finder.models import Ingredient, Recipe, normalize_ingredient


def test_normalize_ingredient_collapses_case_punctuation_and_spaces() -> None:
    assert normalize_ingredient("  Black-Eyed   Peas! ") == "black eyed peas"


def test_ingredient_rejects_blank_name() -> None:
    with pytest.raises(ValueError, match="must not be empty"):
        Ingredient("   ")


def test_recipe_rejects_duplicate_normalized_ingredients() -> None:
    with pytest.raises(ValueError, match="unique"):
        Recipe(
            recipe_id="1",
            name="Duplicate Soup",
            category="Soup",
            area="Test",
            instructions="Mix.",
            ingredients=(Ingredient("Black-Eyed Peas"), Ingredient("black eyed peas")),
        )
