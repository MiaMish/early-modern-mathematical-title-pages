"""Article tabulations adapted from the retained study exporters; no semantic inference."""
import json
import sys
from collections import Counter
from common import ROOT, PERIODS, EDITORIAL, EUCLID, TYPES, SEVEN, write, json_write, pct, period, read


def tables(c, out):
    scheme_categories = {r['category_id']: r for r in c.data['classification_scheme']}
    illustrations = Counter(c.pages[k]['has_illustration'] for k in c.elements)
    write(out, 'illustration_summary.csv', [dict(state=state, count=n, denominator=len(c.elements))
          for state, n in sorted(illustrations.items())])
    core = [cat for cat, _ in EDITORIAL] + ['tp_euclid_named', 'tp_book_coverage_explicit', 'tp_ease',
        'tp_general_benefit', 'tp_practical_application', 'tp_institutional_credential', 'tp_jesuit_affiliation',
        'tp_ancient_scholar_authority', 'tp_adapter_explanatory_role', 'has_clavius_reference', 'has_commandino_reference']
    write(out, 'category_summary.csv', [dict(corpus=name, category_id=cat, **c.counts(ids, cat))
          for name, ids in [('Elements', c.elements), ('other mathematical book', c.other)] for cat in core])
    write(out, 'table_editorial_interventions.csv', [dict(category_id=cat, label=label, **c.counts(c.elements, cat)) for cat, label in EDITORIAL])
    eligible = {k for k in c.other if c.value(k, 'tp_euclid_named') == 'yes'}
    if len(eligible) != 52: raise ValueError('Euclid-use scope changed')
    write(out, 'table_euclid_use.csv', [dict(category_id='euclid_use_' + s,
          label=scheme_categories['euclid_use_' + s]['label'],
          **c.counts(eligible, 'euclid_use_' + s)) for s in EUCLID])
    review = json.loads((ROOT / 'scripts/inputs/euclid_use_review_2026-11-23.json').read_text())
    write(out, 'euclid_use_decisions.csv', [dict(**c.record(k), category_id=cat,
          value=c.value(k, cat), rationale=d['rationale'], subtype=d.get('subtype', ''),
          evidence=d['evidence'].get('wording', ''),
          source_reference=f'scripts/inputs/euclid_use_review_2026-11-23.json#/items/{k}/decisions/{cat}')
          for k in sorted(eligible) for cat, d in review['items'][k]['decisions'].items()])
    write(out, 'article_item_inventory.csv', [dict(**c.record(k),
          period=period(int(c.items[k]['year_start'])), **{cat: c.value(k, cat) for cat in core}) for k in sorted(c.active)])
    # Same exclusive normalization as credential_tables.py / study heatmap.
    main = ['Latin', 'French', 'Dutch', 'Greek, Latin', 'English', 'Italian', 'German', 'Spanish']
    rows = []
    for label in main + ['Other', 'Total']:
        ids = c.elements if label == 'Total' else {k for k in c.elements if c.language(k) not in main} if label == 'Other' else {k for k in c.elements if c.language(k) == label}
        n = sum(c.value(k, 'tp_institutional_credential') in {'yes', 'no'} for k in ids)
        row = dict(language=label, title_pages=len(ids), assessed_n=n,
                   any_affiliation=sum(c.value(k, 'tp_institutional_credential') == 'yes' for k in ids))
        row['any_affiliation_percent'] = pct(row['any_affiliation'], n)
        for t in TYPES:
            v = c.counts(ids, 'credential_type_' + t)
            row[t] = v['yes']; row[t + '_percent'] = pct(v['yes'], n); row[t + '_uncertain'] = v['uncertain']
        rows.append(row)
    write(out, 'table_credentials_by_language.csv', rows)
    # Reuse the bundled calculator, preserving its different conditional denominator.
    sys.path.insert(0, str(ROOT / 'scripts'))
    from credential_tables import calculate as credential_calculate
    for name, values in credential_calculate(ROOT, c.data).items(): write(out, 'conditional_' + name, values)
    # Broad names include own editions/accompanying works; retain exact provenance.
    refs = []
    for cat in ['has_clavius_reference', 'has_commandino_reference']:
        positive = {k for k in c.elements if c.value(k, cat) == 'yes'}
        cities = set().union(*(c.places[k] for k in positive))
        refs.append(dict(category_id=cat, yes=len(positive), distinct_cities=len(cities),
            latest_year=max(int(c.items[k]['year_start']) for k in positive),
            cities='; '.join(sorted(c.place_names[p] for p in cities))))
    write(out, 'named_reference_summary.csv', refs)
    write(out, 'named_reference_items.csv', [dict(**c.record(k), category_id=cat,
          source_reference=c.annotations[k, cat]['source_reference']) for cat in ['has_clavius_reference', 'has_commandino_reference']
          for k in sorted(c.elements) if c.value(k, cat) == 'yes'])
    scheme = json.loads((ROOT / 'scripts/inputs/adapter_geography_scheme_2026-11-26.json').read_text())
    from adapter_geography import calculate
    geo = calculate(c.data, scheme)
    order = ['single_city', 'single_region', 'two_regions', 'three_plus_regions', 'unassessed']
    pc = Counter(p['value'] for p in geo['profiles'].values()); ic = Counter(p['value'] for p in geo['items'].values())
    geography_rows = [dict(extent=v, profiles=pc[v], profile_n=len(geo['profiles']),
        profiles_percent=pct(pc[v], len(geo['profiles'])), items=ic[v], item_n=len(c.elements), items_percent=pct(ic[v], len(c.elements))) for v in order]
    write(out, 'geography_extent_counts.csv', geography_rows)
    write(out, 'table_adapter_profile_geography.csv', [r for r in geography_rows if r['profiles'] or r['items']] +
        [dict(extent='Total', profiles=len(geo['profiles']), profile_n=len(geo['profiles']), profiles_percent='100.0',
              items=len(c.elements), item_n=len(c.elements), items_percent='100.0')])
    write(out, 'adapter_profiles.csv', [dict(profile_id=p['profile_id'], profile_label=p['profile_label'], extent=p['value'],
        item_ids='; '.join(p['item_ids']), place_ids='; '.join(p['place_ids']), region_ids='; '.join(p['region_ids']),
        earliest_year=min(int(c.items[k]['year_start']) for k in p['item_ids']),
        latest_year=max(int(c.items[k]['year_end']) for k in p['item_ids'])) for p in geo['profiles'].values()])
    write(out, 'adapter_profile_items.csv', [dict(item_id=k, **v) for k, v in geo['items'].items()])
    french = {k for k in c.elements if 'French' in [s.strip() for s in c.items[k]['languages'].split(',')]}
    region = {r['place_id']: r['region_id'] for r in scheme['place_regions']}
    france = {r['region_id'] for r in scheme['regions'] if r['label'] == 'France'}
    write(out, 'french_imprints.csv', [dict(**c.record(k), outside_france=bool({region[p] for p in c.places[k]} - france),
        inclusive_french_n=len(french)) for k in sorted(french)])
    jesuit = []
    for scope, ids in [('Elements', c.elements), ('other mathematical book', c.other)]:
        for dim in ['period', 'language', 'late_language', 'city', 'region']:
            def group(k):
                if dim == 'period': return period(int(c.items[k]['year_start']))
                if dim in {'language', 'late_language'}: return c.language(k)
                if dim == 'city': return '; '.join(sorted(c.place_names[p] for p in c.places[k])) or 'Unknown'
                return '; '.join(sorted({region.get(p, 'outside_fixed_Elements_map') for p in c.places[k]})) or 'Unknown'
            selected = {k for k in ids if dim != 'late_language' or int(c.items[k]['year_start']) >= 1650}
            for label in sorted({group(k) for k in selected}):
                ks = {k for k in selected if group(k) == label}
                jesuit.append(dict(corpus=scope, dimension=dim, group=label, **c.counts(ks, 'tp_jesuit_affiliation')))
    write(out, 'jesuit_summaries.csv', jesuit)
    write(out, 'jesuit_positive_items.csv', [dict(**c.record(k), source_reference=c.annotations[k, 'tp_jesuit_affiliation']['source_reference'])
        for k in sorted(c.active) if c.value(k, 'tp_jesuit_affiliation') == 'yes'])
    # Accepted fixed target inventory, not a new from-Greek classification.
    greek = read(ROOT / 'analysis/inputs/greek_source_claims.csv')
    for r in greek:
        k = r['item_id']; text = (ROOT / r['transcription_path']).read_text()
        if k not in c.elements or c.value(k, 'tp_translation') != 'yes' or r['exact_wording'] not in text:
            raise ValueError('Greek-source inventory evidence mismatch: ' + k)
    write(out, 'greek_source_claims.csv', greek)
    explanatory = json.loads((ROOT / 'scripts/inputs/adapter_explanatory_role_review_2026-11-29.json').read_text())['items']
    write(out, 'explanatory_role_items.csv', [dict(**c.record(k), value=c.value(k, 'tp_adapter_explanatory_role'),
        explanation_target=explanatory[k]['explanation_target'],
        credited_explanatory_contributor=explanatory[k]['credited_explanatory_contributor'],
        expression_type=explanatory[k]['expression_type'], rationale=explanatory[k]['rationale']) for k in sorted(c.elements)])
    write(out, 'priority_periods.csv', [dict(corpus=scope, period=p, category_id=cat,
        **c.counts({k for k in ids if period(int(c.items[k]['year_start'])) == p}, cat))
        for scope, ids in [('Elements', c.elements), ('other mathematical book', c.other)] for p in PERIODS for cat in SEVEN])
    # Classification example uses existing own-item evidence, including absence rationales.
    review = json.loads((ROOT / 'scripts/inputs/semantic_review.json').read_text())['items']['Oxford_1705']['decisions']
    example = ['commentary_explanation', 'addition', 'general_benefit', 'selection', 'translation',
               'institutional_credential', 'dedication', 'practical_application', 'restoration_claim', 'ease']
    write(out, 'table_classification_example.csv', [dict(item_id='Oxford_1705', category_id='tp_' + cat,
        label=scheme_categories['tp_' + cat]['label'],
        value=c.value('Oxford_1705', 'tp_' + cat), wording=review[cat]['evidence'].get('wording', ''),
        rationale=review[cat]['rationale'], source_reference=f'scripts/inputs/semantic_review.json#/items/Oxford_1705/decisions/{cat}') for cat in example])
    cases = ['Lausanne_1683', 'Amsterdam_1700', 'Venice_1509', 'Paris_1640']
    write(out, 'close_reading_sources.csv', [dict(**c.record(k), transcription_path=c.pages[k]['transcription_path'],
        source_url=c.pages[k]['source_url'], facsimile_url=c.pages[k]['facsimile_url'],
        transcription=(ROOT / c.pages[k]['transcription_path']).read_text()) for k in cases])
    media_ids = ['Paris_1536', 'Strasbourg_1564', 'Paris_1610', 'Vienna_1694', 'Oxford_1705',
                 'Paris_1566a', 'Brussels_1689', 'London_1570', 'Antwerp_1645']
    write(out, 'illustrative_source_index.csv', [dict(**c.record(k),
        **{f: c.pages[k][f] for f in ['source_url', 'facsimile_url', 'shelfmark', 'image_path', 'transcription_path',
                                     'image_rights_statement', 'image_redistribution_status']}) for k in media_ids])
    # Plain, reusable TeX tables; numerical data are the primary reproduction target.
    def escape(v):
        return str(v).replace('\\', r'\textbackslash{}').replace('&', r'\&').replace('%', r'\%').replace('_', r'\_').replace('#', r'\#')
    for name in ['table_classification_example', 'table_euclid_use', 'table_editorial_interventions', 'table_adapter_profile_geography']:
        data = read(out / (name + '.csv'))
        if name == 'table_classification_example': fields = ['label', 'value', 'wording', 'rationale']
        elif name == 'table_adapter_profile_geography': fields = ['extent', 'profiles', 'profiles_percent', 'items', 'items_percent']
        else: fields = ['label', 'yes', 'uncertain', 'total', 'percent_all']
        lines = [r'\begin{longtable}{' + 'l' * len(fields) + '}', r'\toprule', ' & '.join(escape(f) for f in fields) + r' \\', r'\midrule']
        lines += [' & '.join(escape(r[f]) for f in fields) + r' \\' for r in data]
        lines += [r'\bottomrule', r'\end{longtable}']
        (out / (name + '.tex')).write_text('\n'.join(lines) + '\n')
    fields = ['any_affiliation'] + TYPES
    lines = [r'\begin{tabular}{lrrrrrrrr}', r'\toprule', 'Language & Pages & Any & Academic & Religious & Court & Civic & Military & Society' + r' \\', r'\midrule']
    for row in rows:
        cells = [escape(row['language']), str(row['title_pages'])]
        for f in fields:
            percentage = row[f + '_percent']
            cell = f"{row[f]} ({percentage}\\%)"
            if f != 'any_affiliation': cell = r'\cellcolor{gray!' + percentage + '}' + cell
            cells.append(cell)
        lines.append(' & '.join(cells) + r' \\')
    lines += [r'\bottomrule', r'\end{tabular}']
    (out / 'table_credentials_by_language.tex').write_text('\n'.join(lines) + '\n')
