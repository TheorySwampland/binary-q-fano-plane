# Independent review of the prescribed ruling section

The local model asks for a collection of three-dimensional subspaces of a six-dimensional binary space, with no line used twice and point degree exactly five. It additionally contains the specified fourteen ruling planes and excludes the remaining ruling plane \(B=\langle1,2,4\rangle\). The last exclusion is a separate assumption from the repair problem, not a consequence of ordinary section regularity.

## Local scope

The ambient geometry contains 1395 planes, 651 lines and 63 nonzero points. Every plane has seven nonzero points and seven lines. A line belongs to 15 planes, while a point belongs to 155 planes.

If each point belongs to exactly five selected planes, then double counting point incidences gives

\[
7|\mathcal E|=63\cdot5=315,
\qquad |\mathcal E|=45.
\]

Pairwise at-most-one conditions on every line make these 45 planes a packing. They cover 315 distinct lines, leaving 336 of the 651 lines uncovered. No line exact-cover requirement is appropriate here. A satisfying assignment would establish only this prescribed six-dimensional section; it would not construct a seven-dimensional design. A checked UNSAT proof would exclude this local section condition, with any implication for a repair distance requiring the separate repair theorem.

## Forced plane compatibility

Write the six-dimensional space as \(B\oplus F\), with \(B\cong\Lambda^2F\) and \(\dim F=3\). For each two-dimensional \(W\le F\) and each of the two cosets \(t+W\), define

\[
D(W,t)=\{(a+t\wedge w,w):a\in\Lambda^2W,\ w\in W\}.
\]

This is a three-dimensional subspace and depends only on \(t+W\). There are seven choices of \(W\), giving fourteen prescribed planes.

For the same \(W\) and different cosets, two such planes intersect exactly in \(\Lambda^2W\). For distinct \(W,W'\), their intersection in \(F\) is a point \(\langle f\rangle\). The two lines \(\Lambda^2W\) and \(\Lambda^2W'\) span the two-dimensional space \(f\wedge F\); the two corresponding affine lines of possible first coordinates intersect in exactly one point. Thus these two prescribed planes also meet in exactly one point. Consequently all fourteen are mutually compatible with the line at-most-one requirement.

For the quadratic form \(Q(b,f)=b\wedge f\), identifying \(\Lambda^3F\) with the binary field, their point degrees are two at the seven points of \(B\), three at the 28 singular points outside \(B\), and zero at the 28 nonsingular points. Each point's remaining capacity is therefore nonnegative. This compatibility calculation does not prove completion to degree five.

A separate reviewer independently confirmed the pair intersections, degree counts, and distinction between 315 covered lines and all 651 ambient lines.

## Artifact audit

The prepared [formula](data/odd-cover-section.cnf), [geometry](data/odd-cover-section.geometry.json), [counter description](data/odd-cover-section.counter.json) and [encoding record](data/odd-cover-section.encoding.json) pass the independent audit. The [report](data/odd-cover-section-review.json) records their hashes and the reviewed source hash `d75e90c10fc1815ad1f67781c9a7f9d9f813c04a6352c3227b91485dd4b72ed5`. The audit used 0.265001 CPU seconds and 102596608 bytes peak resident memory, with a two-second soft CPU limit. It did not import the author's encoder, counter or geometry module and did not start a solver.

The checker independently enumerates all ambient lines from pairs of distinct nonzero vectors. It expands every stored plane basis, verifies three-dimensionality and uniqueness, and compares the count with the Gaussian binomial coefficient 1395. It reconstructs every plane's seven lines as kernels of nonzero linear functionals on its three-dimensional coordinate space. This checks all 9765 line incidences and 9765 point incidences, including every row's expected length. It reconstructs the fourteen prescribed planes directly from all seven choices of \(W\) and two cosets, using wedge minors, and checks their pair intersections and point degrees. The excluded variable is independently identified as the span of \(1,2,4\).

The CNF has 20295 variables and 199851 clauses. Its first 68355 clauses are exactly the pairwise at-most-one constraints for the 651 lines, followed by fourteen positive units and the negative unit excluding \(B\). The remaining clauses implement 63 point counters. Each counter consumes exactly its independently reconstructed 155 incident plane variables and has 147 full adders, three half adders, and eight terminal bits fixed to the binary representation of five, including all higher zero bits. Every gate uses fresh outputs and consumes equal-weight active inputs, so its sum and carry preserve the weighted integer sum. Every terminal weight is checked. All 9450 gates match their normalized local templates, and the templates pass exhaustive verification on all 48 possible input/output Boolean assignments. Thus every clause is accounted for and the counters impose exact degree five.

The geometry's diagnostic candidate reduction identifies 743 planes conflicting with the prescribed fourteen and 637 compatible unforced candidates after excluding \(B\). All 1395 plane variables remain in the CNF; the diagnostic list adds no extra restriction. A completion would select 31 of those 637 candidates. This audit establishes the encoding's meaning, without establishing whether it is satisfiable.

## Reproduction

The complete independent checker is retained below. Save that code block verbatim to a temporary Python file, then run from the repository root with a fresh output filename:

```sh
UV_CACHE_DIR=/tmp/binary-q-fano-uv-cache uv run --no-project python /tmp/odd_cover_section_independent_review.py /tmp/odd-cover-section-review-replay.json
```

The checker's SHA-256 is `3b5b710c68cf583bc8aa69a1a1130b61657da9d875f1ea73e22d9e29168b4367`. It checks the prepared artifact hashes, refuses to overwrite its requested report, and never invokes a solver. Its scope does not include the separate repair theorem or any subsequent native runner.

```python
"""Independent geometry, complete-CNF and point-counter audit; no solver."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import resource
import sys
from time import process_time

resource.setrlimit(resource.RLIMIT_CPU, (2, 3))
started = process_time()
work = Path('research/binary-q-fano-plane/work')
base = work / 'data/odd-cover-section'
e = json.loads(base.with_suffix('.encoding.json').read_text())
g = json.loads(base.with_suffix('.geometry.json').read_text())
c = json.loads(base.with_suffix('.counter.json').read_text())
digest = lambda p: sha256(p.read_bytes()).hexdigest()
assert digest(work / 'odd-cover-section.py') == e['source_sha256']
assert digest(work / 'global_cover.py') == e['counter_source_sha256']
assert digest(work / 'finite_geometry.py') == e['geometry_source_sha256']
for suffix, record in e['file'].items():
    path = base.with_suffix(suffix)
    assert path.name == record['name'] and path.stat().st_size == record['bytes']
    assert digest(path) == record['sha256']

def expand(basis):
    assert all(type(v) is int and 0 < v < 64 for v in basis)
    values = [0]
    for v in basis:
        values += [u ^ v for u in values]
    assert len(set(values)) == 1 << len(basis)
    return values

assert g['ambient_dimension'] == 6
planes = [expand(b) for b in g['plane_bases']]
assert all(len(b) == 3 for b in g['plane_bases'])
plane_sets = [frozenset(p[1:]) for p in planes]
assert len(plane_sets) == len(set(plane_sets)) == 63 * 62 * 60 // (7 * 6 * 4) == 1395
line_sets = [frozenset(expand(b)[1:]) for b in g['line_bases']]
assert all(len(b) == 2 for b in g['line_bases'])
ambient_lines = {frozenset((a, b, a ^ b)) for a, b in combinations(range(1, 64), 2)}
assert len(line_sets) == 651 and set(line_sets) == ambient_lines
line_index = {s: i for i, s in enumerate(line_sets)}
plane_index = {s: i for i, s in enumerate(plane_sets, 1)}
line_rows = [[] for _ in range(651)]
point_rows = [[] for _ in range(63)]
kernels = [[a for a in range(1, 8) if (f & a).bit_count() % 2 == 0] for f in range(1, 8)]
plane_lines = []
for variable, ps in enumerate(planes, 1):
    indices = sorted(line_index[frozenset(ps[a] for a in kernel)] for kernel in kernels)
    assert len(set(indices)) == 7
    plane_lines.append(indices)
    for i in indices:
        line_rows[i].append(variable)
    for p in ps[1:]:
        point_rows[p - 1].append(variable)
assert plane_lines == g['plane_line_indices_zero_based']
assert line_rows == g['line_choice_variables']
assert point_rows == g['point_choice_variables_1_through_63']
assert Counter(map(len, line_rows)) == {15: 651}
assert Counter(map(len, point_rows)) == {155: 63}

# Reconstruct the ruling directly by all points in each parametrized plane.
def wedge(a, b):
    return sum(((((a >> i) & 1) * ((b >> j) & 1)) ^
                (((a >> j) & 1) * ((b >> i) & 1))) << k
               for k, (i, j) in enumerate(combinations(range(3), 2)))

two_spaces = {frozenset((0, a, b, a ^ b)) for a, b in combinations(range(1, 8), 2)}
assert len(two_spaces) == 7
forced_sets = set()
for W in two_spaces:
    u, v = sorted(W - {0})[:2]
    vertical = wedge(u, v)
    for t in (0, min(set(range(8)) - W)):
        span = frozenset((a ^ wedge(t, f)) | (f << 3)
                         for a in (0, vertical) for f in W)
        assert len(span) == 8
        forced_sets.add(span - {0})
assert len(forced_sets) == 14
forced = g['forced_generator_variables']
assert len(forced) == 14 and {plane_sets[i - 1] for i in forced} == forced_sets
assert all(len(a & b) == 1 for a, b in combinations(forced_sets, 2))
B = frozenset(range(1, 8))
excluded = plane_index[B]
assert excluded == g['excluded_B_variable'] == 1 and excluded not in forced
for item in g['forced_generator_construction']:
    W = frozenset(expand(item['W_basis']))
    assert W in two_spaces
    t = item['coset_representative']
    assert t in (0, min(set(range(8)) - W))
    assert item['vertical_point'] == wedge(*item['W_basis'])
    assert frozenset(expand(item['plane_basis'])[1:]) in forced_sets
forced_degrees = Counter(v for s in forced_sets for v in s)
def q(v):
    return (((v & 1) * ((v >> 5) & 1)) ^
            (((v >> 1) & 1) * ((v >> 4) & 1)) ^
            (((v >> 2) & 1) * ((v >> 3) & 1)))
assert sum(q(v) == 0 for v in range(1, 64)) == 35
assert all(forced_degrees[v] == (2 if v in B else 3 if q(v) == 0 else 0)
           for v in range(1, 64))
forced_lines = set(i for v in forced for i in plane_lines[v - 1])
assert len(forced_lines) == 98 and sorted(forced_lines) == g['forced_line_indices_zero_based']
conflicting = {i for i, ps in enumerate(plane_sets, 1)
               if i not in forced and any(len(ps & fs) == 3 for fs in forced_sets)}
allowed = set(range(1, 1396)) - set(forced) - conflicting - {excluded}
assert len(conflicting) == 743 and len(allowed) == 637
assert sorted(conflicting) == g['candidates_conflicting_with_forced_generators']
assert sorted(allowed) == g['unforced_candidates_compatible_with_all_fixed_units']
for item, row in zip(g['point_residual_count'], point_rows):
    p = item['point']
    assert item['forced_degree'] == forced_degrees[p]
    assert item['remaining_target'] == 5 - forced_degrees[p]
    assert item['compatible_unforced_candidates'] == len(allowed.intersection(row))

text = base.with_suffix('.cnf').read_text().splitlines()
assert text[0] == 'p cnf 20295 199851'
clauses = []
for row in text[1:]:
    values = list(map(int, row.split()))
    assert values[-1] == 0 and all(0 < abs(v) <= 20295 for v in values[:-1])
    clauses.append(tuple(values[:-1]))
expected_line = [(-a, -b) for row in line_rows for a, b in combinations(row, 2)]
assert len(expected_line) == len(set(expected_line)) == 68355
assert clauses[:68355] == expected_line
assert clauses[68355:68370] == [(v,) for v in forced] + [(-excluded,)]

offset = 68370
seen = set(range(1, 1396))
gate_histogram = Counter()
templates = {}
assert len(c['point_counters']) == 63
for point, counter in enumerate(c['point_counters'], 1):
    assert counter['point'] == point
    assert counter['input_variables'] == point_rows[point - 1]
    assert counter['first_auxiliary_variable'] == len(seen) + 1
    before = len(seen)
    active = dict.fromkeys(counter['input_variables'], 1)
    local_gate_histogram = Counter()
    for gate in counter['gates']:
        n = len(gate) - 2
        assert n in (2, 3) and len(set(gate)) == len(gate)
        assert all(v in active for v in gate[:-2])
        assert gate[-2:] == [len(seen) + 1, len(seen) + 2]
        weights = {active.pop(v) for v in gate[:-2]}
        assert len(weights) == 1
        w = weights.pop()
        active[gate[-2]], active[gate[-1]] = w, 2 * w
        seen.update(gate[-2:])
        count = 7 if n == 2 else 14
        mapping = {v: i + 1 for i, v in enumerate(gate)}
        normalized = tuple(tuple(mapping[abs(v)] * (1 if v > 0 else -1) for v in row)
                           for row in clauses[offset:offset + count])
        if n not in templates:
            templates[n] = normalized
        assert normalized == templates[n]
        offset += count
        gate_histogram[n] += 1
        local_gate_histogram[n] += 1
    assert local_gate_histogram == {3: 147, 2: 3}
    assert len(seen) - before == 300 and counter['last_auxiliary_variable'] == len(seen)
    outputs = counter['output_bits_low_first']
    assert len(outputs) == 8
    assert active == {v: 1 << i for i, v in enumerate(outputs)}
    target = [v if (5 >> i) & 1 else -v for i, v in enumerate(outputs)]
    assert counter['target'] == 5 and target == counter['target_unit_literals']
    assert clauses[offset:offset + 8] == [(v,) for v in target]
    offset += 8
truth_count = 0
for n, template in templates.items():
    for bits in product((False, True), repeat=n + 2):
        holds = all(any(bits[abs(v) - 1] == (v > 0) for v in row) for row in template)
        assert holds == (sum(bits[:n]) == bits[n] + 2 * bits[n + 1])
        truth_count += 1
assert offset == len(clauses) == 199851 and len(seen) == 20295
assert gate_histogram == {3: 9261, 2: 189} and truth_count == 48
assert [row for row in clauses if len(row) == 1 and abs(row[0]) <= 1395] == [(v,) for v in forced] + [(-1,)]
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == 'darwin' else 1024)
assert peak < 300_000_000
report = {
    'status':'PASS: exact prescribed regular-six-dimensional-section CNF, not solved',
    'scope':'A 45-plane packing in F2^6 containing E14 and excluding B, with every nonzero point in exactly five planes. No global repair or design conclusion.',
    'imports_author_encoder_counter_or_geometry':False,
    'complete_plane_count':1395, 'independent_line_count':651, 'point_count':63,
    'all_9765_line_incidences_reconstructed':True,
    'all_9765_point_incidences_reconstructed':True,
    'forced_generators_reconstructed_from_all_W_and_cosets':14,
    'fixed_B_excluded_variable':1,
    'forced_plane_pair_intersection_dimension':1,
    'forced_point_degree_histogram':{'2':7,'3':28,'0':28},
    'line_at_most_one_clauses':68355,
    'line_exact_cover_imposed':False,
    'point_counters':63, 'point_counter_target':5, 'point_counter_bits':8,
    'all_point_counter_gates_and_weight_invariants_checked':True,
    'global_auxiliary_offsets_are_fresh_and_disjoint':True,
    'full_adders':9261, 'half_adders':189, 'exhaustive_local_truth_assignments':truth_count,
    'all_199851_clauses_accounted_for':True,
    'variables':20295,
    'diagnostic_conflicting_candidates':743,
    'diagnostic_compatible_unforced_candidates':637,
    'diagnostic_candidate_reduction_adds_no_clauses':True,
    'plane_count_implied_by_point_constraints':45,
    'covered_line_count_implied_by_model':315,
    'uncovered_line_count_implied_by_model':336,
    'source_sha256':e['source_sha256'],
    'counter_source_sha256':e['counter_source_sha256'],
    'geometry_source_sha256':e['geometry_source_sha256'],
    'artifact_sha256':{s:digest(base.with_suffix(s)) for s in
                       ('.cnf','.geometry.json','.counter.json','.encoding.json')},
    'checker_source_sha256':digest(Path(__file__)),
    'cpu_seconds':process_time()-started, 'peak_rss_bytes':peak,
    'solver_run':False,
}
output = Path(sys.argv[1]) if len(sys.argv) > 1 else work / 'data/odd-cover-section-review.json'
assert not output.exists()
output.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
```
