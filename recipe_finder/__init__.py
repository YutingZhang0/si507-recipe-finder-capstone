"""Ingredient-based recipe search and exploration package."""

from .index import InvertedIngredientIndex, SearchResult
from .models import Ingredient, Recipe

__all__ = ["Ingredient", "Recipe", "InvertedIngredientIndex", "SearchResult"]
