#!/usr/bin/env python3
"""Check article outputs against independently frozen manuscript/study references."""
import argparse
import json
import math
from collections import Counter
from pathlib import Path
from common import ROOT, SEVEN, EDITORIAL, TYPES, EUCLID, read, write, json_write


def require(condition, message):
    if not condition: raise ValueError(message)


def check(out):
    checks = {}
    def done(id, artifacts, note='Numerical result reproduced and checked.'):
        checks[id] = dict(claim_id=id, status='verified', artifacts=artifacts, note=note)
    def table(name): return read(out / name)
    manifest = json.loads((out / 'input_manifest.json').read_text())
    require(manifest['membership'] == dict(stored=805, active=762, elements=272, other=490), 'Membership')
    done('M01', 'input_manifest.json; article_item_inventory.csv')
    # Independent numbers transcribed from the manuscript and audited chart.
    distribution = table('corpus_comparison_quarter_century.csv')
    for field, expected in [('elements_n', [1,10,19,42,18,40,41,37,48,16]),
                            ('other_n', [6,13,16,58,55,76,141,70,46,9])]:
        require([int(r[field]) for r in distribution] == expected, field)
    require([int(r['total_n']) for r in distribution] == [7,23,35,100,73,116,182,107,94,25], 'Chart totals')
    done('M05', 'corpus_comparison_quarter_century.csv; corpus_dist_by_quarter_century.png; corpus_dist_by_quarter_century.svg')
    coverage = table('corpus_comparison_coverage.csv')
    require([[int(r[f]) for f in ['cities','languages','count']] for r in coverage] == [[55,9,272],[72,7,490],[91,9,762]], 'Coverage')
    done('M03', 'corpus_comparison_coverage.csv; corpus_provenance.json')
    formats = {r['format']: r for r in table('corpus_comparison_formats.csv')}
    for name, n, p in [('Octavo',113,'41.5'),('Quarto',67,'24.6'),('Folio',53,'19.5'),('Unknown',3,'1.1')]:
        require((int(formats[name]['count']), formats[name]['percentage']) == (n,p), 'Format ' + name)
    done('M04', 'corpus_comparison_formats.csv')
    illustrations = table('illustration_summary.csv')
    require({r['state']: int(r['count']) for r in illustrations} == {'yes':30,'no':214,'image unavailable':28}, 'Illustrations')
    done('M02', 'illustration_summary.csv')
    categories = {(r['corpus'],r['category_id']):r for r in table('category_summary.csv')}
    def count(cat, n, scope='Elements'):
        require(int(categories[scope,cat]['yes']) == n, cat)
    count('tp_euclid_named',241);done('M07','category_summary.csv')
    count('tp_book_coverage_explicit',181);done('M08','category_summary.csv; article_item_inventory.csv')
    count('tp_euclid_named',52,'other mathematical book');done('M09','category_summary.csv; euclid_use_decisions.csv')
    euclid = table('table_euclid_use.csv')
    for j,(r,n) in enumerate(zip(euclid,[25,21,19,15,7,7,6,3,3]),1):
        require(int(r['yes']) == n and int(r['total']) == 52,'Euclid-use count/scope')
        require(int(r['uncertain']) == (1 if j in [4,9] else 0), 'Euclid uncertainty')
        require(r['percent_all']==['48.1','40.4','36.5','28.8','13.5','13.5','11.5','5.8','5.8'][j-1], 'Euclid percentage')
        done(f'M10.{j}', 'table_euclid_use.csv; euclid_use_decisions.csv', 'Fixed eligible denominator 52; binary proportions separately reported.')
    editorial = table('table_editorial_interventions.csv')
    for j,(r,n,u) in enumerate(zip(editorial,[124,118,106,97,82,81,55,22,12,11],[2,1,4,2,1,1,0,0,2,0]),1):
        require([int(r[f]) for f in ['yes','uncertain','total']] == [n,u,272], 'Editorial table')
        require(r['percent_all']==['45.6','43.4','39.0','35.7','30.1','29.8','20.2','8.1','4.4','4.0'][j-1], 'Editorial percentage')
        done(f'M11.{j}', 'table_editorial_interventions.csv', 'Descriptive share uses 272 assessed pages, including uncertainty.')
    profiles = table('table_adapter_profile_geography.csv')
    require([[int(r['profiles']),int(r['items'])] for r in profiles] == [[85,138],[15,56],[14,65],[1,13],[115,272]],'Geography')
    require([r['profiles_percent'] for r in profiles]==['73.9','13.0','12.2','0.9','100.0'], 'Profile percentages')
    require([r['items_percent'] for r in profiles]==['50.7','20.6','23.9','4.8','100.0'], 'Geography item percentages')
    examples = json.loads((ROOT/'analysis/inputs/reference_adapter_examples.json').read_text())
    actual = {r['profile_label']:[int(r['earliest_year']),int(r['latest_year'])] for r in table('adapter_profiles.csv')}
    require(all(actual.get(k)==v for k,v in examples.items()), 'Selected profile year ranges')
    done('M12','table_adapter_profile_geography.csv; adapter_profiles.csv; adapter_profile_items.csv')
    french = table('french_imprints.csv')
    require(len(french)==52 and {r['item_id'] for r in french if r['outside_france']=='True'} ==
        {'Amsterdam_1697','Amsterdam_1700','Geneva_1611','Geneva_1628','Lausanne_1683','The_Hague_1690'},'French imprints')
    done('M13','french_imprints.csv')
    refs = {r['category_id']:r for r in table('named_reference_summary.csv')}
    for id,cat,n,cities in [('M14','has_clavius_reference',13,6),('M15','has_commandino_reference',9,5)]:
        require([int(refs[cat][f]) for f in ['yes','distinct_cities']]==[n,cities],cat)
        done(id,'named_reference_summary.csv; named_reference_items.csv')
    require(int(refs['has_commandino_reference']['latest_year'])==1702,'Commandino latest year')
    credentials = {r['language']:r for r in table('table_credentials_by_language.csv')}
    credential_checks = []
    for expected in read(ROOT/'analysis/inputs/reference_manuscript_credential_cells.csv'):
        lang=expected['language'].replace('Greek--Latin','Greek, Latin'); cat=expected['category']
        key='title_pages' if cat=='all title pages' else 'any_affiliation' if cat=='tp_institutional_credential' else cat.removeprefix('credential_type_')
        actual = credentials[lang][key]; require(actual==expected['manuscript_count'], 'Credential cell '+lang+'/'+cat)
        if expected['manuscript_percent']:
            require(float(credentials[lang][key+'_percent'])==float(expected['manuscript_percent']), 'Credential percent '+lang+'/'+cat)
        credential_checks.append(dict(language=lang,category=cat,count=actual,percent=expected['manuscript_percent'],status='matched'))
    write(out,'credential_cell_checks.csv',credential_checks)
    done('M16','table_credentials_by_language.csv; credential_cell_checks.csv', 'All 80 count cells checked; percentages use manuscript half-up rounding.')
    js = {(r['corpus'],r['dimension'],r['group']):r for r in table('jesuit_summaries.csv')}
    for p,y,n in [('1550–1599',3,60),('1600–1649',18,81),('1650–1705',35,101)]:
        require([int(js['Elements','period',p][f]) for f in ['yes','binary_n']]==[y,n],'Jesuit period')
    for lang,y,n in [('Latin',22,43),('French',7,21)]:
        require([int(js['Elements','late_language',lang][f]) for f in ['yes','binary_n']]==[y,n],'Late Jesuit language')
    for lang in ['Dutch','German']: require(int(js['Elements','language',lang]['yes'])==0,'Unmarked language')
    jp = [r for r in table('jesuit_positive_items.csv') if r['corpus']=='Elements']
    require(len(jp)==56 and min(jp,key=lambda r:int(r['year']))['item_id']=='Rome_1574','First Jesuit positive')
    done('M17','jesuit_summaries.csv; jesuit_positive_items.csv')
    inventory={r['item_id']:r for r in table('article_item_inventory.csv')}
    require(inventory['Lausanne_1683']['tp_jesuit_affiliation']=='no' and inventory['Amsterdam_1700']['tp_jesuit_affiliation']=='yes','Dechales comparison')
    done('M18','close_reading_sources.csv; article_item_inventory.csv')
    greek=table('greek_source_claims.csv');require(len(greek)==13 and sum(r['advertised_translation_target']=='Elements' for r in greek)==8,'Greek targets')
    done('M19','greek_source_claims.csv','Frozen accepted target inventory; literal evidence checked, no new semantic coding.')
    periods={(r['corpus'],r['category_id'],r['period']):r for r in table('priority_periods.csv')}
    for id,cat,early,late in [('M20','tp_ancient_scholar_authority',(12,30),(8,100)),('M21','tp_philological_method',(5,30),(1,101))]:
        for p,(y,n) in [('1482–1549',early),('1650–1705',late)]:
            require([int(periods['Elements',cat,p][f]) for f in ['yes','binary_n']]==[y,n],id)
        done(id,'priority_periods.csv')
    model_checks=[]
    for target,reference,qkey,refq in [('seven_indicator_models.csv','reference_seven_models.csv','bh_q_seven','bh_q_seven'),
             ('supplementary_original_family_models.csv','reference_supplementary_models.csv','bh_q_original_family','bh_q')]:
        actual={(r['corpus'],r['category_id']):r for r in table(target)}
        for expected in read(ROOT/'analysis/inputs'/reference):
            scope=expected.get('corpus','Elements');r=actual[scope,expected['category_id']]
            for f in ['n','yes','adapter_profile_clusters']: require(int(r[f])==int(expected[f]),target+': '+f)
            for field in ['odds_ratio_per_century','cluster_95_ci_low','cluster_95_ci_high','cluster_wald_p','ordinary_wald_p',qkey]:
                e=expected[refq if field==qkey else field];a=r[field]
                require((not e and not a) or bool(e and a and math.isclose(float(a),float(e),rel_tol=1e-7,abs_tol=1e-9)),target+': '+field)
            if r['model_status']=='estimated':
                require(math.isclose(math.exp(float(r['slope_per_century'])),float(r['odds_ratio_per_century']),rel_tol=1e-12),'Coefficient export')
            model_checks.append(dict(family=target,corpus=scope,category_id=expected['category_id'],status='matched_frozen_reference'))
    write(out,'model_reference_checks.csv',model_checks)
    for j in range(1,8): done(f'M22.{j}','seven_indicator_models.csv; model_item_inventory.csv; model_reference_checks.csv')
    done('M23','supplementary_original_family_models.csv; supplementary_original_family_periods.csv',
         'Historical keyword measure; original 15-estimable-test family preserved separately; manuscript presentation awaits author decision.')
    for id,cat,n in [('M24','tp_ease',82),('M25','tp_general_benefit',75),('M26','tp_practical_application',34)]:
        count(cat,n);done(id,'category_summary.csv')
    explanatory=table('explanatory_role_items.csv');count('tp_adapter_explanatory_role',78)
    require(sum(r['value']=='yes' and r['explanation_target']=='Elements' for r in explanatory)==69,'Explanatory targets')
    done('M27','explanatory_role_items.csv; category_summary.csv','78 positives; 69 Elements targets and nine other targets.')
    example=table('table_classification_example.csv')
    require([r['value'] for r in example]==['yes']*6+['no']*4,'Classification example')
    done('M06','table_classification_example.csv; illustrative_source_index.csv')
    checks['M28']=dict(claim_id='M28',status='source_indexed',artifacts='illustrative_source_index.csv',
        note='Nine illustrative facsimiles are not statistical outputs. Public source/rights references supplied; restricted original image bytes are not reproduced.')
    checks['M29']=dict(claim_id='M29',status='external_scholarly_claim',artifacts='analysis/inputs/manuscript_claims.csv',
        note='Dozens of translations, >200 editions and c.300 BCE are external historical claims, not selected-corpus estimates; require manuscript citations.')
    notes=json.loads((ROOT/'analysis/inputs/source_review_notes.json').read_text())['M30']
    text=next(r['transcription'] for r in table('close_reading_sources.csv') if r['item_id']=='Venice_1509')
    require(notes['retained_wording'] in text, 'Pacioli source-review locator')
    require(notes['status']=='author_confirmed' and notes['manuscript_number']==notes['reading_number']==129, 'Author-confirmed Pacioli count')
    checks['M30']=dict(claim_id='M30',status='source_indexed_author_confirmed',artifacts='close_reading_sources.csv; analysis/inputs/source_review_notes.json',
        note='Author confirmed 129 figures; corrected manuscript agrees with retained centum et vndetriginta. Transcription and classifications unchanged. Other advertised numbers remain source statements, not independently verified full-book totals.')
    checklist=read(ROOT/'analysis/inputs/manuscript_claims.csv')
    require(len(checklist)==53 and {r['claim_id'] for r in checklist}==set(checks),'Incomplete 53-entry coverage')
    write(out,'claim_coverage.csv',[dict(**checks[r['claim_id']], manuscript_lines=r['manuscript_lines']) for r in checklist])
    json_write(out,'claim_check.json',dict(inventory_entries=53,numerical_entries_verified=50,
        source_indexed_entries=2,source_discrepancies_for_author=0,resolved_source_corrections=1,external_scholarly_entries=1,credential_count_cells=80,
        seven_models_matched=7,supplementary_models_matched=16,rtol=1e-7,atol=1e-9,
        note='Source-indexed entries are not represented as statistically reproduced findings. No manuscript edit or rights clearance implied.'))
    return checks


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=ROOT/'results/article')
    args=p.parse_args();check(args.output)
    print('Article numerical reference checks passed; the author-confirmed Pacioli correction to 129 is resolved.')
