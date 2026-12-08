# Ingredient-Based Recipe Finder

This SI 507 capstone project will help users find recipes that match ingredients they already have. The project uses recipe records from [TheMealDB](https://www.themealdb.com/docs_api_guide.php) and will compare a direct scan of all recipes with an inverted index from normalized ingredients to recipe IDs.

## Current check-in

The current starter downloads real recipe records whose names begin with `a`, stores a compact local cache, and prints the number of records loaded.

```powershell
python fetch_data.py
```

The full project will add a Streamlit interface, three exploration modes, pytest coverage, `SPEC.md`, and `AI_LOG.md`.

