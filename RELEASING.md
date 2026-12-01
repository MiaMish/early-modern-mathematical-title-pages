# Future publication workflow

This repository is the curated publication package, with a fresh Git history. It is **private** pending a separate publication instruction. Version 1.0.0 is prepared, not published: no GitHub release or Zenodo deposit has been created and no DOI or actual publication date has been assigned by this preparation work.

## Verify a candidate

Use Python 3.10+ and install `analysis/requirements.txt` in an environment outside the package. From this repository root:

```sh
python3 scripts/check_standalone.py
python3 analysis/reproduce.py --output /path/to/temporary-article-check
```

The first validates and reconstructs an isolated copy using only the standard library, refreshing validation/checksums. It excludes `.git`, caches, OS metadata and virtual environments. The second reproduces all article results and checks them against the bundled references; a temporary output keeps the distributed PNG/SVG and manifests unchanged. Neither needs the original research repository, external APIs or LLM services. Review any tracked diff after verification and commit only accepted package changes. Preserve fixed membership and dated provenance; new scientific changes require an explicit reviewed revision.

When preparing a later version, update this package from the reviewed preparation source using the maintainer's explicit export/update mechanism, or make an equivalent reviewed package change. Do not copy research archives or import the preparation repository's Git history. Normal reconstruction/reuse never depends on that maintainer source.

## Publish version 1.0.0 — only after a separate instruction

1. Retain the USTC metadata acknowledgement and the author’s recorded inclusion decision in `provenance/RIGHTS_REVIEW.md`. Preserve EiP release-2 CC BY-NC 4.0 conditions, BnF Etalab attribution and copy-specific image rights; the original-research CC BY / code MIT split is not a blanket relicensing grant.
2. Confirm manuscript qualifications and the exact candidate commit. The Pacioli count is already author-confirmed as 129. Re-run both checks above, review checksums and commit the final package. Keep `CITATION.cff`, `.zenodo.json` and `zenodo-metadata.json` consistent at version `v1.0.0`. Do not invent a DOI or publication date in advance.
3. On the author's explicit publication instruction, **make the repository public**. No visibility change is part of the current preparation.
4. Sign into Zenodo with the linked GitHub account. In the account's GitHub settings, **Sync now**, find `MiaMish/early-modern-mathematical-title-pages`, and enable it for Zenodo. Do this before creating the release. Both metadata files exist; Zenodo uses `.zenodo.json` in preference to `CITATION.cff` for its GitHub integration.
5. On GitHub, create and publish release **`v1.0.0`** from the checked commit, with the matching tag and a concise description of the dataset and two reproducibility levels. Check the Zenodo ingestion result and record metadata/licence exceptions. If GitHub integration is unsuitable for this dataset, use a manually reviewed dataset deposit from the same curated package instead; do not publish both routes accidentally.
6. Once Zenodo has assigned the identifier, verify the archived files and record title, creator, version and rights. Record the assigned DOI and actual date in citation/manuscript records. Do not rewrite or move an already published version's Git tag merely to insert the DOI; subsequent metadata/file changes require an explicit versioning decision.

The above steps are instructions for a future authorised publication, not commands executed during this private export. Official references: [enable a GitHub repository](https://help.zenodo.org/docs/github/enable-repository/), [Zenodo GitHub archiving](https://help.zenodo.org/docs/github/), [Zenodo JSON metadata](https://help.zenodo.org/docs/github/describe-software/zenodo-json/).
