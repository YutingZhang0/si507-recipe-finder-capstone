"""Download and cache a small real recipe dataset from TheMealDB."""

from __future__ import annotations

import json
from pathlib import Path
from urllib.request import Request, urlopen


API_URL = "https://www.themealdb.com/api/json/v1/1/search.php?f=a"
DATA_PATH = Path(__file__).parent / "data" / "recipes.json"


def fetch_recipes() -> list[dict]:
    """Return recipe records from the public TheMealDB API."""
    request = Request(API_URL, headers={"User-Agent": "SI507-capstone/1.0"})
    with urlopen(request, timeout=30) as response:
        payload = json.load(response)
    meals = payload.get("meals") or []
    if not isinstance(meals, list):
        raise ValueError("TheMealDB returned an unexpected meals field")
    return meals


def compact_recipe(meal: dict) -> dict:
    """Keep fields needed for ingredient matching and recipe display."""
    ingredients = []
    for index in range(1, 21):
        ingredient = (meal.get(f"strIngredient{index}") or "").strip()
        measure = (meal.get(f"strMeasure{index}") or "").strip()
        if ingredient:
            ingredients.append({"name": ingredient, "measure": measure})
    return {
        "id": meal.get("idMeal"),
        "name": meal.get("strMeal"),
        "category": meal.get("strCategory"),
        "area": meal.get("strArea"),
        "instructions": meal.get("strInstructions"),
        "source_url": meal.get("strSource"),
        "ingredients": ingredients,
    }


def main() -> None:
    """Fetch, normalize, save, and report the current data size."""
    recipes = [compact_recipe(meal) for meal in fetch_recipes()]
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(json.dumps(recipes, indent=2), encoding="utf-8")
    print(f"Loaded {len(recipes)} recipe records from TheMealDB.")
    print(f"Saved cache to {DATA_PATH.relative_to(Path(__file__).parent)}")


if __name__ == "__main__":
    main()

