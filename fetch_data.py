"""Download and cache recipe records from the public TheMealDB API."""

from __future__ import annotations

import argparse
import json
import string
from pathlib import Path
from urllib.request import Request, urlopen


API_URL = "https://www.themealdb.com/api/json/v1/1/search.php?f={}"
DATA_PATH = Path(__file__).parent / "data" / "recipes.json"


def fetch_recipes(letters: str = string.ascii_lowercase) -> list[dict]:
    """Return de-duplicated recipes whose names begin with ``letters``."""
    recipes_by_id: dict[str, dict] = {}
    for letter in letters:
        request = Request(
            API_URL.format(letter.lower()),
            headers={"User-Agent": "SI507-capstone/1.0"},
        )
        with urlopen(request, timeout=30) as response:
            payload = json.load(response)
        meals = payload.get("meals") or []
        if not isinstance(meals, list):
            raise ValueError("TheMealDB returned an unexpected meals field")
        for meal in meals:
            recipe_id = str(meal.get("idMeal", "")).strip()
            if recipe_id:
                recipes_by_id[recipe_id] = meal
    return list(recipes_by_id.values())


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
        "thumbnail_url": meal.get("strMealThumb"),
        "ingredients": ingredients,
    }


def main() -> None:
    """Fetch, normalize, save, and report the current data size."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--letters",
        default=string.ascii_lowercase,
        help="Initial letters to fetch (default: a-z).",
    )
    args = parser.parse_args()

    letters = "".join(dict.fromkeys(c for c in args.letters.lower() if c.isalpha()))
    if not letters:
        raise SystemExit("Provide at least one alphabetic character with --letters.")

    recipes = [compact_recipe(meal) for meal in fetch_recipes(letters)]
    recipes.sort(key=lambda recipe: (recipe["name"] or "").casefold())
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(json.dumps(recipes, indent=2), encoding="utf-8")
    print(f"Loaded {len(recipes)} recipe records from TheMealDB.")
    print(f"Initial letters fetched: {letters}")
    print(f"Saved cache to {DATA_PATH.relative_to(Path(__file__).parent)}")


if __name__ == "__main__":
    main()
