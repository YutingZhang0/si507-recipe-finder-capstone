# Pantry Recipe Finder Specification

## 1. System claim

Pantry Recipe Finder helps a user explore a checked-in collection of real recipes from TheMealDB in three ways: search by pantry ingredients, browse recipes by category or cuisine/area, and compare recipes by ingredient-set similarity. The ingredient-search input is a list of ingredient names plus an `all` or `any` match rule. Its output is a deterministic ranked list with the matched and missing query ingredients for every result. Browsing outputs recipes in a selected group, and comparison outputs Jaccard similarity scores and the shared ingredients that produced each score.

The system guarantees exact matching after the normalization rules below. It does not infer synonyms, substitute ingredients, dietary safety, nutritional value, recipe quality, or whether the user has sufficient quantities.

## 2. Data contract

### Source

The data comes from the public [TheMealDB API](https://www.themealdb.com/docs_api_guide.php). `fetch_data.py` calls the documented `search.php?f=<letter>` endpoint for the requested initial letters, de-duplicates records by `idMeal`, sorts them by name, and writes `data/recipes.json`. The checked-in cache makes grading reproducible when the network is unavailable.

### Fields used

- `idMeal` becomes the non-empty string `id` and uniquely identifies a recipe.
- `strMeal`, `strCategory`, `strArea`, and `strInstructions` become name, category, area, and instructions.
- `strIngredient1` through `strIngredient20` are paired with `strMeasure1` through `strMeasure20`; blank ingredient slots are discarded.
- `strSource` and `strMealThumb` become optional source and image URLs.

### Cleaning and assumptions

Ingredient matching strips leading and trailing whitespace, applies Unicode-aware case folding, replaces hyphens and punctuation with spaces, and collapses repeated spaces. Duplicate normalized ingredients inside one recipe keep their first measure. Missing category or area values become `Unknown`; missing instructions and URLs become empty strings. A cached record is invalid if its ID or name is blank, it has no ingredients, a recipe ID is duplicated, or two ingredient names in one recipe normalize to the same key after cleaning.

The system assumes TheMealDB returns JSON with a top-level `meals` list or `null`, recipe IDs are stable, and ingredient slots follow the numbered field convention. The cache is a snapshot, not a claim of completeness or freshness.

## 3. Data-structure and algorithm decision

### Chosen approach: inverted index

`InvertedIngredientIndex` stores a dictionary from each normalized ingredient to a frozen set of recipe IDs, plus a dictionary from IDs to `Recipe` objects. Building the index costs `O(R * I)` time and space, where `R` is the number of recipes and `I` is the average ingredients per recipe. An `all` query intersects `Q` posting sets; an `any` query unions them. Excluding result construction and sorting, lookup costs approximately `O(Q + sum(Pq))`, where `Pq` is the size of each accessed posting list. Constructing evidence costs `O(K * Q)` for `K` matched recipes, and deterministic sorting costs `O(K log K)`.

### Alternative: direct scan

`direct_scan_search` examines the ingredient set of every recipe for every query. It requires no extra index beyond the loaded recipes, but each lookup costs `O(R * Q)` average set-membership checks, plus the same `O(K * Q + K log K)` evidence and ranking cost.

### Why the decision matters

Both implementations deliberately share normalization and ranking, so they must return identical ordered results. The index is better for an interactive app because its one-time build cost is reused across many searches. The difference is most visible for selective queries or repeated workloads: the scan still visits every recipe, while the index begins with only the relevant posting sets. `benchmark.py` measures the two implementations on the checked-in real data, and `BENCHMARK.md` records the observed median timings. For one query on a tiny dataset the scan may be simpler and fast enough; the project does not claim the index always wins after including build time.

### Recipe comparison

The comparison mode represents each recipe as a set of normalized ingredients and computes Jaccard similarity: `|A intersection B| / |A union B|`. Comparing one recipe with every other recipe costs `O(R * I)` and sorting costs `O(R log R)`.

## 4. Falsification line

**If indexed search returns a different ordered list of recipe IDs than direct-scan search for any normalized single-ingredient query in the checked-in dataset under either `all` or `any` mode, the ingredient-search contract is broken.**

## Limitations

- Exact normalized strings are not semantic synonyms: `bell pepper` and `red pepper` can remain different keys.
- TheMealDB is curated by a third party; the project does not verify instructions, allergens, or cultural labels.
- Similarity treats all ingredients equally and ignores quantities, cooking method, and ingredient importance.
- Timing results depend on hardware, Python version, dataset snapshot, and query distribution.
