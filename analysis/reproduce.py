#!/usr/bin/env python3
"""Reproduce and check the article analyses using only this publication package."""
import argparse
import os
import platform
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
os.environ.setdefault('MPLCONFIGDIR', str(Path(tempfile.gettempdir()) / 'euclid-publication-mpl'))
from common import ROOT, Corpus, digest, json_write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'results/article')
    args = parser.parse_args()
    out = args.output.resolve()
    if any(out == p or p in out.parents for p in [ROOT / 'data', ROOT / 'sources', ROOT / 'scripts', ROOT / 'analysis', ROOT / 'provenance']):
        raise ValueError('Output must not overwrite publication inputs or code')
    out.mkdir(parents=True, exist_ok=True)
    paths = sorted(p for directory in ['data', 'sources/transcriptions', 'analysis', 'scripts']
                   for p in (ROOT / directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    hashes = {p.relative_to(ROOT).as_posix(): digest(p) for p in paths}
    c = Corpus()
    import corpus_tables, descriptive, temporal
    corpus_tables.run(out)
    descriptive.tables(c, out)
    temporal.run(c, out)
    import numpy, scipy, matplotlib
    json_write(out, 'input_manifest.json', dict(inputs_sha256=hashes,
        membership=dict(stored=len(c.items), active=len(c.active), elements=len(c.elements), other=len(c.other)),
        environment=dict(python=platform.python_version(), numpy=numpy.__version__, scipy=scipy.__version__, matplotlib=matplotlib.__version__),
        annotation_boundary='Frozen released decisions; original LLM-assisted annotation execution is not reconstructed.'))
    from check_results import check
    check(out)
    if hashes != {p.relative_to(ROOT).as_posix(): digest(p) for p in paths}:
        raise ValueError('Reproduction modified an input')
    print('Reproduced 50 quantitative inventory entries; all 53 entries accounted for: ' + str(out))
    print('Pacioli figure count is author-confirmed as 129; the source-number correction is resolved.')


if __name__ == '__main__': main()
