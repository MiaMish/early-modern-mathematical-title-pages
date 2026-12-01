# Title Pages of Early Modern Mathematical Books (1482–1705): Transcriptions, Metadata and Semantic Classifications

**Mia Joskowicz · Version 1.0.0**

This dataset accompanies *Framing Communities of Learning: Title Pages of Euclid’s Elements and Early Modern Mathematical Education*. It documents how early modern mathematical title pages advertised editorial interventions, scholarly authority, institutional affiliations and educational purposes.

## Scope and data access

The package stores **805 bibliographical records**, with **762 active analytical items: 272 adaptations of Euclid’s Elements and 490 other mathematical works**, dated 1482–1705. The 43 inactive records remain stored. Reprints count separately. Active membership is `in_comparison_1482_1705=yes` in `data/annotations.csv`, joined to `data/items.csv` by `item_id`.

Browse [data/](data/) or download/clone this repository. Tables are UTF-8 CSV; identifiers should be read as text. Start with [items.csv](data/items.csv), [the codebook](CODEBOOK.md) and [datapackage.json](datapackage.json), which defines schemas, keys and missing values. Texts are in [sources/transcriptions/](sources/transcriptions/); image and text paths are recorded in `data/title_pages.csv`.

| Location | Contents |
|---|---|
| [data/](data/) | Eleven linked tables of items, sources, people, places, classifications, annotations, segments and evidence. |
| [sources/](sources/) | 792 retained transcriptions and 25 permitted matching-copy images. File totals differ from active-corpus totals. |
| [scripts/](scripts/) | Reconstruction and validation software with frozen inputs, schemes, prompts and corrections. |
| [analysis/](analysis/README.md) | Article analysis software, methods, dependencies and the 53-entry reproducibility inventory. |
| [results/article/](results/article/) | Article tables, numerical data, chart, model results and supporting record inventories. |
| [results/credentials/](results/credentials/) | Supplementary credential tables with separately documented denominators. |
| [provenance/](provenance/METHODS.md) | Annotation attribution, historical decisions, source acknowledgements and rights inventories. |
| [validation/](validation/README.md) | Dataset and article verification records. |

## Reproduce

From the repository root, using Python 3.10 or newer:

```sh
# Dataset reconstruction and validation: standard library only.
python3 scripts/check_standalone.py

# Article tables, descriptive statistics, chart and statistical models.
python3 -m pip install -r analysis/requirements.txt
python3 analysis/reproduce.py --output /path/to/temporary-results
```

The first command validates the package and tests an isolated byte-identical rebuild from frozen inputs, refreshing validation records and checksums. The second uses NumPy, SciPy and Matplotlib, checks results against the bundled references and writes to the chosen directory. See [analysis instructions](analysis/README.md) and [analytical methods](analysis/METHODS.md) for scopes, denominators, clustering and multiple-comparison corrections. Neither workflow needs the research repository, external APIs or LLM services after dependencies are installed.

## Interpretation and limitations

Agents made item-specific readings under author-defined or approved rules, with author oversight, corrections and specified resolutions. Review status does **not** imply individual author verification of every classification or independent human double coding. Frozen annotation inputs support reconstruction of the release; the complete original LLM-assisted annotation execution context was not preserved.

Categories overlap. Missing, negative, uncertain and unassessed values are distinct; denominators depend on category and analytical purpose. Current source-reviewed classifications are separate from retained historical keyword/heuristic measures. Title pages document advertised presentation, rather than actual readership, teaching, circulation or complete book contents. Source-copy matching and sparse/repeated textual evidence impose further limits described in [the codebook](CODEBOOK.md) and methods.

## Citation, acknowledgements and licensing

Cite Mia Joskowicz, *Title Pages of Early Modern Mathematical Books (1482–1705): Transcriptions, Metadata and Semantic Classifications*, version 1.0.0; machine-readable details are in [CITATION.cff](CITATION.cff). [SHA256SUMS](SHA256SUMS) records file fixity.

Original research contributions and study transcriptions are **CC BY 4.0**; software is **MIT**. Imported Euclid in Print release-2 material retains **CC BY-NC 4.0** conditions; BnF descriptive metadata retains **Etalab Open Licence** attribution. Image rights are copy-specific. See [LICENSE.md](LICENSE.md) and [source rights](provenance/RIGHTS_REVIEW.md) for scopes and attribution.

This dataset uses bibliographical metadata from the [Universal Short Title Catalogue (USTC), University of St Andrews](https://www.ustc.ac.uk/). Source identifiers, URLs and frozen snapshot provenance are retained.
