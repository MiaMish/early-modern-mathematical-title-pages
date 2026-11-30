#!/usr/bin/env python3
"""Reproduce the author's two credential tables using released annotations only."""
import csv
import json
from pathlib import Path
from credential_types import PREFIX, SCHEME

ROOT = Path(__file__).resolve().parents[1]
TITLES = ['Elements corpus', 'Other mathematical works', 'Full corpus']
INCLUDES = {
 'academic_educational': 'Professors, lecturers, college fellows, school offices, named-faculty degrees',
 'learned_society_academy': 'Membership or office in learned, scientific or artistic societies and academies',
 'religious_ecclesiastical': 'Religious orders, priests, church offices and explicitly church-attached institutions',
 'court_household': 'Royal or princely appointments and service to sovereign or elite households',
 'civic_public_administration': 'Municipal/provincial offices, courts of justice, treasury, mining and public regulation',
 'military_naval': 'Military ranks, army/navy appointments, military academies, fortification and ordnance offices',
}


def calculate(root, data):
    items = {r['item_id']:r for r in data['items']}
    active = {r['item_id'] for r in data['annotations'] if r['category_id'] == 'in_comparison_1482_1705' and r['value'] == 'yes'}
    decisions = {(r['item_id'],r['category_id']):r['value'] for r in data['annotations']}
    scopes = [{k for k in active if items[k]['bibliographic_category'] == 'Elements'},
              {k for k in active if items[k]['bibliographic_category'] == 'other mathematical book'}, active]
    languages = {k:', '.join(sorted(set(x.strip() for x in items[k]['languages'].split(',') if x.strip()))) or 'Unknown' for k in active}
    presence = []
    for lang in sorted(set(languages.values())) + ['Total']:
        row = {'Language':lang}
        for title, scope in zip(TITLES,scopes):
            ids = {k for k in scope if lang == 'Total' or languages[k] == lang}
            vals = [decisions.get((k,'tp_institutional_credential'),'unassessed') for k in ids]
            x, y = vals.count('yes'), sum(v in {'yes','no'} for v in vals)
            pct = f'{100*x/y:.1f}%' if y else '—'
            row[title] = f'{x} / {y} ({pct})'
        presence.append(row)
    scheme = json.loads((root / SCHEME).read_text())
    positives = [{k for k in s if decisions.get((k,'tp_institutional_credential')) == 'yes'} for s in scopes]
    if list(map(len,scopes)) != [272,490,762] or list(map(len,positives)) != [137,175,312]:
        raise ValueError('Credential-table denominators changed')
    types = []
    for t in scheme['types']:
        row = {'Type of credential':t['label'],'Includes':INCLUDES[t['id']]}
        for title, ids in zip(TITLES,positives):
            x = sum(decisions.get((k,PREFIX+t['id'])) == 'yes' for k in ids)
            row[title] = f'{x} ({100*x/len(ids):.1f}%)'
        types.append(row)
    # This total counts distinct positive title pages, not summed type assignments.
    row = {'Type of credential':'Total credential-positive title pages', 'Includes':'Distinct title pages, including unresolved types; not the sum of overlapping rows'}
    row.update({t:f'{len(ids)} (100.0%)' for t,ids in zip(TITLES,positives)})
    types.append(row)
    return {'table_1_credential_presence_by_language.csv':presence, 'table_2_credential_types.csv':types}


def write(root, data):
    out = root / 'results/credentials';out.mkdir(parents=True,exist_ok=True)
    for name, rows in calculate(root,data).items():
        with (out/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)


def validate(root, data):
    for name, expected in calculate(root,data).items():
        with (root/'results/credentials'/name).open(newline='') as f:
            if list(csv.DictReader(f)) != expected:
                raise ValueError('Credential presentation table differs: ' + name)


if __name__ == '__main__':
    data={}
    for name in ['items','annotations']:
        with (ROOT/'data'/f'{name}.csv').open(newline='') as f:data[name]=list(csv.DictReader(f))
    write(ROOT,data)
    print('Wrote both tables to results/credentials/')
