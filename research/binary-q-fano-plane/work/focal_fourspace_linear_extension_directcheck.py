"""One independent readback of saved F16-extension certificates; no search."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time


BASE = Path('/Users/Reiko/Project/Research/Topic/binary-q-fano-plane/research/binary-q-fano-plane/work')
CERTIFICATE = BASE / 'data/focal-fourspace-linear-extension.json'
CANONICAL = BASE / 'data/focal-fourspace-completion-catalog.json'
FROZEN_SOURCE = BASE / 'focal_fourspace_linear_extension.py'
OUTPUT = Path('/private/tmp/focal_fourspace_linear_extension_directcheck.json')
SUMMARY_OUTPUT = BASE / 'data/focal-fourspace-linear-extension-directcheck.json'


def rss():
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return value if sys.platform == 'darwin' else 1024 * value


def stop(signum, frame):
    raise TimeoutError('independent verification CPU deadline')


def span_and_lines(basis):
    assert len(basis) == 3 and all(0 < v < 128 for v in basis)
    a, b, c = basis
    nonzero = (a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c)
    assert len(set(nonzero)) == 7 and 0 not in nonzero
    pairs = ((a, b), (a, c), (b, c), (a, b ^ c),
             (b, a ^ c), (c, a ^ b), (a ^ b, a ^ c))
    lines = frozenset(tuple(sorted((u, v, u ^ v))) for u, v in pairs)
    assert len(lines) == 7
    return frozenset(nonzero), lines


def bitmask(values):
    answer = 0
    for value in values:
        answer |= 1 << value
    return answer


def verify():
    certificate_bytes = CERTIFICATE.read_bytes()
    canonical_bytes = CANONICAL.read_bytes()
    assert rss() < 100_000_000
    data = json.loads(certificate_bytes)
    original = json.loads(canonical_bytes)
    assert rss() < 100_000_000
    assert data['all_six_plane_models_complete']
    assert data['all_6144_eligible_proposals_examined']
    assert data['input']['sha256'] == sha256(canonical_bytes).hexdigest()
    assert data['source_sha256'] == sha256(FROZEN_SOURCE.read_bytes()).hexdigest()
    packing = data['packing']['block_bases']
    assert len(packing) == 173
    assert packing[:45] == [b['construction_basis'] for b in original['witness']['blocks']]
    geometries = [span_and_lines(b) for b in packing]
    assert len({ps for ps, unused in geometries}) == 173
    assert Counter(p for ps, unused in geometries[:45] for p in ps) == Counter({p: 5 for p in range(1, 64)})
    assert all(not any(p < 16 for p in ps) for ps, unused in geometries[45:])
    owners = {}
    for i, (ps, block_lines) in enumerate(geometries):
        for line in block_lines:
            assert line not in owners
            owners[line] = i
    assert len(owners) == data['packing']['covered_line_count'] == 1211
    packing_masks = [bitmask(ps) for ps, unused in geometries]
    lines = [tuple(v) for v in data['line_catalog_dimension_seven']]
    assert len(lines) == len(set(lines)) == 2667
    for line in lines:
        assert len(line) == 3 and 0 < line[0] < line[1] < line[2] < 128
        assert line[0] ^ line[1] ^ line[2] == 0
    assert data['packing_owner_by_2667_lines'] == [owners.get(line) for line in lines]
    h_ids = [i for i, line in enumerate(lines) if line[-1] < 64]
    assert len(h_ids) == 651 and h_ids == data['line_ids_in_original_H']
    assert data['original_45_owner_by_651_lines'] == [owners.get(lines[i]) if owners.get(lines[i], 173) < 45 else None for i in h_ids]
    line_masks = [bitmask(line) for line in lines]
    rows = data['graph_rows']
    assert len(rows) == 768
    planes = data['quotient_planes']
    assert len(planes) == 6
    plane_keys = set()
    for plane in planes:
        t, second = plane['quotient_basis']
        assert 1 <= t <= 3 and 4 <= second <= 7
        plane_keys.add(frozenset((t, second, t ^ second)))
    assert len(plane_keys) == 6
    row_line_ids = [row['line_id'] for row in rows]
    assert len(set(row_line_ids)) == 768
    assert set(row_line_ids) == {i for i, line in enumerate(lines) if line[0] >= 16 and line not in owners}
    assert Counter(row['plane_id'] for row in rows) == Counter({m: 128 for m in range(6)})
    legal = data['legal_type1_candidates']
    assert len(legal) == data['legal_type1_candidate_count'] == 184
    legal_masks, legal_line_sets, cut_to_candidates = [], [], {}
    for cid, candidate in enumerate(legal):
        ps, candidate_lines = span_and_lines(candidate['basis'])
        assert {p for p in ps if p < 16} == {candidate['J_point']}
        assert not (candidate_lines & owners.keys())
        assert len(candidate['all_line_ids']) == 7
        assert {lines[i] for i in candidate['all_line_ids']} == candidate_lines
        cut_id = candidate['internal_cut_line_id']
        assert {p for p in ps if p < 64} == set(lines[cut_id])
        graph_lines = {line for line in candidate_lines if line[0] >= 16}
        assert len(graph_lines) == 4
        assert {lines[rows[r]['line_id']] for r in candidate['graph_row_ids']} == graph_lines
        assert len(candidate['graph_row_ids']) == 4
        assert all(rows[r]['plane_id'] == candidate['plane_id'] for r in candidate['graph_row_ids'])
        legal_masks.append(bitmask(ps))
        legal_line_sets.append(candidate_lines)
        cut_to_candidates.setdefault(cut_id, []).append(cid)
    assert len(set(legal_masks)) == 184
    assert [sum(c['plane_id'] == m for c in legal) for m in range(6)] == [24, 48, 32, 32, 28, 20]
    associated_rows = [set() for candidate in legal]
    old_count = eligible_count = rejected_count = accepted_count = 0
    first_zero = None
    actual_zero_rows = []
    for rid, row in enumerate(rows):
        if rid % 64 == 0:
            assert rss() < 100_000_000
        row_line = lines[row['line_id']]
        t, second = planes[row['plane_id']]['quotient_basis']
        y, z = row['map_pair']
        assert 0 <= y < 16 and 0 <= z < 16
        u, v = (t << 4) | y, (second << 4) | z
        assert row_line == tuple(sorted((u, v, u ^ v)))
        old = row['old_section_rejections']
        proposals = row['eligible_proposals']
        assert len(old) == 7 and len(proposals) == 8
        assert sorted(item['J_point'] for item in old + proposals) == list(range(1, 16))
        row_legal = []
        chain = []
        for is_old, records in ((True, old), (False, proposals)):
            for record in records:
                p = record['J_point']
                candidate_points = (p, *row_line, *(p ^ x for x in row_line))
                assert len(set(candidate_points)) == 7
                candidate_mask = bitmask(candidate_points)
                internal_cut = tuple(sorted(x for x in candidate_points if x < 64))
                assert len(internal_cut) == 3
                if is_old:
                    old_count += 1
                else:
                    eligible_count += 1
                    assert internal_cut not in owners
                if not is_old and record['legal']:
                    cid = record['candidate_id']
                    assert candidate_mask == legal_masks[cid]
                    assert row_line in legal_line_sets[cid]
                    assert legal[cid]['J_point'] == p
                    assert rid in legal[cid]['graph_row_ids']
                    row_legal.append(cid)
                    associated_rows[cid].add(rid)
                    accepted_count += 1
                    continue
                lid = record['conflict_line_id']
                owner = record['packing_block_id']
                assert 0 <= owner < 45 if is_old else 45 <= owner < 173
                assert owners[lines[lid]] == owner
                if is_old:
                    assert lines[lid] == internal_cut
                assert line_masks[lid] & candidate_mask == line_masks[lid]
                assert line_masks[lid] & packing_masks[owner] == line_masks[lid]
                if not is_old:
                    rejected_count += 1
                chain.append({'J_point': p, 'conflict_line': lines[lid],
                              'packing_block_id': owner, 'packing_basis': packing[owner],
                              'source': 'original_45' if is_old else 'fixed_graph'})
        assert row_legal == row['legal_type1_candidate_ids']
        if not row_legal:
            assert len(chain) == 15
            actual_zero_rows.append(rid)
            if first_zero is None:
                first_zero = {'row_id': rid, 'plane_id': row['plane_id'],
                              'map_pair': row['map_pair'], 'line': row_line,
                              'rejections': sorted(chain, key=lambda item: item['J_point'])}
    assert old_count == data['old_section_rejected_association_count'] == 5376
    assert eligible_count == data['eligible_proposal_count'] == 6144
    assert accepted_count == data['accepted_association_count'] == 4 * len(legal)
    assert rejected_count == data['graph_rejected_association_count']
    assert accepted_count + rejected_count == eligible_count
    assert all(found == set(candidate['graph_row_ids']) for found, candidate in zip(associated_rows, legal))
    assert actual_zero_rows == data['zero_graph_row_ids']
    assert actual_zero_rows
    assert {r['row_id'] for r in data['zero_graph_row_witnesses']} == set(actual_zero_rows)
    for record in data['zero_graph_row_witnesses']:
        assert record['line_id'] == rows[record['row_id']]['line_id']
        assert record['all_fifteen_rejections_are_in_graph_row_record']
    cut_records = data['internal_type1_cuts']
    expected_cut_ids = {i for i in h_ids if lines[i] not in owners and sum(p < 16 for p in lines[i]) == 1}
    assert len(cut_records) == len(expected_cut_ids) == 192
    assert {item['line_id'] for item in cut_records} == expected_cut_ids
    for record in cut_records:
        assert record['legal_type1_candidate_ids'] == cut_to_candidates.get(record['line_id'], [])
    zero_cuts = [r['line_id'] for r in cut_records if not r['legal_type1_candidate_ids']]
    assert zero_cuts == data['zero_internal_type1_cut_line_ids']
    assert zero_cuts
    degrees = data['graph_point_degrees']
    assert len(degrees) == len({(r['quotient_point'], r['J_coordinate']) for r in degrees}) == 112
    for record in degrees:
        assert 1 <= record['quotient_point'] <= 7
        assert 0 <= record['J_coordinate'] <= 15
        x = (record['quotient_point'] << 4) | record['J_coordinate']
        ids = [i for i in range(45, 173) if x in geometries[i][0]]
        assert record['original_vector'] == x
        assert record['degree'] == len(ids) and record['graph_block_ids'] == ids
        assert len(ids) in (6, 8, 10, 12, 14)
    assert data['graph_point_degree_obstructions'] == []
    assert {record['original_vector'] for record in degrees} == set(range(16, 128))
    return {'status': 'PASS_SAVED_CERTIFICATE_DIRECT_READBACK',
            'certificate_sha256': sha256(certificate_bytes).hexdigest(),
            'canonical_input_sha256': sha256(canonical_bytes).hexdigest(),
            'frozen_source_sha256': data['source_sha256'],
            'packing_blocks': 173, 'distinct_covered_lines': 1211,
            'head_45_bases_equal_canonical_input': True,
            'verified_graph_rows': len(rows), 'verified_old_rejections': old_count,
            'verified_eligible_records': eligible_count, 'verified_graph_rejections': rejected_count,
            'verified_legal_candidates': len(legal), 'verified_legal_associations': accepted_count,
            'verified_zero_graph_rows': len(actual_zero_rows),
            'verified_internal_cut_records': len(cut_records), 'zero_internal_cuts': len(zero_cuts),
            'verified_graph_point_records': len(degrees), 'first_zero_graph_row': first_zero,
            'original_generator_imported_or_executed': False,
            'candidate_catalog_regenerated': False}


def main():
    assert not OUTPUT.exists(), 'independent readback output already exists'
    assert not SUMMARY_OUTPUT.exists(), 'independent summary already exists'
    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.80 - process_time()))
    code = 0
    try:
        report = verify()
    except Exception as error:
        report = {'status': 'DIRECT_READBACK_NOT_VERIFIED', 'error': repr(error)}
        code = 2
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    report['verifier_sha256'] = sha256(Path(__file__).read_bytes()).hexdigest()
    report['cpu_seconds_before_write'] = process_time()
    report['peak_rss_before_write_bytes'] = rss()
    if report['peak_rss_before_write_bytes'] >= 100_000_000:
        report['status'] = 'DIRECT_READBACK_RESOURCE_LIMIT'
        code = 2
    with OUTPUT.open('x') as handle:
        json.dump(report, handle, indent=2)
        handle.write('\n')
    summary = dict(report)
    summary['cpu_seconds_after_write'] = process_time()
    summary['peak_rss_after_write_bytes'] = rss()
    summary['within_budget'] = summary['cpu_seconds_after_write'] < 1 and summary['peak_rss_after_write_bytes'] < 100_000_000
    if not summary['within_budget']:
        code = 2
    serialized_summary = json.dumps(summary, indent=2)
    with SUMMARY_OUTPUT.open('x') as handle:
        handle.write(serialized_summary)
        handle.write('\n')
    print(serialized_summary)
    return code


if __name__ == '__main__':
    raise SystemExit(main())
