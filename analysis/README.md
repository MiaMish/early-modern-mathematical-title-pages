# Reproduce the article analyses

From the package root, with Python 3.10 or newer:

```sh
python3 -m pip install -r analysis/requirements.txt
python3 analysis/reproduce.py
```

The second command regenerates and checks the article's analytical results in `results/article/`. Use `--output /path/to/temporary-results` to keep the distributed reference outputs unchanged. Existing tables/classifications are read, never rebuilt or modified by this command. No network, research repository, manuscript checkout, external source archive, API credentials or LLM service is required after dependencies are installed.

`python3 analysis/check_results.py` checks existing outputs without regenerating them. The 53-entry checklist is `inputs/manuscript_claims.csv`; output coverage is `results/article/claim_coverage.csv`. Fifty quantitative entries are checked. The illustrative facsimiles and externally cited historical claims are distinguished from computational results. The author-confirmed correction of Pacioli's figure count to 129 is recorded in the source-review note and checked against the retained wording. This issue is resolved; no transcription or classification changed.

The package provides CSV data for all five manuscript tables, reusable TeX fragments, current corpus/format/language/city/illustration statistics, the chronological chart, inventories of supporting records, seven reviewed-indicator models and a separate historical exploratory model family. `input_manifest.json` records actual input/code hashes and software versions. Matplotlib's chart style differs from the manuscript's manually styled chart; the numerical series agree. Illustrative source images are indexed with rights/source references and are not redrawn or fetched.

Dataset reconstruction is a separate, standard-library-only task: `python3 scripts/check_standalone.py`. That script validates the release and checks an isolated byte-identical rebuild, refreshing validation records and checksums; it does not fit the article models. Run both levels before publication. See [METHODS.md](METHODS.md) for all denominator, category and modelling rules, and [../provenance/METHODS.md](../provenance/METHODS.md) for annotation attribution and reconstruction limits.

`requirements.txt` pins the direct dependencies used for verification. `requirements-lock.txt` records the full tested Python 3.12 environment; platform-specific wheels need not be byte-identical. Dataset reconstruction does not require these third-party packages. Model comparisons use relative tolerance 1e-7 / absolute tolerance 1e-9; counts and table cells are exact. PNG/SVG metadata and font rendering are not required to be byte-identical across platforms.
