# AI Use Log

## 2026-12-07 - Proposal and starter

- **Asked:** I asked Codex to interpret the SI 507 capstone requirements, compare the two approved pre-proposal ideas, and prepare a small working starter for an ingredient-based recipe finder.
- **Kept:** I kept the recipe-finder direction, TheMealDB data source, public GitHub repository, and the initial fetch-and-cache script because they matched the approved proposal and produced a verifiable real-data result.
- **Changed / why:** I chose the recipe direction rather than the Citi Bike alternative because it was feasible within the remaining time and naturally supported three user-facing exploration modes.

## 2026-12-08 - Check-in document

- **Asked:** I asked Codex to turn the project direction, repository link, and working terminal output into the required combined proposal and check-in PDF.
- **Kept:** I kept the three required sections (Direction, Progress, Confirmation), the A grade target, and the verified output showing 40 records loaded.
- **Changed / why:** I requested a plain black-and-white academic layout instead of the first decorative design so the submission looked like a normal course document.

## 2026-12-11 - Final implementation

- **Asked:** I asked Codex to implement the final repository against the Canvas deliverable and rubric: modular source code, domain classes and invariants, an inverted ingredient index with a direct-scan oracle, three Streamlit modes, pytest coverage, the final SPEC, benchmark evidence, README commands, and a video plan.
- **Kept:** I kept the normalized exact-match contract, posting-set intersection/union, shared deterministic ranking, Jaccard comparison mode, full A-Z data refresh, falsification test, and the separation among model, data, index, analytics, and interface modules. These choices are specific enough to explain and test.
- **Changed / why:** The starter fetched only names beginning with A; I expanded it to A-Z and checked in 790 recipes so the interface and performance comparison use a meaningful real-data collection. I also reduced the benchmark workload after the first run was unnecessarily slow, while preserving repeated-query median timing on the same real dataset.
- **Review responsibility:** I will run the fresh-clone instructions, inspect the tests and SPEC next to the code, and explain the index, oracle, falsification line, benchmark, and limitations in my own recorded walkthrough before submitting.
