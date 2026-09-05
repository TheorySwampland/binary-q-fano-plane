"""Exact lift search with the explicit geometric point-star and mixed projections.

All 1080 scattered quotient planes are permitted. This fixes a particular
21-block star, so even certified UNSAT would not exclude designs without it.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from affine_search import CNF, exactly_one, file_hash, run_monitored, save_json, statistics
from alpha_projection import determinant, scale
from finite_geometry import enumerate_subspaces, reduced_basis, span_vectors, verify_blocks


def build(prefix):
    planes = [b for b in enumerate_subspaces(6, 3) if determinant(b)]
    spread = sorted({reduced_basis((v, scale(v, 2)), 6) for v in range(1, 64)})
    assert len(planes) == 1080 and len(spread) == 21
    stars = [list(s) + [64] for s in spread]
    star_lines = set()
    for basis in stars:
        star_lines.update(reduced_basis(pair, 7)
                          for pair in combinations(span_vectors(basis)[1:], 2))
    assert len(star_lines) == 147
    incidence = defaultdict(list)
    candidates = []
    for basis in planes:
        for functional in range(8):
            lifted = [v | (64 if (functional >> k) & 1 else 0)
                      for k, v in enumerate(basis)]
            candidates.append(lifted)
            lines = {reduced_basis(pair, 7)
                     for pair in combinations(span_vectors(lifted)[1:], 2)}
            assert len(lines) == 7 and not lines & star_lines
            for line in lines:
                incidence[line].append(len(candidates))
    assert len(incidence) == 2520 and set(map(len, incidence.values())) == {24}
    assert len(star_lines | set(incidence)) == 2667
    cnf = CNF(prefix.with_suffix('.cnf'), initial_variables=len(candidates))
    for j in range(len(planes)):
        for x, y in combinations(range(8*j+1, 8*j+9), 2):
            cnf.add((-x, -y))
    for line in sorted(incidence):
        exactly_one(cnf, incidence[line], 'product')
    # GL(3,4) is transitive on scattered planes; a binary shear then kills f.
    # Thus any completion can be transported to one containing this graph.
    cnf.add((1,))
    report = cnf.finish()
    report.update(
        scope='one prescribed geometric star; all scattered projections allowed',
        quotient_planes=len(planes), graph_candidates=len(candidates),
        remaining_lines=len(incidence), candidates_per_line=24,
        normalized_graph_basis=candidates[0],
        determinant_counts=dict(Counter(determinant(b) for b in planes)),
        cnf_sha256=file_hash(prefix.with_suffix('.cnf')),
    )
    save_json(prefix.with_suffix('.encoding.json'), report)
    return stars, candidates, incidence, report


def solve(prefix, seconds, data):
    stars, candidates, incidence, encoding = data
    cnf = prefix.with_suffix('.cnf')
    witness = prefix.with_suffix('.witness')
    result = run_monitored(
        ['cadical', '--report', '--stats', '--no-colors', '-t', str(seconds),
         '-w', str(witness), str(cnf)], prefix, seconds,
    )
    log = prefix.with_suffix('.log').read_text()
    result['statistics'] = statistics(log)
    result['status'] = 'UNKNOWN; no existence or nonexistence conclusion'
    if result['return_code'] == 10:
        model_text = witness.read_text()
        chosen = {int(v) for line in model_text.splitlines() if line.startswith('v ')
                  for v in line.split()[1:] if int(v) > 0}
        assert all(sum(v in chosen for v in cell) == 1 for cell in incidence.values())
        blocks = stars + [basis for v, basis in enumerate(candidates, 1) if v in chosen]
        verification = verify_blocks(blocks, include_sections=True)
        save_json(prefix.with_suffix('.candidate.json'), {'blocks': blocks})
        save_json(prefix.with_suffix('.validation.json'), verification)
        assert verification['valid']
        result['status'] = 'SAT; complete 381-block design independently verified'
    elif result['return_code'] == 20:
        result['status'] = 'UNSAT solver response; certificate still required'
    result['encoding'] = encoding
    result['proof_recording'] = False
    if result['return_code'] == 0 and not result['stop_reason']:
        result['stop_reason'] = 'solver_wall_limit'
    save_json(prefix.with_suffix('.result.json'), result)
    print(result, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds', type=int, default=0)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not 0 <= args.seconds <= 600:
        parser.error('--seconds must be in [0, 600]')
    if args.output.with_suffix('.cnf').exists():
        parser.error('--output must use a fresh prefix to preserve existing evidence')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    data = build(args.output)
    print(data[-1], flush=True)
    if args.seconds:
        solve(args.output, args.seconds, data)


if __name__ == '__main__':
    main()
