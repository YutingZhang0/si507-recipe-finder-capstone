# Final Video Walkthrough (3-5 minutes)

This follows the required order. Speak naturally rather than reading every line verbatim.

## 0:00-1:45 - Show the system running

Start with:

```powershell
streamlit run app.py
```

Say: "This is Pantry Recipe Finder, built from real TheMealDB records. It has three exploration modes."

1. **Find by ingredients:** select two common ingredients such as `garlic` and `onion`. Show `all`, then `any`. Explain that the result evidence lists which query ingredients matched and which were missing. Say that this mode uses the inverted index.
2. **Browse the collection:** select Category or Cuisine/area, choose one group, and open a recipe. Point out the source, ingredients, and instructions.
3. **Compare similar recipes:** choose a reference recipe and show the Jaccard scores plus shared ingredients for the closest recipes.

## 1:45-2:45 - Explain the DS&A decision

Open `SPEC.md` at Section 3. Say:

"I chose an inverted index from each normalized ingredient to a set of recipe IDs. The alternative is scanning every recipe for every query. The index costs O(R times I) to build, then reuses posting-set intersection or union. A scan costs O(R times Q) on every search. Both implementations share normalization and ranking, so they should return the same ordered results. The index is especially better for repeated selective queries because it does not revisit unrelated recipes. For a single query on a tiny dataset, the direct scan can be simpler, so my spec does not claim the index always wins after build time."

Open `BENCHMARK.md` and state the observed dataset size, timings, and speedup.

## 2:45-3:35 - Read and test the falsification line

Open `SPEC.md` Section 4 and read the bold sentence exactly.

Then open `tests/test_index.py` at `test_falsification_line_index_matches_scan_on_checked_in_data`. Say:

"This test uses direct scan as an independent oracle. It checks every distinct single ingredient and several multi-ingredient queries under both all and any modes. It would catch a missing posting, a wrong union or intersection, normalization drift, or inconsistent ranking."

Run:

```powershell
pytest -q
```

Show that all tests pass.

## 3:35-4:10 - State one limitation

Say:

"One important limitation is that ingredient matching is exact after normalization, not semantic. For example, bell pepper and red pepper may be different keys even when a cook could substitute one for the other. The app also does not guarantee dietary or allergen safety, so users must check the original recipe."

End by showing the GitHub repository root with `SPEC.md`, `AI_LOG.md`, tests, source code, data, README, and the Streamlit app.
