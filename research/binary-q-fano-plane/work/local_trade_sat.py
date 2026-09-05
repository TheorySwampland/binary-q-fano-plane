"""Exact bounded-deletion improvement SAT model for any saved binary packing."""

from __future__ import annotations

import argparse
from collections import defaultdict
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
import time

from affine_search import CNF, run_monitored, statistics
import finite_geometry as fg
from general_local_trade import neighborhood
from symplectic_probe import cardinality


def thresholds(cnf, literals, limit):
    """Expose exact prefix thresholds using the already verified unary counter."""
    n = len(literals)
    count, clauses, states = cardinality(n, limit)
    mapping = {i + 1: literal for i, literal in enumerate(literals)}
    for variable in range(n + 1, count + 1):
        mapping[variable] = cnf.new()
    assert clauses[-1] == (states[n, limit],)
    for clause in clauses[:-1]:
        cnf.add(tuple(mapping[abs(x)] if x > 0 else -mapping[abs(x)] for x in clause))
    return [None] + [mapping[states[n, j]] for j in range(1, limit + 1)]


def build(source, radius, prefix):
    data = json.loads(source.read_text())
    blocks = data['blocks'] if isinstance(data, dict) else data
    geometry = fg.build_geometry()
    index = {basis: i for i, basis in enumerate(geometry.plane_basis)}
    chosen = {index[fg.reduced_basis(block)] for block in blocks}
    assert len(chosen) == len(blocks)
    groups = neighborhood(geometry, chosen)
    cnf = CNF(prefix.with_suffix('.cnf'))
    deletion = {plane: cnf.new() for plane in sorted(chosen)}
    addition = {plane: cnf.new() for old, candidates in groups.items()
                if len(old) <= radius for plane in candidates}
    cells = defaultdict(list)
    for old, candidates in groups.items():
        if len(old) > radius:
            continue
        for plane in candidates:
            for conflict in sorted(old):
                cnf.add((-addition[plane], deletion[conflict]))
            for line in geometry.plane_lines[plane]:
                cells[line].append(addition[plane])
    for candidates in cells.values():
        for p, q in combinations(candidates, 2):
            cnf.add((-p, -q))
    old_count = thresholds(cnf, list(deletion.values()), radius + 1)
    new_count = thresholds(cnf, list(addition.values()), radius + 1)
    cnf.add((-old_count[radius + 1],))
    cnf.add((new_count[1],))
    for j in range(1, radius + 1):
        cnf.add((-old_count[j], new_count[j + 1]))
    dimensions = cnf.finish()
    report = {'source': source.name, 'source_sha256': sha256(source.read_bytes()).hexdigest(),
              'source_blocks': len(chosen), 'max_deleted_blocks': radius,
              'new_candidate_count': len(addition), **dimensions,
              'cnf_sha256': sha256(cnf.path.read_bytes()).hexdigest(),
              'scope': 'all positive-gain exchanges deleting at most the stated radius from this input packing'}
    return geometry, chosen, deletion, addition, report


def solve(source, radius, seconds, prefix):
    if list(prefix.parent.glob(prefix.name + '.*')):
        raise ValueError('Output prefix already exists; use a fresh prefix')
    geometry, chosen, deletion, addition, report = build(source, radius, prefix)
    cnf, proof, witness = (prefix.with_suffix(suffix) for suffix in ('.cnf', '.drat', '.witness'))
    state = run_monitored(['cadical', '--sat', '-t', str(seconds), '-w', str(witness),
                           str(cnf), str(proof)], prefix, seconds, proof)
    report['solver'] = state
    report['statistics'] = statistics(prefix.with_suffix('.log').read_text())
    report['status'] = 'UNKNOWN; no local impossibility conclusion'
    if state['return_code'] == 10:
        positive = {int(x) for line in witness.read_text().splitlines() if line.startswith('v ')
                    for x in line.split()[1:] if int(x) > 0}
        removed = {p for p, variable in deletion.items() if variable in positive}
        added = {p for p, variable in addition.items() if variable in positive}
        assert len(removed) <= radius and len(added) > len(removed)
        result = (chosen - removed) | added
        blocks = [list(geometry.plane_basis[p]) for p in sorted(result)]
        verification = fg.verify_blocks(blocks)
        assert not verification['malformed_blocks']
        assert not verification['duplicate_plane_indices']
        assert not verification['multiply_covered_line_count']
        assert verification['uncovered_line_count'] == 2667 - 7 * len(result)
        report.update(status='SAT; improved packing independently verified',
                      removed_plane_indices=sorted(removed), added_plane_indices=sorted(added),
                      block_count=len(result), blocks=blocks, verification=verification)
    elif state['return_code'] == 20:
        check_started = time.monotonic()
        with prefix.with_suffix('.check.log').open('w') as log:
            try:
                checked = subprocess.run(['drat-trim', str(cnf), str(proof)],
                                         stdout=log, stderr=subprocess.STDOUT, timeout=60)
                code = checked.returncode
            except subprocess.TimeoutExpired:
                code = None
        verified = code == 0 and 's VERIFIED' in prefix.with_suffix('.check.log').read_text()
        report['proof_check'] = {'verified': verified, 'return_code': code,
                                 'elapsed_seconds': time.monotonic() - check_started}
        report['status'] = ('UNSAT_VERIFIED within deletion radius' if verified else
                            'UNSAT response without checked certificate')
    if proof.exists():
        report['proof_sha256'] = sha256(proof.read_bytes()).hexdigest()
        report['proof_bytes'] = proof.stat().st_size
        if report.get('proof_check', {}).get('verified'):
            compressed = prefix.with_suffix('.drat.gz')
            with proof.open('rb') as raw, compressed.open('wb') as dest:
                with gzip.GzipFile(fileobj=dest, mode='wb', mtime=0) as zipped:
                    while chunk := raw.read(1024 * 1024):
                        zipped.write(chunk)
            report['compressed_proof_bytes'] = compressed.stat().st_size
            report['compressed_proof_sha256'] = sha256(compressed.read_bytes()).hexdigest()
    prefix.with_suffix('.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'blocks'}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--radius', type=int, choices=range(1, 9), required=True)
    parser.add_argument('--seconds', type=int, choices=range(1, 61), default=30)
    parser.add_argument('--prefix', type=Path, required=True)
    args = parser.parse_args()
    solve(args.source, args.radius, args.seconds, args.prefix)


if __name__ == '__main__':
    main()
