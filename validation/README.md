# Dataset validation records

Publication fixity and isolated-copy checks exclude Git internals, caches, virtual environments and OS metadata through `scripts/publication_files.py`. Running checks from the standalone Git repository does not add `.git/` objects or hooks to the dataset manifest.

These records document dataset integrity and the two reproducibility levels.

- `standalone_rebuild.json`: schema, key, value, evidence, rights, frozen-membership and isolated rebuild checks.
- `semantic_coverage.json`: verified-source and 23-category coverage, including explicit missing-source scope.
- `article_reproduction.json`: dataset-only article verification, with computational and source-indexed entries distinguished.
- `metadata_audit.json`: known missing metadata and relationship flags; an inventory, not a mandate for further enrichment.

From the dataset directory, run `python3 scripts/build_dataset.py` and `python3 scripts/check_standalone.py`. The latter refreshes these reports and `SHA256SUMS`. It creates only a temporary isolated copy, which is removed automatically; it creates no ZIP or releases directory.
