# Maintaining the release

Maintain stable item identifiers and preserve dated correction and annotation provenance. Record version-level changes in [CHANGELOG.md](CHANGELOG.md); retain detailed methodological history under [provenance/](provenance/). Scientific revisions must state their effects on membership, definitions and article results.

After an accepted change, regenerate affected outputs at the generator level and run both workflows in [README.md](README.md#reproduce). Use a temporary article output directory when checking the distributed reference results. Review tracked differences and refresh `SHA256SUMS`; never include Git internals, caches, virtual environments or local verification controllers.

Keep the dataset title, creator and version consistent in `CITATION.cff`, `.zenodo.json` and generated `datapackage.json`. `.zenodo.json` is the authoritative Zenodo metadata for GitHub integration. For a manual API deposit, generate the wrapper when needed rather than maintaining a second metadata copy:

```sh
python3 -c 'import json; print(json.dumps({"metadata": json.load(open(".zenodo.json"))}, indent=2))' > /path/outside/repository/zenodo-api.json
```

Validate citation and publication metadata against the applicable schemas. Retain the CC BY original-contribution / MIT software distinction and all third-party exceptions. Record assigned persistent identifiers and actual publication dates only when available. Create version tags and release archives from checked commits; do not move a published tag to incorporate later changes.
