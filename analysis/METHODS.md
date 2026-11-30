# Article analytical methods

## Population and units

Select released annotations `in_comparison_1482_1705=yes` and join by `item_id`. There are 762 active items: 272 with `bibliographic_category=Elements` and 490 other mathematical works. All 805 stored records remain distributed. The fixed 30 holds and 13 full-transcription exclusions do not enter any current item denominator. Reprints count separately. Do not apply historical representative filtering. Missing rows outside an extension's scope are not negative findings.

The original review JSONs retain their dated populations as provenance. Current analyses use released decisions; they do not overlay historical readings. The 53-entry inventory records the article source locations and category mappings as audited on 30 November 2026. Repeated abstract/conclusion totals are covered by the same calculation, rather than treated as independent measurements.

## Descriptive results

Publication date is `year_start`. Chronology uses inclusive 1482–1499, 1500–1524, …, 1675–1699, 1700–1705 intervals; the end intervals are partial. City coverage is distinct normalized printing-place IDs. Two other-mathematics records without printing places remain in item denominators. Language coverage splits comma-separated metadata labels into individual languages; it is not a count of exclusive language combinations. Missing Elements format is Unknown and remains in the denominator. Illustration presence uses the released `has_illustration` states, not advertised visual-aid keywords.

Editorial-table categories are `tp_selection`, `tp_addition`, `tp_translation`, `tp_commentary_explanation`, `tp_demonstration`, `tp_correction`, `tp_brevity`, `tp_restoration_claim`, `tp_philological_method`, `tp_symbolic_method`. Table proportions are yes/272, including uncertain readings in the denominator. `category_summary.csv` also gives yes/(yes+no) separately. General benefit, ease, ancient scholarly authority, explicit book coverage and explanatory role are distinct categories; do not merge them based on similar labels.

Euclid-use scope is the 52 active other-mathematical items with `tp_euclid_named=yes`. Nine `euclid_use_` functions overlap. Article percentages use yes/52. Interpretation and correction/contestation each have one uncertain decision, so their binary denominators are 51; both rates are supplied. Item-level rationales, subtypes and exact prior evidence are reused without new coding.

Credential language rows normalize labels alphabetically into exclusive combinations. Greek-Latin combines the two metadata orderings. Other combines Arabic-Latin, French-Latin, German-Latin and Greek. Denominators are credential-presence yes+no within the language, not credential-positive items. Type positives exclude uncertainty, which stays in the language denominator. The six types overlap. Separate conditional credential tables retain the existing 137/175/312 credential-positive denominators. All manuscript table percentages use one decimal, half-up rounding, reproducing 45/144=31.3% and 3/48=6.3%. Numerical computations retain full precision.

Jesuit marking uses `tp_jesuit_affiliation`, not the historical heuristic union or inferred biographical identity. Descriptive summaries use yes/(yes+no), separate corpora, the four broad periods, exclusive language groups and exclusive city/region combinations. Late language means 1650–1705. Only the existing fixed Elements regional map is used; other centres outside it are explicitly marked outside the map, without adding regional classifications. No exploratory Fisher scans or new Jesuit identity census is performed.

Credential/Jesuit measures may concern credited early-modern source authors, accompanying-work contributors or interlocutors as defined in the scheme. They are not principal-adapter-only measures. Explanatory role has 78 positives, of which 69 target Elements material directly; nine concern other material on the selected leaf. These targets do not alter frozen bibliographic membership.

## Geography and named references

Reuse `scripts/adapter_geography.py::calculate` with the bundled study-region scheme. Group items by the complete literal adapter profile ID/label; joint profiles remain joint. Count each item once. Profile extent is the union of normalized printing cities/regions over its active items; missing places imply unassessed extent, with no geographic inference. Current totals are 115 profiles / 272 items. Pooled person-ID geography is a different published supplement, not the article table. Study regions are fixed analytical groups, not modern countries or dated sovereignties.

The French-imprint claim uses inclusive French token membership (52 items), distinct from the exclusive French-only credential row (48). Outside France means a recorded printing region outside the fixed France group. Name-reference summaries use broad `has_clavius_reference` and `has_commandino_reference` decisions, including own editions and accompanying-work references. The narrower Clavius source-following feature remains separate. Latest date and distinct cities are computed only among positive items.

`inputs/greek_source_claims.csv` promotes the existing accepted target inventory: eight direct Elements-target from-Greek claims, plus five direct claims concerning other Euclidean works inside the frozen metadata Elements subset. The reproduction checks each ID, translation-positive value and exact wording in the released transcription. It does not infer a Greek-source category from keywords or create a new literal-Elements population. The input originated in the retained `explicit_claims.csv`; its task-specific target readings are frozen rather than reclassified. Contextual Greek/Latin juxtaposition alone was outside the original strict count.

## Statistical estimator and clustering

`logistic_fit.py` reuses the existing study's `fit()` function, adding exports of already computed coefficients, standard errors and coefficient intervals. It does not change the estimator. Source fingerprints and bounded adaptations are in `inputs/code_origins.json`.

For each indicator, select item-level yes/no decisions only. Uncertain, unknown and unassessed values are excluded from that fit and reported separately. Fit a binary logistic model with intercept and continuous `(year_start−1600)/100`, using SciPy BFGS, analytic score and the original gradient convergence check. The four periods are display groups, not four observations in a regression. The odds ratio is per century.

Cluster by the sorted **complete set of adapter person IDs** joined by `|` for that item. Joint credits stay one joint profile; items with no adapter IDs get singleton `unidentified:<item_id>` clusters. This modelling key is not a pooled individual-author group, descriptive profile label, suspected-reprint family or verified independent textual lineage. The sandwich covariance uses inverse observed information and outer products of cluster-summed scores, multiplied by `G/(G−1) × (N−1)/(N−2)`. Use two-sided normal Wald tests and coefficient ±1.96 clustered-SE confidence limits, exponentiated for odds ratios. Ordinary p-values are supplementary diagnostics, not selected according to significance. Intercept is at year 1600. No adjustment for language, printing place or format is made.

The main family contains exactly seven **Elements** indicators: restoration, philological method, ease, brevity, commentary/explanation, practical application and ancient scholarly authority. Benjamini–Hochberg correction uses those seven clustered p-values, sorted ascending with the reverse cumulative minimum of `p × 7/rank`. `seven_indicator_models.csv` exports binary N, positive count, cluster count, coefficients/SEs/intervals, odds ratios, clustered and ordinary p-values and seven-family q-values. Sample sizes differ by uncertainty (272, 270 or 268); cluster counts are 113–115.

## Historical novelty supplement

`supplementary_original_family_models.csv` retains the earlier wider family: the seven indicators plus historical `claim_novelty_modernity_invention`, in each corpus. The all-negative other-mathematics philological outcome is not estimable, so BH pools 15 estimable tests among 16 displayed models. This family is not merged into the seven-indicator family. Current active membership is used, and the original historical reference coefficients/p-values are independently checked; the fitted binary samples/results survive exclusion of unassessed records.

The novelty measure is a retained historical keyword/representative-feature marker, not a source-reviewed semantic census of innovation. It covers only its observed historical input subset (Elements binary N=243), not all 272 Elements. Its original predicates and representative inputs remain bundled in `scripts/inputs/recovered/` and are validated by dataset reconstruction. A significant temporal association cannot repair the heuristic's semantic limits. Manuscript presentation of novelty remains the author's decision.

All trends concern selected surviving title-page formulations. They do not measure layout prominence, reader demand, actual pedagogical ease, textual fidelity, circulation or causes. Nonsignificance is not proof of no change. Sparse positives and repeated textual families limit inference.

## Reference checks and source illustrations

Reference model CSVs preserve the original fitted results and both original correction families. The manuscript's 80 credential-table count cells and explicit percentages are separately frozen as expected values; selected adapter example dates have their own reference. These are small necessary numerical verification inputs, not new annotations. The reproduction checker compares counts/cells exactly and model values within rtol 1e-7, atol 1e-9.

Illustrative facsimiles have a source/rights index; their restricted bytes are not necessary for numerical reproduction. External historical production estimates remain literature claims. Advertised numbers in close readings are source statements, not independent book-content counts. The author explicitly confirmed Pacioli's 129 figures on 30 November 2026; the manuscript's former 139 was corrected to 129. The source-review note retains that correction history. No transcription or classification changed.
