# Title-page companion dataset

This package accompanies **Framing Communities of Learning: Title Pages of Euclid’s Elements and Early Modern Mathematical Education**, by Mia Joskowicz. Version **v1.0.0** is prepared for publication in the private [publication repository](https://github.com/MiaMish/early-modern-mathematical-title-pages); no DOI or publication date is claimed.

## Corpus and contents

The active analytical corpus contains **762 items: 272 adaptations of the Elements and 490 other mathematical works**, dated 1482–1705. Reprints count separately. The package stores **805 bibliographic records**, including 30 fixed temporary holds and 13 separately authorised exclusions outside every current corpus count, rate, comparison and printing-geography analysis. Those 43 records remain preserved. Reinstatement requires an explicit recorded decision.

Membership is `in_comparison_1482_1705=yes` in `data/annotations.csv`, joined to `data/items.csv`. Exact exclusion lists and counting decisions are bundled in `scripts/inputs/`. Legacy membership category names containing “representatives” do not impose historical representative filtering on the current corpus.

| Location | Contents |
|---|---|
| `data/` | Eleven linked CSV tables: items, title pages, copy-specific sources, people/places and relationships, classification dictionary, annotations, literal segments and evidence links. |
| `sources/` | 792 retained transcription files and 25 permitted matching-copy images. File totals are not active-corpus totals; some imported texts concern inactive records. |
| `CODEBOOK.md`, `datapackage.json` | Definitions, schemas, keys, coverage and checksums. |
| `scripts/`, `scripts/inputs/` | Standard-library reconstruction/validation code, frozen readings, schemes, prompts, author decisions and correction provenance. |
| `analysis/` | Standalone article-analysis software, methods, dependencies and the 53-entry claim checklist. |
| `results/article/` | Reproduced article tables, numerical data, chart, models, record inventories and reference checks. |
| `results/credentials/` | Existing supplementary credential tables with their separately documented denominators. |
| `provenance/` | Annotation/reconstruction limits, historical reference index, extracted author-resolution crosswalk and rights-review inventories. |
| `validation/` | Current dataset validation, semantic coverage and isolated reconstruction records. |

## Reproduce

Two distinct workflows are supported from this directory:

```sh
# 1. Validate and test reconstruction from bundled frozen inputs (stdlib only).
python3 scripts/check_standalone.py

# 2. Install analysis dependencies, then reproduce and check article results.
python3 -m pip install -r analysis/requirements.txt
python3 analysis/reproduce.py
```

Python 3.10 or newer is required. Dataset reconstruction uses only the standard library. Article analysis uses NumPy, SciPy and Matplotlib. The standalone checker refreshes validation reports and `SHA256SUMS`; `python3 scripts/validate_dataset.py` performs validation alone. `python3 scripts/build_dataset.py` regenerates tables/documentation from frozen inputs. Analysis defaults to `results/article/`; use `--output /path/to/temporary-results` to preserve distributed outputs. [Analysis instructions](analysis/README.md) and [methods](analysis/METHODS.md) document all scopes, filters, denominators, clustering, correction families and expected results.

Both workflows operate without the research/manuscript repositories, external APIs, unpublished archives or LLM services. Reproduction begins with frozen annotation decisions. The complete original LLM-assisted annotation execution context was not preserved and is not claimed to be regenerable.

## Interpretation and review

Core review covers all 762 active accepted title texts: 740 image-based readings and 22 author-verified EiP texts without local images. Agents made item-specific readings under author-defined/approved rules; the author supplied oversight, corrections and specified resolutions. This is not independent human double coding or individual author verification of every agent interpretation. Author verification of a transcription is distinct from semantic review and redistribution permission.

Categories overlap. Missing scope, unavailable sources, uncertain readings and negative decisions are distinct. Binary rates use category-specific yes+no denominators; some descriptive tables instead use all assessed or all eligible pages. Credential types include source authors and accompanying-work contributors where defined. Metadata profiles/identities and study regions have the limits stated in the methods. Title pages show advertised presentation, not actual readership, teaching, circulation or complete contents.

Historical lexical/heuristic classifications retain their original definitions and provenance. They are separate from source-reviewed semantic readings. Historical novelty is a keyword marker, not a reviewed innovation census, and its original exploratory correction family is published separately from the seven reviewed Elements tests. Dated historical populations are not current corpus denominators.

Numerical article results reproduce against the frozen references. Illustrative facsimiles and externally cited historical claims are source-indexed separately. The author confirmed Pacioli's 129 figures and the manuscript was corrected accordingly. The retained wording and classifications are unchanged; this source-number issue is resolved.

## Provenance, rights and citation

Necessary historical schemes, readings, recovered prompts, author corrections and methodological decisions remain bundled. Detailed history is in `CHANGELOG.md` and dated provenance. Original historical attachment paths do not imply their bytes are distributed; [provenance methods](provenance/METHODS.md) and `provenance/REFERENCES.csv` identify that boundary.

Original research contributions and independently produced study transcriptions are CC BY 4.0; code is MIT. Imported **Euclid in Print, release 2 (May 2025)** material retains **CC BY-NC 4.0** conditions. BnF descriptive metadata uses the **Etalab Open Licence** with source attribution. Only 25 matching-copy permitted images are bundled; image rights remain separate. This dataset uses bibliographical metadata from the [Universal Short Title Catalogue (USTC), University of St Andrews](https://www.ustc.ac.uk/), acknowledged with retained source identifiers and provenance. The focused [rights review](provenance/RIGHTS_REVIEW.md) records source-level bases and the author’s decision to retain this metadata. Historical unknown fields remain as provenance, not hundreds of individual permissions questions. No blanket licence clears third-party imports.

Use `CITATION.cff` for citation details and `SHA256SUMS` for fixity. `zenodo-metadata.json` prepares deposit metadata; `.zenodo.json` provides matching GitHub-release metadata. Neither constitutes a published deposit. Add an assigned DOI and actual date only when publication occurs.

See [RELEASING.md](RELEASING.md) for private-repository checks and the explicit steps to publish version 1.0.0 later. No public release or Zenodo deposit has been created.
