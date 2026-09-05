# Independent review of the three-block normalization and propagation cut

The final scheme fixes a third block by a lossless coordinate normalization, then adds explicit consequences of exact line coverage. The third unit preserves existence, not every assignment satisfying the earlier two-block normalization. After this normalization, the negative units and crossline clauses preserve every remaining model.

## Mathematical proof

The original model requires odd coverage of every one of the 2667 lines and exactly 381 selected planes. Its total line incidence is \(7\cdot381=2667\), so every line has coverage exactly one. It also fixes the disjoint planes \(A=\langle1,2,4\rangle\) and \(B=\langle8,16,32\rangle\).

Put \(H=A\oplus B\). If \(t\) design blocks are contained in this six-dimensional space, its 651 lines are covered seven at a time by these blocks and one at a time by every other block. Consequently \(651=7t+(381-t)\), so \(t=45\).

Each point belongs to 21 blocks. Among the other 379 blocks, 140 meet \(A\) and 140 meet \(B\). Exactly 49 meet both: the 49 lines \(\langle p,q\rangle\), with nonzero \(p\in A\) and \(q\in B\), each determine a unique such design block. Its intersections with \(A\) and \(B\) are each one point, so no block is counted for two pairs. Inclusion-exclusion therefore leaves \(379-140-140+49=148\) blocks disjoint from both \(A\) and \(B\). At most 43 of these are contained in \(H\), leaving at least 105 outside \(H\).

Choose such a block \(C\). The two-dimensional space \(D=C\cap H\) is disjoint from both \(A\) and \(B\); its two projections into \(A\) and \(B\) are injective. Choose a basis of \(D\), extend its two projected bases separately to bases of \(A\) and \(B\), and complete these six vectors with any vector of \(C\setminus H\). Mapping this ambient basis to the standard basis preserves \(A\) and \(B\) as subspaces and sends \(C\) to \(\langle9,18,64\rangle\). Thus requiring this third block does not eliminate every coordinate representative of any design.

## Forbidden plane count

A fixed three-dimensional space \(B\) contains seven two-dimensional subspaces. A given two-dimensional subspace lies in 31 three-dimensional spaces: these correspond to the one-dimensional spaces in the five-dimensional quotient. Removing \(B\) leaves 30 alternatives per line. If another plane contained two distinct lines of \(B\), it would contain their three-dimensional span and hence equal \(B\). Therefore all \(7\cdot30=210\) alternatives are distinct.

No three-dimensional candidate can contain a line from each of two disjoint fixed blocks. Those two lines would have zero intersection and a four-dimensional span, exceeding the candidate's dimension. The three standard fixed blocks are pairwise disjoint, so their forbidden sets are pairwise disjoint, with 630 members in total.

Each of these candidates must be false after the three fixed blocks are selected, because selecting it would cover an already covered line twice. Adding the corresponding 630 negative units changes neither the remaining original-variable solutions nor their counter extensions.

## Crossline count

There are 49 different lines \(U=\langle p,q\rangle\) with \(p\in A\setminus\{0\}\) and \(q\in B\setminus\{0\}\). Of the 31 planes containing \(U\), exactly three meet \(A\) in a line: they are \(\langle L,q\rangle\), where \(L\) is one of the three lines of \(A\) through \(p\). Three further planes meet \(B\) in a line. These six are distinct.

The three nonzero points of \(C\cap H\) are 9, 18 and 27. Each lies in a unique crossline, so exactly three of the 49 crosslines meet \(C\) in a point. For each such crossline, precisely three further containing planes are forbidden by \(C\), corresponding to the three lines of \(C\) through that intersection point. A crossline disjoint from \(C\) cannot belong to a three-dimensional plane that also contains a line of \(C\). Hence the surviving group sizes are three groups of 22 and 46 groups of 25.

The surviving groups are pairwise disjoint. Two different crosslines with both endpoints different have zero intersection and span four dimensions. If they share their \(A\)-point or their \(B\)-point, their span contains a line of the other fixed block and has already been forbidden. Thus no surviving plane belongs to two groups.

Within each group, every pairwise at-most-one clause follows from exact coverage of its crossline. Together with that line's existing odd-parity row after the forbidden candidates are false, these clauses enforce exactly one. Their number is

\[
3\binom{22}{2}+46\binom{25}{2}=14493.
\]

The final formula therefore has the original 165223 clauses, one additional positive unit for \(C\), 630 negative units, and 14493 binary clauses, for a total of 180347 clauses. It retains all 35419 variables and the original XOR rows. These explicit consequences add no invariance requirement.

## Artifact audit

The independent comparison passed. The report is [`global-cover-cut-review.json`](data/global-cover-cut-review.json), with hashes of all inputs, the new encoder and the previous model review. The checker imports neither the cut encoder nor the geometry module. A separate reviewer also independently confirmed the hand proof above.

It expanded the supplied three-space bases into seven-point sets, obtaining fixed-variable indices 1, 11797 and 7747. Direct intersections reconstructed all three 210-element forbidden sets and checked every stored line witness. For each of the 49 crosslines, it independently scanned all 11811 plane point sets for containment, obtaining exactly the advertised groups and 1216 distinct surviving variables.

The old CNF body is retained byte-for-byte; its already reviewed counter was not recomputed. The checker inspected only the appended clauses and confirmed their complete multiset is exactly the new positive unit, 630 negative units and 14493 distinct binary clauses. The XOR file is also byte-for-byte unchanged. Header counts, all new artifact hashes and all old input hashes agree with their manifests and the prior independent model review.

The run took 0.064373 CPU seconds and 61931520 bytes peak resident memory, within the three-second and 300 MB review budget. It imposed a three-second soft CPU limit. This review ran no solver and supplies no design or nonexistence certificate.

## Reproduction

From the repository root, save the code below verbatim as `/tmp/global_cover_cut_independent_review.py` and use a fresh output filename:

```sh
UV_CACHE_DIR=/tmp/binary-q-fano-uv-cache uv run /tmp/global_cover_cut_independent_review.py /tmp/global-cover-cut-review-replay.json
```

The code, including its final newline, has the `checker_source_sha256` recorded in the review JSON. It refuses to overwrite its output file.

```python
"""Reconstruct new cut only; do not import its encoder or recheck old counter."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import resource
import sys
from time import process_time

resource.setrlimit(resource.RLIMIT_CPU, (3, 4))
started = process_time()
work = Path('research/binary-q-fano-plane/work')
old = work / 'data/global-cover-native-30'
new = work / 'data/global-cover-cut'

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

e = json.loads(new.with_suffix('.encoding.json').read_text())
c = json.loads(new.with_suffix('.cut.json').read_text())
x = json.loads(old.with_suffix('.xor.json').read_text())
prior = json.loads((work / 'data/global-cover-review.json').read_text())
for suffix, expected in e['old_input_sha256'].items():
    assert digest(old.with_suffix(suffix)) == expected == prior['artifact_sha256'][suffix]
assert e['source_sha256'] == digest(work / 'global_cover_cut.py')
for suffix, record in e['file'].items():
    assert digest(new.with_suffix(suffix)) == record['sha256']
    assert new.with_suffix(suffix).stat().st_size == record['bytes']

# Expand each three-space directly into its seven nonzero points.
planes = []
for a, b, z in x['plane_bases']:
    ps = frozenset((a, b, z, a ^ b, a ^ z, b ^ z, a ^ b ^ z))
    assert len(ps) == 7 and 0 not in ps
    planes.append(ps)
line_sets = [frozenset((a, b, a ^ b)) for a, b in x['line_bases']]
line_index = {points: i for i, points in enumerate(line_sets)}
fixed_bases = [[1, 2, 4], [8, 16, 32], [9, 18, 64]]
fixed = [x['plane_bases'].index(basis) + 1 for basis in fixed_bases]
assert fixed == [1, 11797, 7747]
assert c['fixed_block_bases'] == fixed_bases and c['fixed_block_variables'] == fixed
fixed_sets = [planes[v - 1] for v in fixed]
assert all(not a & b for a, b in combinations(fixed_sets, 2))
forbidden_groups = [
    [i for i, ps in enumerate(planes, 1) if len(ps & fs) == 3]
    for fs in fixed_sets
]
assert list(map(len, forbidden_groups)) == [210, 210, 210]
assert c['forbidden_by_fixed_block'] == forbidden_groups
assert all(not set(a) & set(b) for a, b in combinations(forbidden_groups, 2))
forbidden = set().union(*map(set, forbidden_groups))
assert len(forbidden) == 630 and not forbidden.intersection(fixed)
reasons = {}
for v, fs, group in zip(fixed, fixed_sets, forbidden_groups):
    for variable in group:
        common = fs & planes[variable - 1]
        reasons[str(variable)] = {'fixed_variable': v, 'line_index': line_index[common]}
assert reasons == c['forbidden_variable_reasons']

# Rebuild each crossline's containing planes by scanning point sets,
# independently of the supplied line-to-plane incidence rows.
cross = []
binaries = []
for p in sorted(fixed_sets[0]):
    for q in sorted(fixed_sets[1]):
        line = frozenset((p, q, p ^ q))
        index = line_index[line]
        containing = [i for i, ps in enumerate(planes, 1) if line <= ps]
        assert len(containing) == 31
        assert containing == x['row_variables'][index]
        allowed = [i for i in containing if i not in forbidden]
        meets_c = bool(line & fixed_sets[2])
        assert len(allowed) == (22 if meets_c else 25)
        cross.append({'p': p, 'q': q, 'line_index': index,
                      'meets_third_fixed_block': meets_c, 'remaining_variables': allowed})
        binaries.extend(tuple(sorted((-a, -b))) for a, b in combinations(allowed, 2))
assert cross == c['cross_line_group']
assert Counter(len(g['remaining_variables']) for g in cross) == {22: 3, 25: 46}
assert [(g['p'], g['q']) for g in cross if g['meets_third_fixed_block']] == [(1, 8), (2, 16), (3, 24)]
occurrences = Counter(v for g in cross for v in g['remaining_variables'])
assert len(occurrences) == 1216 and set(occurrences.values()) == {1}
assert len(set(binaries)) == len(binaries) == 14493
units = [fixed[2]] + [-v for v in sorted(forbidden)]
assert units == c['new_unit_literals']
assert c['new_selected_unit'] == fixed[2]
assert c['binary_amo_clauses'] == 14493 and c['new_cnf_clauses'] == 15124
expected_new = Counter([(v,) for v in units] + binaries)

# Preserve the entire old clause body byte-for-byte; inspect only the tail.
old_header, old_body = old.with_suffix('.cnf').read_bytes().split(b'\n', 1)
new_header, new_body = new.with_suffix('.cnf').read_bytes().split(b'\n', 1)
assert old_header == b'p cnf 35419 165223'
assert new_header == b'p cnf 35419 180347'
assert new_body[:len(old_body)] == old_body
appended = []
for row in new_body[len(old_body):].decode().splitlines():
    values = list(map(int, row.split()))
    assert values[-1] == 0 and len(values) in (2, 3)
    assert all(0 < abs(v) <= 11811 for v in values[:-1])
    appended.append(tuple(sorted(values[:-1])))
assert len(appended) == 15124 and Counter(appended) == expected_new
assert new.with_suffix('.xor.json').read_bytes() == old.with_suffix('.xor.json').read_bytes()
assert e['variables'] == 35419 and e['cnf_clauses'] == 180347
assert e['native_xor_rows'] == 2667 and e['remaining_unfixed_plane_variables'] == 11178
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
if sys.platform != 'darwin':
    peak *= 1024
assert peak < 300_000_000
report = {
    'status': 'PASS: lossless third-block normalization followed by logically redundant packing cuts',
    'mathematical_scope': 'All binary q-Fano designs up to coordinates. The third true unit preserves existence; the subsequent clauses preserve all models with the three blocks fixed.',
    'independent_hand_review': 'A separate reviewer confirmed the third-block normalization, 630 exclusions and 49 crossline counts.',
    'imports_cut_encoder_or_geometry_module': False,
    'old_cnf_body_unchanged_byte_for_byte': True,
    'old_counter_recomputed': False,
    'xor_file_unchanged_byte_for_byte': True,
    'fixed_block_variables': fixed,
    'forbidden_per_block': [210, 210, 210],
    'forbidden_groups_pairwise_disjoint': True,
    'all_630_forbidden_reasons_checked_from_point_intersections': True,
    'all_49_crossline_rows_reconstructed_by_plane_point_containment': True,
    'crossline_survivor_histogram': {'22': 3, '25': 46},
    'crossline_groups_pairwise_disjoint': True,
    'distinct_crossline_surviving_variables': 1216,
    'new_positive_units': 1,
    'new_negative_units': 630,
    'new_binary_amo_clauses': 14493,
    'all_15124_appended_clauses_exactly_match': True,
    'final_variables': 35419, 'final_cnf_clauses': 180347, 'native_xor_rows': 2667,
    'source_sha256': digest(work / 'global_cover_cut.py'),
    'artifact_sha256': {s: digest(new.with_suffix(s)) for s in
                       ('.cnf', '.xor.json', '.cut.json', '.encoding.json')},
    'old_input_sha256': e['old_input_sha256'],
    'prior_model_review_sha256': digest(work / 'data/global-cover-review.json'),
    'checker_source_sha256': digest(Path(__file__)),
    'cpu_seconds': process_time() - started,
    'peak_rss_bytes': peak,
    'solver_run': False, 'complete_design_found': False,
}
output = Path(sys.argv[1]) if len(sys.argv) > 1 else work / 'data/global-cover-cut-review.json'
assert not output.exists()
output.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
```
