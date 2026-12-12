"""Domain models for recipes and ingredients."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any, Iterable


_SPACE_RE = re.compile(r"\s+")
_PUNCTUATION_RE = re.compile(r"[^a-z0-9 ]+")


def normalize_ingredient(value: str) -> str:
    """Return a stable ingredient key used by both search implementations."""
    lowered = value.strip().casefold().replace("-", " ")
    without_punctuation = _PUNCTUATION_RE.sub(" ", lowered)
    return _SPACE_RE.sub(" ", without_punctuation).strip()


@dataclass(frozen=True, slots=True)
class Ingredient:
    """An ingredient name and optional measure.

    Invariants:
    - ``name`` is non-empty after whitespace is stripped.
    - ``normalized_name`` is the single canonical key used for indexing.
    """

    name: str
    measure: str = ""

    def __post_init__(self) -> None:
        cleaned_name = self.name.strip()
        if not normalize_ingredient(cleaned_name):
            raise ValueError("ingredient name must not be empty")
        object.__setattr__(self, "name", cleaned_name)
        object.__setattr__(self, "measure", self.measure.strip())

    @property
    def normalized_name(self) -> str:
        """Return the normalized ingredient key."""
        return normalize_ingredient(self.name)


@dataclass(frozen=True, slots=True)
class Recipe:
    """A cleaned recipe record used by search and presentation layers.

    Invariants:
    - ``recipe_id`` and ``name`` are non-empty strings.
    - A recipe contains at least one ingredient.
    - Ingredient keys are unique within a recipe after normalization.
    """

    recipe_id: str
    name: str
    category: str
    area: str
    instructions: str
    ingredients: tuple[Ingredient, ...]
    source_url: str = ""
    thumbnail_url: str = ""

    def __post_init__(self) -> None:
        recipe_id = self.recipe_id.strip()
        name = self.name.strip()
        if not recipe_id or not name:
            raise ValueError("recipe_id and name must not be empty")
        if not self.ingredients:
            raise ValueError("a recipe must contain at least one ingredient")
        keys = [ingredient.normalized_name for ingredient in self.ingredients]
        if len(keys) != len(set(keys)):
            raise ValueError("ingredient keys must be unique within a recipe")
        object.__setattr__(self, "recipe_id", recipe_id)
        object.__setattr__(self, "name", name)
        object.__setattr__(self, "category", self.category.strip() or "Unknown")
        object.__setattr__(self, "area", self.area.strip() or "Unknown")
        object.__setattr__(self, "instructions", self.instructions.strip())
        object.__setattr__(self, "source_url", self.source_url.strip())
        object.__setattr__(self, "thumbnail_url", self.thumbnail_url.strip())

    @property
    def ingredient_keys(self) -> frozenset[str]:
        """Return normalized ingredient names as an immutable set."""
        return frozenset(item.normalized_name for item in self.ingredients)

    @classmethod
    def from_dict(cls, record: dict[str, Any]) -> "Recipe":
        """Create a validated recipe from a cleaned JSON record."""
        ingredients = _deduplicate_ingredients(record.get("ingredients", []))
        return cls(
            recipe_id=str(record.get("id", "")),
            name=str(record.get("name", "")),
            category=str(record.get("category") or "Unknown"),
            area=str(record.get("area") or "Unknown"),
            instructions=str(record.get("instructions") or ""),
            source_url=str(record.get("source_url") or ""),
            thumbnail_url=str(record.get("thumbnail_url") or ""),
            ingredients=ingredients,
        )


def _deduplicate_ingredients(records: Iterable[dict[str, Any]]) -> tuple[Ingredient, ...]:
    """Keep the first occurrence of each normalized ingredient key."""
    ingredients: list[Ingredient] = []
    seen: set[str] = set()
    for record in records:
        name = str(record.get("name") or "").strip()
        if not normalize_ingredient(name):
            continue
        ingredient = Ingredient(name=name, measure=str(record.get("measure") or ""))
        if ingredient.normalized_name not in seen:
            ingredients.append(ingredient)
            seen.add(ingredient.normalized_name)
    return tuple(ingredients)
