"""Streamlit interface for ingredient search and recipe exploration."""

from __future__ import annotations

import streamlit as st

from recipe_finder.analytics import filter_recipes, group_counts, most_similar
from recipe_finder.data import distinct_values, load_recipes
from recipe_finder.index import InvertedIngredientIndex
from recipe_finder.models import Recipe


st.set_page_config(page_title="Pantry Recipe Finder", page_icon="🍲", layout="wide")


@st.cache_data
def get_recipes() -> list[Recipe]:
    """Load the checked-in cache once per Streamlit session."""
    return load_recipes()


@st.cache_resource
def get_index(recipes: tuple[Recipe, ...]) -> InvertedIngredientIndex:
    """Build the immutable inverted index once for repeated queries."""
    return InvertedIngredientIndex(recipes)


def show_recipe(recipe: Recipe, *, expanded: bool = False) -> None:
    """Render one recipe with ingredients, instructions, and provenance."""
    with st.expander(f"{recipe.name} · {recipe.category} · {recipe.area}", expanded=expanded):
        left, right = st.columns([1, 2])
        with left:
            if recipe.thumbnail_url:
                st.image(recipe.thumbnail_url, use_container_width=True)
        with right:
            st.markdown("**Ingredients**")
            st.markdown(
                "\n".join(
                    f"- {item.measure + ' ' if item.measure else ''}{item.name}"
                    for item in recipe.ingredients
                )
            )
        st.markdown("**Instructions**")
        st.write(recipe.instructions or "No instructions were supplied by the source.")
        if recipe.source_url:
            st.link_button("Open original source", recipe.source_url)


recipes = get_recipes()
index = get_index(tuple(recipes))

st.title("🍲 Pantry Recipe Finder")
st.caption(
    f"Explore {len(recipes):,} real recipes from TheMealDB. "
    "Ingredient names are normalized for exact, reproducible matching."
)

mode = st.sidebar.radio(
    "Exploration mode",
    ["Find by ingredients", "Browse the collection", "Compare similar recipes"],
)

if mode == "Find by ingredients":
    st.header("Find recipes from your pantry")
    st.write(
        "This mode uses the inverted ingredient index: each selected ingredient maps "
        "directly to the set of recipes that contain it."
    )
    ingredient_options = sorted(index.postings, key=str.casefold)
    selected = st.multiselect(
        "Ingredients you have",
        ingredient_options,
        placeholder="Choose one or more ingredients",
    )
    match_label = st.radio(
        "Match rule",
        ["Require every selected ingredient", "Match at least one selected ingredient"],
        horizontal=True,
    )
    limit = st.slider("Maximum results", 1, 25, 10)
    search_mode = "all" if match_label.startswith("Require") else "any"
    results = index.search(selected, mode=search_mode)
    if selected:
        st.success(f"Found {len(results)} matching recipe(s). Showing up to {limit}.")
        for result in results[:limit]:
            st.caption(
                f"Matched: {', '.join(result.matched) or 'none'}"
                + (f" · Missing: {', '.join(result.missing)}" if result.missing else "")
            )
            show_recipe(result.recipe)
    else:
        st.info("Choose ingredients to begin. Popular options are listed below.")
        st.write(
            ", ".join(f"{name} ({count})" for name, count in index.popular_ingredients(15))
        )

elif mode == "Browse the collection":
    st.header("Browse categories and cuisines")
    group_label = st.radio("Group recipes by", ["Category", "Cuisine / area"], horizontal=True)
    attribute = "category" if group_label == "Category" else "area"
    values = distinct_values(recipes, attribute)
    selected_value = st.selectbox(f"Choose {group_label.lower()}", values)
    matches = filter_recipes(recipes, attribute, selected_value)
    st.metric("Recipes in this group", len(matches))
    with st.expander("Collection summary"):
        st.dataframe(
            [{group_label: name, "Recipes": count} for name, count in group_counts(recipes, attribute)],
            use_container_width=True,
            hide_index=True,
        )
    for recipe in matches:
        show_recipe(recipe)

else:
    st.header("Compare recipes by shared ingredients")
    st.write(
        "Jaccard similarity divides the number of shared ingredients by the number of "
        "distinct ingredients across both recipes."
    )
    recipes_by_name = {recipe.name: recipe for recipe in recipes}
    selected_name = st.selectbox("Reference recipe", sorted(recipes_by_name, key=str.casefold))
    limit = st.slider("Number of similar recipes", 1, 10, 5)
    reference = recipes_by_name[selected_name]
    show_recipe(reference, expanded=True)
    st.subheader("Most similar recipes")
    for candidate, score, shared in most_similar(reference, recipes, limit=limit):
        st.markdown(f"**{candidate.name}** — similarity `{score:.3f}`")
        st.caption(f"Shared ingredients: {', '.join(shared) if shared else 'none'}")
        show_recipe(candidate)
