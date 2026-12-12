# Pantry Recipe Finder

Pantry Recipe Finder is an SI 507 capstone project that helps users search and explore real recipes from [TheMealDB](https://www.themealdb.com/docs_api_guide.php). It uses an inverted index from normalized ingredients to recipe IDs and compares that design with a direct scan of every recipe.

## Features

The Streamlit interface provides three distinct exploration modes:

1. **Find by ingredients** - use indexed `all` or `any` matching and see exact match evidence.
2. **Browse the collection** - filter by recipe category or cuisine/area and open full recipe details.
3. **Compare similar recipes** - rank recipes with Jaccard ingredient-set similarity and show shared ingredients.

The checked-in cache currently contains **790 real recipes** and **946 normalized ingredient keys**. See `SPEC.md` for the exact contract and limitations.

## Requirements

- Python 3.11 or newer
- Internet access only when refreshing the data; the app and tests use the checked-in cache

## Fresh-clone setup and exact commands

```powershell
git clone https://github.com/YutingZhang0/si507-recipe-finder-capstone.git
cd si507-recipe-finder-capstone
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

macOS or Linux activation equivalent:

```bash
source .venv/bin/activate
```

### Get or refresh the data

The repository already includes `data/recipes.json`, so this step is optional for grading. To refresh all names from A through Z:

```powershell
python fetch_data.py
```

To fetch a smaller subset while developing:

```powershell
python fetch_data.py --letters abc
```

### Run the tests

```powershell
python -m pytest -q
```

### Run the performance comparison

```powershell
python benchmark.py
```

The recorded run and interpretation are in `BENCHMARK.md`.

### Start the interface

```powershell
python -m streamlit run app.py
```

Open the local URL printed by Streamlit, normally `http://localhost:8501`.

## Repository structure

```text
app.py                 Streamlit interface
benchmark.py           indexed-search versus direct-scan timing
fetch_data.py          TheMealDB ingestion and cache refresh
recipe_finder/         domain models, data loading, index, and analytics
tests/                 pytest contracts and falsification test
data/recipes.json      checked-in real-data snapshot
SPEC.md                system, data, DS&A, and falsification contracts
AI_LOG.md              AI-assisted build log
VIDEO_SCRIPT.md        required 3-5 minute walkthrough plan
```

## Data and safety note

TheMealDB supplies the recipe text and labels. This project does not verify instructions, allergens, nutrition, cultural labels, or ingredient substitutions. Always check the original recipe and make independent dietary decisions.
