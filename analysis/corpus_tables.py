#!/usr/bin/env python3
"""Recreate manuscript corpus tables from current release membership, from published data."""
import csv
import hashlib
import json
import os
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = None
INPUTS = ['data/items.csv', 'data/annotations.csv',
          'data/item_places.csv', 'data/places.csv',
          'scripts/inputs/temporary_corpus_hold_2026-11-23.json']
INTERVALS = [(1482, 1499)] + [(y, y + 24) for y in range(1500, 1700, 25)] + [(1700, 1705)]
FORMATS = ['Folio', 'Quarto', 'Sexto', 'Octavo', 'Duodecimo', 'Octodecimo', 'Unknown']


def read(name):
    with (ROOT / 'data' / (name + '.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def write_csv(name, fields, rows):
    with (OUT / name).open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(fields)
        w.writerows(rows)


def percent(n, d):
    return f'{n} ({100 * n / d:.1f}\\%)'


def table(columns, header, rows, caption, short, label, total=None, small=False):
    lines = [r'\begin{table}[htbp]', r'\centering']
    if small:
        lines.append(r'\small')
    lines += [r'\begin{tabular}{' + columns + '}', r'\toprule',
              ' & '.join(header) + r' \\', r'\midrule']
    lines += [' & '.join(map(str, row)) + r' \\' for row in rows]
    if total:
        lines += [r'\midrule', ' & '.join(map(str, total)) + r' \\']
    lines += [r'\bottomrule', r'\end{tabular}',
              r'\caption[' + short + ']{' + caption + '}',
              r'\label{' + label + '}', r'\end{table}']
    return '\n'.join(lines)


def run(out):
    global OUT
    OUT = out
    OUT.mkdir(parents=True, exist_ok=True)
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in INPUTS}
    items = {r['item_id']: r for r in read('items')}
    active = {r['item_id'] for r in read('annotations')
              if r['category_id'] == 'in_comparison_1482_1705' and r['value'] == 'yes'}
    hold = set(json.loads((ROOT / INPUTS[-1]).read_text())['item_ids'])
    assert len(hold) == 30 and not active & hold
    assert active <= items.keys()
    groups = [[items[k] for k in sorted(active) if items[k]['bibliographic_category'] == category]
              for category in ['Elements', 'other mathematical book']]
    assert [len(g) for g in groups] == [272, 490]
    assert sum(map(len, groups)) == len(active) == 762
    assert all(1482 <= int(items[k]['year_start']) <= 1705 for k in active)
    groups.append([items[k] for k in sorted(active)])
    denominators = list(map(len, groups))
    counts = [[sum(lo <= int(r['year_start']) <= hi for r in g) for g in groups]
              for lo, hi in INTERVALS]
    assert [sum(row[j] for row in counts) for j in range(3)] == denominators
    interval_rows = [[f'{lo}--{hi}'] + [percent(n, d) for n, d in zip(row, denominators)]
                     for (lo, hi), row in zip(INTERVALS, counts)]
    write_csv('corpus_comparison_quarter_century.csv',
              ['printing_interval', 'elements_n', 'other_n', 'total_n', 'elements_pct', 'other_pct', 'total_pct'],
              [[f'{lo}–{hi}', *row, *[f'{100*n/d:.1f}' for n, d in zip(row, denominators)]]
               for (lo, hi), row in zip(INTERVALS, counts)])
    places = defaultdict(set)
    known_places = {r['place_id'] for r in read('places')}
    for r in read('item_places'):
        if r['relationship_type'] == 'printing_place':
            assert r['place_id'] in known_places
            places[r['item_id']].add(r['place_id'])
    coverage = []
    inventories = {}
    for label, group in zip(['Elements', 'Other mathematics', 'Total'], groups):
        cities = set().union(*(places[r['item_id']] for r in group))
        languages = {s.strip() for r in group for s in r['languages'].split(',') if s.strip()}
        coverage.append([label, len(cities), len(languages), len(group)])
        inventories[label] = {'place_ids': sorted(cities), 'languages': sorted(languages),
                              'missing_place_ids': [r['item_id'] for r in group if not places[r['item_id']]],
                              'missing_language_ids': [r['item_id'] for r in group if not r['languages'].strip()]}
    write_csv('corpus_comparison_coverage.csv', ['corpus', 'cities', 'languages', 'count'], coverage)
    formats = Counter(r['format'] or 'Unknown' for r in groups[0])
    assert set(formats) <= set(FORMATS), f'Unexpected formats: {set(formats) - set(FORMATS)}'
    assert sum(formats.values()) == denominators[0]
    write_csv('corpus_comparison_formats.csv', ['format', 'count', 'percentage'],
              [[f, formats[f], f'{100*formats[f]/denominators[0]:.1f}'] for f in FORMATS])
    tex = [table('lrrr', ['Printing interval', 'Elements', 'Other mathematics', 'Total'], interval_rows,
                 'Distribution of the items in the active corpus by quarter-century interval. Percentages are calculated within each column.',
                 'Corpus distribution by quarter-century.', 'tab:corpus-comparison-quarter-century',
                 total=['Total', *denominators]),
           table('lrrr', ['', r'\# of Cities', r'\# of Languages', 'Count'],
                 [[r'Editions of the \textit{Elements}', *coverage[0][1:]], ['Other mathematical books', *coverage[1][1:]]],
                 'Normalised printing-place and language coverage in the active corpus, 1482--1705. Languages in multilingual items are counted individually.',
                 'Corpus coverage, 1482--1705.', 'tab:corpus-comparison-coverage', total=coverage[2]),
           table('rrrrrrr', FORMATS, [[percent(formats[f], denominators[0]) for f in FORMATS]],
                 r'Recorded book formats among the 272 \emph{Elements} items in the active corpus.',
                 r'Book formats in the \emph{Elements} corpus, 1482--1705.', 'tab:corpus-comparison-formats', small=True),
           '\n'.join([r'\begin{figure}[htbp]', r'\centering',
                      r'\includegraphics[width=\linewidth,height=0.62\textheight,keepaspectratio]{corpus_dist_by_quarter_century.png}',
                      r'\caption[Corpus distribution by quarter century.]{Active corpus distribution by printing-date interval.}',
                      r'\end{figure}'])]
    (OUT / 'corpus_tables_and_figure.tex').write_text('\n\n'.join(tex) + '\n')
    os.environ.setdefault('MPLCONFIGDIR', str(Path(tempfile.gettempdir()) / 'euclid-current-corpus-mpl'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MultipleLocator
    plt.rcParams.update({'font.size': 15, 'svg.fonttype': 'none'})
    fig, ax = plt.subplots(figsize=(15.75, 7.95), dpi=200)
    x = range(len(INTERVALS))
    elements = [r[0] for r in counts]
    other = [r[1] for r in counts]
    ax.bar(x, elements, color='#b65326', width=.8, label=f'Elements (n={denominators[0]})')
    ax.bar(x, other, bottom=elements, color='#b9bdc3', width=.8,
           label=f'Other mathematics (n={denominators[1]})')
    for j, row in enumerate(counts):
        ax.text(j, row[2] + 2, str(row[2]), ha='center', va='bottom', fontsize=14)
    ax.set_xticks(list(x), [f'{lo}–{hi}' for lo, hi in INTERVALS], rotation=45, ha='right')
    ax.set_ylabel('Bibliographic comparison items')
    ax.set_xlabel('Printing-date interval (year_start)')
    ax.set_ylim(0, max(r[2] for r in counts) + 40)
    ax.yaxis.set_major_locator(MultipleLocator(50))
    ax.grid(axis='y', color='#eeeeee', linewidth=1)
    ax.set_axisbelow(True)
    ax.spines[['top', 'right']].set_visible(False)
    ax.legend(loc='upper left', frameon=False)
    fig.tight_layout(pad=.6)
    for extension in ['png', 'svg']:
        fig.savefig(OUT / f'corpus_dist_by_quarter_century.{extension}')
    plt.close(fig)
    provenance = {'inputs_sha256': hashes, 'membership': 'in_comparison_1482_1705=yes',
                  'denominators': dict(zip(['Elements', 'Other mathematics', 'Total'], denominators)),
                  'active_ids': sorted(active), 'coverage_inventory': inventories,
                  'methods': {'interval': 'Inclusive endpoints, year_start; first and last intervals are partial.',
                              'percentages': 'Column totals; one decimal place, independent rounding.',
                              'cities': 'Distinct normalized printing place_id values, from item_places.',
                              'languages': 'Distinct comma-separated language labels, individually counted.',
                              'formats': 'Elements only; empty format becomes Unknown.',
                              'population': 'All active items including reprints; fixed 30 temporary holds and 13 full-transcription exclusions omitted. Active membership requires accepted full own-item transcriptions.'}}
    (OUT / 'corpus_provenance.json').write_text(json.dumps(provenance, indent=2, ensure_ascii=False) + '\n')
    assert hashes == {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in INPUTS}
    print(json.dumps({'denominators': denominators, 'coverage': coverage, 'formats': dict(formats)}, indent=2))

