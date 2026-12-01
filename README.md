# Title Pages of Early Modern Mathematical Books (1482–1705): Transcriptions, Metadata and Semantic Classifications

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24724057.svg)](https://doi.org/10.5281/zenodo.24724057)

**Mia Joskowicz · Version 1.0.0**

## Overview

The dataset contains bibliographical metadata, title-page transcriptions and semantic classifications of early modern mathematical books published between 1482 and 1705. The classifications concern the designation of the work, editorial practices, references to scholarly authorities, institutional affiliations, intended audiences and stated intellectual and educational aims.

The corpus comprises 762 title pages of works published in 91 cities and nine languages.

| Corpus | Title pages |
|---|---:|
| Adaptations of Euclid’s *Elements* | 272 |
| Other mathematical works | 490 |
| **Total** | **762** |

An additional 43 bibliographical records excluded from the analysis are retained in the dataset, along with documentation of their exclusion.

The dataset accompanies the research paper *Framing Communities of Learning: Title Pages of Euclid’s Elements and Early Modern Mathematical Education*.

## Release contents

| Directory | Contents |
|---|---|
| [data/](data/) | Bibliographical metadata, analytical categories, classifications and textual evidence |
| [sources/](sources/) | Title-page transcriptions and digital facsimiles where redistribution is permitted |
| [provenance/](provenance/) | Annotation methods, source acknowledgements and transcription licensing |

## Accessing the data

The data are organised into eleven linked CSV tables (UTF-8). Their fields and relationships are documented in the [codebook](CODEBOOK.md) and the machine-readable [data package](datapackage.json).

The principal tables are [items.csv](data/items.csv) and [annotations.csv](data/annotations.csv). Transcriptions are available in [sources/transcriptions/](sources/transcriptions/).

To select the 762 items analysed in the article, filter the annotations by `in_comparison_1482_1705=yes` and join the records to `items.csv` using `item_id`. Reprints are counted separately.

## Methodology

The title-page texts were analysed using an iterative, LLM-assisted procedure. The analytical categories were defined and refined by the author. LLMs were used to identify, extract and classify textual elements according to these categories, with human oversight and correction.

The categories are not mutually exclusive. Negative, uncertain and unassessed classifications are recorded separately. The analysis concerns the presentation of mathematical works on their title pages rather than their actual contents or use.

See the [codebook](CODEBOOK.md) for category definitions.

## File integrity

`SHA256SUMS` records the SHA-256 checksum of each distributed file. The machine-readable data package records table schemas, relationships, row counts and file hashes.

## Citation

Joskowicz, Mia. 2026. *Title Pages of Early Modern Mathematical Books (1482–1705): Transcriptions, Metadata and Semantic Classifications*. Version 1.0.0. Zenodo. https://doi.org/10.5281/zenodo.24724057.

The archived release is available on [Zenodo](https://doi.org/10.5281/zenodo.24724057).

See [CITATION.cff](CITATION.cff) for machine-readable citation metadata.

## Sources and licensing

Bibliographical and textual sources include [Euclid in Print, release 2](https://bibsoc.org.uk/wp-content/uploads/2025/10/Euclid_v2.pdf), the [Universal Short Title Catalogue (USTC), University of St Andrews](https://www.ustc.ac.uk/) and the [Bibliothèque nationale de France catalog](https://catalogue.bnf.fr/index.do). Individual sources and their identifiers are recorded in the dataset.

Original research contributions and transcriptions produced for this study are licensed under **CC BY 4.0**.

Imported material from *Euclid in Print* (release 2) retains its CC BY-NC 4.0 conditions. BnF descriptive metadata is subject to the Etalab Open Licence. Rights for digital facsimiles are recorded individually.

See [LICENSE.md](LICENSE.md) and the [source rights documentation](provenance/SOURCE_RIGHTS.md) for details.
