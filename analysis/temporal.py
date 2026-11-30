"""Separate seven reviewed Elements tests from the original wider exploratory family."""
from collections import Counter
from common import SEVEN, PERIODS, write, period
from logistic_fit import fit

PARAMETERS = ['intercept', 'slope_per_century', 'intercept_cluster_se', 'slope_cluster_se',
              'intercept_ci_low', 'intercept_ci_high', 'slope_ci_low', 'slope_ci_high']


def bh(tests, key):
    ordered = sorted([r for r in tests if r['cluster_wald_p'] is not None], key=lambda r: r['cluster_wald_p'])
    q = 1.
    for r in tests: r[key] = None
    for rank in range(len(ordered), 0, -1):
        row = ordered[rank - 1]
        q = min(q, row['cluster_wald_p'] * len(ordered) / rank)
        row[key] = q
    return len(ordered)


def run(c, out):
    cats = SEVEN + ['claim_novelty_modernity_invention']
    inventory = []
    for k in sorted(c.active):
        for cat in cats:
            inventory.append(dict(item_id=k, corpus=c.items[k]['bibliographic_category'],
                category_id=cat, year=int(c.items[k]['year_start']), value=c.value(k, cat),
                cluster='|'.join(sorted(c.adapters[k])) or 'unidentified:' + k,
                provenance='historical_keyword_marker' if cat.startswith('claim_') else 'source_reviewed_agent_reading'))
    write(out, 'model_item_inventory.csv', inventory)
    seven = []; supplementary = []
    for scope in ['Elements', 'other mathematical book']:
        for cat in cats:
            rows = [r for r in inventory if r['corpus'] == scope and r['category_id'] == cat and r['value'] in {'yes', 'no'}]
            result = fit(rows)
            for key in PARAMETERS: result.setdefault(key, None)
            # Keep a uniform CSV field order for constant and fitted outcomes.
            row = dict(corpus=scope, category_id=cat,
                provenance='historical_keyword_marker' if cat.startswith('claim_') else 'source_reviewed_agent_reading',
                **{k: result[k] for k in ['n', 'yes', 'adapter_profile_clusters', 'model_status'] + PARAMETERS +
                   ['odds_ratio_per_century', 'cluster_95_ci_low', 'cluster_95_ci_high', 'cluster_wald_p', 'ordinary_wald_p']})
            supplementary.append(dict(row))
            if scope == 'Elements' and cat in SEVEN: seven.append(dict(row))
    if bh(seven, 'bh_q_seven') != 7: raise ValueError('Seven-test family changed')
    if bh(supplementary, 'bh_q_original_family') != 15: raise ValueError('Original exploratory family no longer has 15 estimable tests')
    write(out, 'seven_indicator_models.csv', seven)
    write(out, 'supplementary_original_family_models.csv', supplementary)
    byperiod = []
    for scope in ['Elements', 'other mathematical book']:
        for cat in cats:
            for p in PERIODS:
                selected = [r for r in inventory if r['corpus'] == scope and r['category_id'] == cat and period(r['year']) == p]
                counts = Counter(r['value'] for r in selected); n = counts['yes'] + counts['no']
                byperiod.append(dict(corpus=scope, category_id=cat, period=p, total=len(selected), yes=counts['yes'],
                    no=counts['no'], uncertain=counts['uncertain'], unknown=counts['unknown'], unassessed=counts['unassessed'],
                    binary_n=n, yes_percent=100 * counts['yes'] / n if n else ''))
    write(out, 'supplementary_original_family_periods.csv', byperiod)
    coexist = []
    for scope, ids in [('Elements', c.elements), ('other mathematical book', c.other)]:
        for p in PERIODS:
            ks = {k for k in ids if period(int(c.items[k]['year_start'])) == p}
            rest = {k for k in ks if c.value(k, 'tp_restoration_claim') == 'yes'}
            ease = {k for k in ks if c.value(k, 'tp_ease') == 'yes'}
            brief = {k for k in ks if c.value(k, 'tp_brevity') == 'yes'}
            coexist.append(dict(corpus=scope, period=p, restoration_yes=len(rest),
                restoration_and_ease=len(rest & ease), restoration_and_brevity=len(rest & brief),
                restoration_and_ease_or_brevity=len(rest & (ease | brief))))
    write(out, 'coexisting_claims.csv', coexist)
