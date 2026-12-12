"""Loading and validation helpers for the cached recipe dataset."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from .models import Recipe


DEFAULT_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "recipes.json"


def load_recipes(path: str | Path = DEFAULT_DATA_PATH) -> list[Recipe]:
    """Load, validate, and return recipes with unique IDs."""
    data_path = Path(path)
    records = json.loads(data_path.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError("recipe cache must contain a JSON list")

    recipes: list[Recipe] = []
    seen_ids: set[str] = set()
    for record in records:
        recipe = Recipe.from_dict(record)
        if recipe.recipe_id in seen_ids:
            raise ValueError(f"duplicate recipe id: {recipe.recipe_id}")
        recipes.append(recipe)
        seen_ids.add(recipe.recipe_id)
    return recipes


def distinct_values(recipes: Iterable[Recipe], attribute: str) -> list[str]:
    """Return sorted unique values for a safe Recipe string attribute."""
    if attribute not in {"category", "area"}:
        raise ValueError("attribute must be 'category' or 'area'")
    return sorted({getattr(recipe, attribute) for recipe in recipes}, key=str.casefold)
