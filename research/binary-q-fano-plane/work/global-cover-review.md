# Independent review of the unrestricted cover model

The prepared model in [`global_cover.py`](global_cover.py) is an exact existence encoding of \(S_2(2,3,7)\), up to a lossless normalization of two disjoint blocks. This conclusion concerns the supplied CNF and XOR data together. It is not an existence or nonexistence result, and this review ran no solver.

The audited artifact is `data/global-cover-native-30`, with full hashes and machine checks retained in [`global-cover-review.json`](data/global-cover-review.json). The independent checker imports neither `global_cover` nor `finite_geometry`; its full source appears below. A separate agent independently checked the hand proof of the cover equivalence and normalization.

## Cover equivalence

Write \(x_B\in\{0,1\}\) for each of the 11811 three-dimensional subspaces, and let \(c_L=\sum_{B\supseteq L}x_B\) for each two-dimensional subspace \(L\). Every three-dimensional binary space contains seven two-dimensional subspaces. Thus the constraints

\[
c_L\equiv1\pmod2\quad\text{for every }L,
\qquad \sum_Bx_B=381
\]

imply

\[
\sum_Lc_L=7\sum_Bx_B=7\cdot381=2667.
\]

There are exactly 2667 lines. Each integer \(c_L\) is nonnegative and odd, hence at least one. Equality of their sum with the number of lines forces every \(c_L=1\). Conversely, every design satisfies all these constraints. No hyperplane section or automorphism group enters the argument.

The all-one plane assignment witnesses consistency only of the XOR subsystem, because every line lies in 31 planes. Its weight is 11811, so it does not satisfy the full model.

## Normalization

Distinct design blocks meet in at most a point, because a shared line would be covered twice. There are 63 lines through a point, and each block through that point contains three of them. Every point therefore belongs to 21 blocks.

Fix a design block \(B\). Its seven points each lie in 20 other blocks. Those \(7\cdot20=140\) blocks are distinct: a block counted at two points of \(B\) would contain their common line. Hence exactly

\[
381-1-140=240
\]

other blocks have zero-dimensional intersection with \(B\).

For any ordered pair of disjoint three-dimensional subspaces, concatenating their bases gives six independent vectors. Extend these to a basis of the seven-dimensional ambient space and map that basis to the standard basis. The corresponding element of \(\operatorname{GL}(7,2)\) sends the two blocks to \(\langle1,2,4\rangle\) and \(\langle8,16,32\rangle\), using integer bit coordinates. Thus every possible design has a linearly equivalent representative satisfying the two fixed-block units. Their variable indices in the supplied catalog are 1 and 11797. This normalization preserves existence, but not the raw number of satisfying assignments.

## Geometric audit

The checker enumerated all ambient lines directly as the sets \(\{a,b,a+b\}\) for distinct nonzero vectors. It compared this set with all 2667 supplied line spans, checking basis dimensions and uniqueness. For the plane catalog, it checked 11811 distinct valid three-dimensional spans; this exhausts all planes because the independent-basis count is

\[
\frac{127\cdot126\cdot124}{7\cdot6\cdot4}=11811.
\]

For every catalog plane, its seven lines were reconstructed as the kernels of the seven nonzero linear functionals on its three-dimensional coefficient space. All 82677 incidences agreed with the supplied XOR rows. Every line had degree 31 and every plane degree seven. Independent elimination using the lowest set bit as pivot gave XOR rank 2052, agreeing with the author's elimination using the highest set bit. The right side of every XOR row is one.

## Counter audit

All 165223 CNF clauses were parsed. The checker inspected all 11804 gates and verified their variable mappings, their exact local clauses and their order. There were exactly 11797 full adders and seven half adders. Every gate had distinct input/output variables, used currently active input variables, and introduced two fresh variables. There are 35419 variables in total.

Every gate was normalized to one of two common local CNF templates. All 48 possible local truth assignments across those two templates were checked against

\[
\sum_i a_i=s+2c.
\]

This checks the actual clauses of every gate, with exhaustive evaluation of the two resulting templates; it does not merely sample complete counter inputs.

For a global invariant, every original input started as an active token of weight one. A gate could consume only tokens of equal weight \(w\), removing them and introducing its sum token of weight \(w\) and carry token of weight \(2w\). The checker verified that the final active tokens were exactly the 14 advertised output bits, of weights \(1,2,\ldots,8192\). Hence summing the checked local identities proves that these bits represent the number of selected planes without omitted inputs, duplicated consumption or discarded carry. Fresh outputs and the acyclic order also prove that any assignment of the original inputs extends uniquely through the gates.

The remaining clauses were exactly the 14 units setting those bits to 381 and the two advertised fixed-block units. No other clause was present. Thus the counter accepts exactly weight 381 with the chosen pair included, and introduces no hidden restriction on the design search.

## Scope and resource

The retained run used about 0.431 CPU seconds and 104.4 MB peak resident memory. The checker imposed a five-second soft CPU limit. The model is ready for an unrestricted existence search, but this audit does not certify the native solver's loading of XOR data, a search result or an UNSAT proof. Any SAT assignment must still be decoded and independently checked on all lines; any nonexistence claim requires an independently checked proof covering the full formula.

## Loader review

A later bounded review inspected the native runner and its result-validation boundary before the scheduled search. The reviewed runner hash is recorded in the JSON's `loader_review` field. Before isolated mock execution, the actual prepared configuration passed its source and input hash checks. Those checks include the geometry verifier after a review correction; the run guard also now rejects existing candidate or validation files. Both changes were made before any search, and the configuration retains the former runner hash and amendment reason.

Three isolated executions replaced the native library with a fake solver. Each received exactly the complete sequence of 165223 supplied CNF clauses and all 2667 supplied XOR rows, with every XOR right side true. Each made exactly one solve call with one thread and a 30-second limit. The UNKNOWN and UNSAT branches retained their stated conclusion limits. A fake SAT response consisting of all-false variables was rejected by the original-input check after its raw model had been saved; no candidate was produced. No native library was loaded or native solve performed by this review.

Read-through also confirmed that a candidate is saved only after the returned assignment satisfies every CNF clause, every XOR row and the 381-block count. After the monitored worker exits, the parent separately calls `verify_blocks(..., include_sections=True)` on its decoded bases. A worker interrupted after saving its raw model but before saving the candidate leaves evidence for later validation; it does not establish existence. A solver UNSAT response has no independently checked proof in this run.

The fake-solver audit used about 0.778 CPU seconds and 116.5 MB peak resident memory. It checks the Python loading and reporting branches; actual native behavior and watchdog execution are separate evidence. The source for this additional check is retained at the end of this document.

## Reproduction

Run from the repository root. Save the following Python code verbatim as `/tmp/global_cover_independent_review.py`, then run it with a fresh output filename:

```sh
UV_CACHE_DIR=/tmp/binary-q-fano-uv-cache uv run /tmp/global_cover_independent_review.py /tmp/global-cover-review-replay.json
```

The checker refuses to overwrite its output file. The SHA-256 of the code below, including its final newline, is recorded as `review_source_sha256` in the retained JSON. Resource measurements can vary between runs.

```python
"""Independent audit; imports neither encoder nor finite geometry module."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import resource
import sys
from time import process_time

resource.setrlimit(resource.RLIMIT_CPU, (5, 6))
started = process_time()
base = Path('research/binary-q-fano-plane/work/data/global-cover-native-30')
paths = {s: Path(str(base) + s) for s in
         ('.cnf', '.xor.json', '.counter.json', '.encoding.json')}
x = json.loads(paths['.xor.json'].read_text())
k = json.loads(paths['.counter.json'].read_text())
e = json.loads(paths['.encoding.json'].read_text())

def points(basis):
    assert all(type(v) is int and 0 < v < 128 for v in basis)
    result = [0]
    for v in basis:
        result += [v ^ w for w in result]
    assert len(set(result)) == len(result)
    return result

assert len(x['line_bases']) == 127 * 126 // (3 * 2) == 2667
assert len(x['plane_bases']) == 127 * 126 * 124 // (7 * 6 * 4) == 11811
assert x['variables'] == 11811 and x['all_right_sides'] is True
line_points = [frozenset(points(b)[1:]) for b in x['line_bases']]
assert all(len(b) == 2 for b in x['line_bases'])
assert len(set(line_points)) == 2667
all_lines = {frozenset((a, b, a ^ b)) for a, b in combinations(range(1, 128), 2)}
assert set(line_points) == all_lines
lookup = {s: i for i, s in enumerate(line_points)}
plane_points = [points(b) for b in x['plane_bases']]
assert all(len(b) == 3 for b in x['plane_bases'])
assert len({frozenset(s) for s in plane_points}) == 11811
# Each kernel of a nonzero functional on F_2^3 is a distinct plane line.
kernels = [[c for c in range(1, 8) if (f & c).bit_count() % 2 == 0]
           for f in range(1, 8)]
rows = [[] for _ in range(2667)]
for j, ps in enumerate(plane_points, 1):
    for kernel in kernels:
        rows[lookup[frozenset(ps[c] for c in kernel)]].append(j)
assert rows == x['row_variables']
assert Counter(map(len, rows)) == {31: 2667}
assert Counter(v for row in rows for v in row) == {i: 7 for i in range(1, 11812)}

pivots = {}
for row in rows:
    mask = sum(1 << (v - 1) for v in row)
    while mask:
        p = mask & -mask
        if p not in pivots:
            pivots[p] = mask
            break
        mask ^= pivots[p]
assert len(pivots) == e['xor_rank'] == 2052

cnf_lines = paths['.cnf'].read_text().splitlines()
assert cnf_lines[0].split() == ['p', 'cnf', '35419', '165223']
cnf = []
for line in cnf_lines[1:]:
    literals = list(map(int, line.split()))
    assert literals[-1] == 0 and all(0 < abs(v) <= 35419 for v in literals[:-1])
    cnf.append(tuple(literals[:-1]))
assert len(cnf) == 165223
assert k['input_variables'] == list(range(1, 11812))
active = dict.fromkeys(k['input_variables'], 1)
seen = set(active)
templates = {}
offset = 0
gate_histogram = Counter()
for g in k['gates']:
    n = len(g) - 2
    assert n in (2, 3) and len(set(g)) == len(g)
    assert all(v in active for v in g[:-2]) and not seen.intersection(g[-2:])
    assert g[-2:] == [len(seen) + 1, len(seen) + 2]
    weights = {active.pop(v) for v in g[:-2]}
    assert len(weights) == 1
    w = weights.pop()
    active[g[-2]], active[g[-1]] = w, 2 * w
    seen.update(g[-2:])
    count = 7 if n == 2 else 14
    mapping = {v: i + 1 for i, v in enumerate(g)}
    normalized = tuple(tuple(mapping[abs(v)] * (1 if v > 0 else -1) for v in clause)
                       for clause in cnf[offset:offset + count])
    if n not in templates:
        templates[n] = normalized
    assert normalized == templates[n]
    offset += count
    gate_histogram[n] += 1
assert offset == 165207 and gate_histogram == {3: 11797, 2: 7}
assert seen == set(range(1, 35420))
assert len(k['output_bits_low_first']) == 14
assert active == {v: 1 << bit for bit, v in enumerate(k['output_bits_low_first'])}
truth_count = 0
for n, clauses in templates.items():
    for bits in product((False, True), repeat=n + 2):
        holds = all(any(bits[abs(v) - 1] == (v > 0) for v in c) for c in clauses)
        assert holds == (sum(bits[:n]) == int(bits[n]) + 2 * int(bits[n + 1]))
        truth_count += 1
target = [v if (381 >> bit) & 1 else -v
          for bit, v in enumerate(k['output_bits_low_first'])]
assert k['target'] == 381 and k['target_unit_literals'] == target
fixed_bases = [[1, 2, 4], [8, 16, 32]]
assert k['fixed_disjoint_block_bases'] == fixed_bases
fixed = [x['plane_bases'].index(b) + 1 for b in fixed_bases]
assert fixed == k['fixed_block_variables']
assert not set(plane_points[fixed[0] - 1][1:]).intersection(plane_points[fixed[1] - 1][1:])
assert cnf[offset:] == [(v,) for v in target + fixed]
for suffix in ('.cnf', '.xor.json', '.counter.json'):
    assert sha256(paths[suffix].read_bytes()).hexdigest() == e['file'][suffix]['sha256']

report = {
    'status': 'PASS: exact unrestricted existence encoding, not a solution',
    'imports_author_encoder_or_geometry': False,
    'geometry': {
        'all_2667_lines_independently_enumerated_from_point_pairs': True,
        '11811_unique_valid_planes_exhaust_gaussian_binomial_count': True,
        'all_82677_incidences_rebuilt_from_functional_kernels': True,
        'line_degree': 31, 'plane_degree': 7, 'xor_rhs': True,
        'xor_rank_low_pivot_independent_elimination': len(pivots),
    },
    'counter': {
        'variables': len(seen), 'cnf_clauses': len(cnf),
        'adder_clauses': offset, 'full_adders': gate_histogram[3],
        'half_adders': gate_histogram[2],
        'all_gates_normalized_and_checked': True,
        'distinct_gate_templates': len(templates),
        'all_local_truth_assignments_checked': truth_count,
        'inputs_consumed_once_by_weight_conserving_compression': True,
        'outputs_are_exactly_14_terminal_binary_digits': True,
        'target': 381, 'target_unit_count': len(target),
        'fixed_block_variables': fixed,
        'no_extra_clauses': True,
    },
    'mathematics': {
        'odd_cover_plus_381_blocks_is_exact_cover': True,
        'point_degree': 21, 'other_blocks_meeting_a_fixed_block': 140,
        'disjoint_partners_per_block': 240,
        'two_disjoint_blocks_normalization_preserves_existence': True,
        'normalization_does_not_preserve_raw_solution_count': True,
        'hyperplane_or_group_invariance_assumed': False,
    },
    'artifact_sha256': {s: sha256(p.read_bytes()).hexdigest() for s, p in paths.items()},
    'review_source_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
    'cpu_seconds': process_time() - started,
    'peak_rss_bytes': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    'solver_run': False, 'complete_design_found': False,
}
out = Path(sys.argv[1]) if len(sys.argv) > 1 else base.parent / 'global-cover-review.json'
assert not out.exists()
out.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
```

## Loader checker

Save this code as `/tmp/global_cover_loader_review.py` and run it from the repository root with `UV_CACHE_DIR=/tmp/binary-q-fano-uv-cache uv run /tmp/global_cover_loader_review.py`. It writes a temporary report in `/tmp`; all solver calls use a fake Python object. Source and input hash checks run before that replacement.

```python
"""Exercise loader branches using a fake solver; never load pycryptosat."""
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import resource
import sys
import tempfile
from time import process_time
from types import ModuleType

resource.setrlimit(resource.RLIMIT_CPU, (5, 6))
started = process_time()
work = Path('research/binary-q-fano-plane/work').resolve()
sys.path.insert(0, str(work))
import global_cover_search as g

original_prefix = work / 'data/global-cover-native-30'
encoding, config = g.checked_inputs(original_prefix)
variables, expected_cnf = g.runtime.read_cnf(original_prefix.with_suffix('.cnf'))
expected_xor = json.loads(original_prefix.with_suffix('.xor.json').read_text())['row_variables']
assert (variables, len(expected_cnf), len(expected_xor)) == (35419, 165223, 2667)
assert 'pycryptosat' not in sys.modules
fake = ModuleType('pycryptosat')
fake.__file__ = '/tmp/global-review-fake-pycryptosat'
sys.modules['pycryptosat'] = fake
original_hash = g.io.file_hash
g.io.file_hash = lambda path: (g.runtime.PINNED_BINARY_SHA256
                              if str(path) == fake.__file__ else original_hash(path))
g.version = lambda name: g.runtime.PINNED_VERSION
g.checked_inputs = lambda prefix: (encoding, config)
checks = {}
for name, result in [('UNKNOWN', None), ('UNSAT', False), ('invalid_SAT', True)]:
    recorded_cnf, recorded_xor, solve_calls = [], [], []
    class FakeSolver:
        def __init__(self, **kwargs):
            assert kwargs == {'verbose': 3, 'time_limit': 30, 'threads': 1}
        def add_clause(self, row):
            recorded_cnf.append(row)
        def add_xor_clause(self, row, rhs):
            assert rhs is True
            recorded_xor.append(row)
        def solve(self, **kwargs):
            assert kwargs == {'time_limit': 30}
            solve_calls.append(True)
            return result, ([None] + [False] * variables if result is True else None)
    fake.Solver = FakeSolver
    with tempfile.TemporaryDirectory(prefix='global-loader-review-') as directory:
        prefix = Path(directory) / 'test'
        for suffix in ('.cnf', '.xor.json'):
            prefix.with_suffix(suffix).symlink_to(original_prefix.with_suffix(suffix))
        rejected = False
        with redirect_stdout(io.StringIO()):
            try:
                g.worker(prefix)
            except AssertionError:
                rejected = True
        assert recorded_cnf == expected_cnf and recorded_xor == expected_xor
        assert solve_calls == [True]
        if result is True:
            assert rejected
            assert prefix.with_suffix('.model.json').exists()
            assert not prefix.with_suffix('.candidate.json').exists()
            assert not prefix.with_suffix('.worker-result.json').exists()
            checks[name] = 'All-false fake model rejected; raw model retained before checks, no candidate saved.'
        else:
            assert not rejected
            report = json.loads(prefix.with_suffix('.worker-result.json').read_text())
            assert report['native_status'] == name
            assert 'no ' in report['status'] and 'conclusion' in report['status']
            assert not prefix.with_suffix('.candidate.json').exists()
            checks[name] = report['status']
report = {
    'status': 'PASS: read-through and isolated fake-solver branch check',
    'native_solver_loaded_or_called': False,
    'author_input_or_source_modified': False,
    'prepared_source_input_hashes_checked_before_mock': True,
    'cnf_clauses_loaded_in_each_mock': len(expected_cnf),
    'native_xor_rows_loaded_in_each_mock': len(expected_xor),
    'all_native_xor_right_sides': True,
    'solve_calls_per_mock': 1,
    'threads': 1,
    'time_limit_seconds': 30,
    'mock_status_checks': checks,
    'independent_geometry_validation_after_monitor_return': True,
    'geometry_validation_include_sections': True,
    'run_config_sha256': original_hash(original_prefix.with_suffix('.run-config.json')),
    'source_sha256': {name: original_hash(work / name) for name in
                      ('global_cover_search.py', 'affine_cover_search.py',
                       'affine_search.py', 'finite_geometry.py')},
    'checker_source_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
    'cpu_seconds': process_time() - started,
    'peak_rss_bytes': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
}
Path('/tmp/global-cover-loader-review-result.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
```
