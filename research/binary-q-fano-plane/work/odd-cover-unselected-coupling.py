"""One bounded compatibility search among seven fixed 32-variant families.

The frozen eta=0 neighbors, fourteen-line prototype and seed lift are inputs.
V uses B in bits 0..2, F8 in bits 3..5, and h in bit 6; P0=4. The Singer
map has basis images (3,4,1,16,32,24,64). A shear fixes B and U and adds
f(x+e*h)=A*T^{-1}*x+e*t to B, with A alternating and t arbitrary.

Every one of the 64 shears is enumerated for each Singer translate of the
seed, then whole fourteen-block sets are deduplicated. Compatibility means
no shared original seven-dimensional line outside B. No external solver is
used. Fixing the first group to its identity variant is lossless within
these families: apply the same inverse shear globally to any selection.
"""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time


WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
PREFIX = DATA / "odd-cover-unselected-coupling"
OUTPUT = PREFIX.with_suffix(".json")
CLAIM = PREFIX.with_suffix(".started.json")
INPUTS = {
    DATA / "odd-cover-unselected-35.json": "7d8663220d9e33afb3d8c7ddc6ba891cfd93d58c835059267d8551086cd51d5e",
    WORK / "odd-cover-unselected-lift.py": "20c76f9fda9d2c068e1f1cc1fd750a965feebff9dd01f78f34984eaec3ff985f",
    DATA / "odd-cover-unselected-lift.json": "3bfc4c4d30508c57fde481f7536d575fa485418e625987aa8ecb79d71768635c",
    WORK / "odd-cover-unselected.py": "e9d6920b853a31805fd93f9721ea66fe0187ab6fff23e4434e8f107724292893",
}
SINGER_BASIS_IMAGES = (3, 4, 1, 16, 32, 24, 64)
EXPECTED_P = (4, 1, 3, 7, 6, 5, 2)
MEMORY_STOP = 150_000_000
EARLY_CPU_STOP = 0.70
# Coordinate triples of the seven two-spaces in a three-dimensional block.
FANO_LINES = ((1, 2, 3), (1, 4, 5), (2, 4, 6), (3, 4, 7),
              (1, 6, 7), (2, 5, 7), (3, 5, 6))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def linear_image(value, images):
    result = 0
    while value:
        bit = value & -value
        result ^= images[bit.bit_length() - 1]
        value ^= bit
    return result


def coordinates(basis):
    a, b, c = basis
    return (0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)


def block_key(basis):
    values = coordinates(basis)
    assert len(set(values)) == 8
    return tuple(sorted(values[1:]))


def line_codes(basis):
    values = coordinates(basis)
    codes = []
    for row in FANO_LINES:
        x, y, z = sorted(values[k] for k in row)
        assert x ^ y == z
        codes.append((x << 7) | y)
    return codes


def peak_rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def validate_original_blocks(bases):
    """Rebuild original spans and all original lines without the search encoding."""
    spans = []
    point_counts = Counter()
    line_counts = Counter()
    for basis in bases:
        assert len(basis) == 3 and all(type(v) is int and 0 < v < 128 for v in basis)
        span = {0}
        for vector in basis:
            span |= {point ^ vector for point in tuple(span)}
        assert len(span) == 8
        frozen = frozenset(span)
        spans.append(frozen)
        nonzero = sorted(span - {0})
        point_counts.update(nonzero)
        lines = {tuple(sorted((a, b, a ^ b))) for a, b in combinations(nonzero, 2)}
        assert len(lines) == 7
        line_counts.update(lines)
    assert len(spans) == len(set(spans)) == 119
    B = frozenset(range(8))
    assert B not in spans
    assert Counter(len(span & B) for span in spans) == {4: 21, 2: 98}
    B_lines = {tuple(sorted((a, b, a ^ b))) for a, b in combinations(range(1, 8), 2)}
    assert len(B_lines) == 7 and all(line_counts[line] == 3 for line in B_lines)
    outside = {line: n for line, n in line_counts.items() if line not in B_lines}
    assert len(outside) == 812 and set(outside.values()) == {1}
    assert len(line_counts) == 819 and sum(line_counts.values()) == 833
    assert all(point_counts[p] == 23 for p in range(1, 8))
    assert Counter(point_counts[p] for p in range(8, 128)) == {5: 84, 7: 36}
    return {"valid": True, "ambient_dimension": 7, "distinct_blocks": 119,
            "B_not_selected": True, "B_intersection_dimension_histogram": {"2": 21, "1": 98},
            "all_833_original_line_incidences_checked": True,
            "B_line_count": 7, "B_line_multiplicity": 3,
            "outside_B_line_count": 812, "outside_B_line_multiplicity": 1,
            "B_point_degree": 23,
            "outside_B_point_degree_histogram": {"5": 84, "7": 36},
            "scope": "119-block partial configuration only; 264 disjoint blocks remain unconstructed."}


class BudgetStop(Exception):
    pass


def main():
    if OUTPUT.exists() or CLAIM.exists():
        raise FileExistsError("This fixed finite-family attempt has already been started")
    started = process_time()
    source_hash = digest(Path(__file__))
    claim = {"created_utc": datetime.now(timezone.utc).isoformat(),
             "source_sha256": source_hash, "input_sha256": {str(p): h for p, h in INPUTS.items()},
             "maximum_attempts": 1, "cpu_budget_seconds": 1,
             "early_cpu_stop_seconds": EARLY_CPU_STOP, "memory_budget_bytes": MEMORY_STOP,
             "scope": "Exactly seven shear orbits of the frozen eta=0, prototype and seed lift"}
    with CLAIM.open("x") as stream:
        stream.write(json.dumps(claim, indent=2, sort_keys=True) + "\n")
    resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
    report = {**claim, "outcome": "UNKNOWN", "decision_complete": False,
              "variant_enumeration_complete": False, "compatibility_graph_complete": False,
              "exhaustive_search_complete": False, "native_solver_invocations": 0,
              "singer_basis_images": SINGER_BASIS_IMAGES,
              "shear_parameterization": "parameter=c01+2*c02+4*c12+8*t; f|F=A*T^-1, f(h)=t",
              "line_code": "For sorted nonzero points x<y<z, code=(x<<7)|y; z=x XOR y",
              "variant_groups": [], "compatibility_graph": []}
    nodes = 0
    current_choice = {}
    phase = "input"

    def check_budget():
        if process_time() - started >= EARLY_CPU_STOP:
            raise BudgetStop("cpu_budget")
        if peak_rss() >= MEMORY_STOP:
            raise BudgetStop("memory_budget")

    def interrupted(*_):
        raise BudgetStop("cpu_timer")

    old_handler = signal.signal(signal.SIGPROF, interrupted)
    signal.setitimer(signal.ITIMER_PROF, EARLY_CPU_STOP)
    try:
        for path, expected in INPUTS.items():
            assert digest(path) == expected
        certificate = json.loads((DATA / "odd-cover-unselected-35.json").read_text())
        neighbor_bases = [row["basis"] for row in certificate["blocks"][:21]]
        seed_bases = [row["basis"] for row in certificate["blocks"][21:]]
        assert len(neighbor_bases) == 21 and len(seed_bases) == 14
        neighbor_keys = {block_key(b) for b in neighbor_bases}
        B_codes = set(line_codes((1, 2, 4)))
        neighbor_outside_codes = {c for b in neighbor_bases for c in line_codes(b)} - B_codes
        assert len(neighbor_keys) == 21 and len(neighbor_outside_codes) == 126
        neighbor_mask = sum(1 << code for code in neighbor_outside_codes)
        singer = [linear_image(v, SINGER_BASIS_IMAGES) for v in range(128)]
        powers = [list(range(128))]
        for _ in range(7):
            powers.append([singer[v] for v in powers[-1]])
        assert powers[7] == list(range(128))
        assert tuple(powers[i][4] for i in range(7)) == EXPECTED_P
        assert {block_key([singer[v] for v in b]) for b in neighbor_bases} == neighbor_keys

        phase = "shear_enumeration"
        shears = []
        for parameter in range(64):
            c01, c02, c12 = parameter & 1, (parameter >> 1) & 1, (parameter >> 2) & 1
            t = parameter >> 3
            A_columns = (2 * c01 + 4 * c02, c01 + 4 * c12, c02 + 2 * c12)
            R_columns = (A_columns[0] ^ A_columns[2], A_columns[0], A_columns[1])
            f_values = [linear_image(u & 7, R_columns) ^ (t if u & 8 else 0) for u in range(16)]
            table = [v ^ f_values[v >> 3] for v in range(128)]
            assert all(table[table[v]] == v for v in range(128))
            assert {block_key([table[v] for v in b]) for b in neighbor_bases} == neighbor_keys
            shears.append(table)
            check_budget()
        assert len({tuple(table) for table in shears}) == 64
        report["shear_basis_images"] = [[table[1 << i] for i in range(7)] for table in shears]

        phase = "variant_enumeration"
        masks = []
        for group in range(7):
            P = EXPECTED_P[group]
            baseline = [[powers[group][v] for v in b] for b in seed_bases]
            variants = []
            group_masks = []
            group_record = {"P": P, "singer_power": group, "variants": variants, "complete": False}
            report["variant_groups"].append(group_record)
            seen = {}
            for parameter, table in enumerate(shears):
                pairs = sorted((block_key(b := [table[v] for v in basis]), b) for basis in baseline)
                key = tuple(points for points, _ in pairs)
                if key in seen:
                    variants[seen[key]]["shear_parameters"].append(parameter)
                    continue
                assert len(set(key)) == 14 and all(set(points) & set(range(1, 8)) == {P} for points in key)
                bases = [b for _, b in pairs]
                codes = [code for basis in bases for code in line_codes(basis)]
                assert len(codes) == len(set(codes)) == 98 and not B_codes.intersection(codes)
                line_mask = sum(1 << code for code in codes)
                assert line_mask & neighbor_mask == 0
                index = len(variants)
                seen[key] = index
                variants.append({"variant_index": index, "shear_parameters": [parameter],
                                 "block_bases": bases, "outside_line_codes": sorted(codes)})
                group_masks.append(line_mask)
                check_budget()
            assert len(variants) == 32 and all(len(v["shear_parameters"]) == 2 for v in variants)
            assert 0 in variants[0]["shear_parameters"]
            group_record["complete"] = True
            masks.append(group_masks)
        report["variant_enumeration_complete"] = True
        report["variant_count_by_group"] = list(map(len, masks))

        phase = "compatibility_graph"
        compatibility = [[None for _ in range(7)] for _ in range(7)]
        for left in range(7):
            for right in range(left + 1, 7):
                rows = []
                reverse = [0] * 32
                record = {"left_group": left, "right_group": right,
                          "right_variant_bitmask_by_left_variant": rows, "complete": False}
                report["compatibility_graph"].append(record)
                for i, a in enumerate(masks[left]):
                    row = 0
                    for j, b in enumerate(masks[right]):
                        if a & b == 0:
                            row |= 1 << j
                            reverse[j] |= 1 << i
                    rows.append(row)
                    check_budget()
                record["compatible_pair_count"] = sum(row.bit_count() for row in rows)
                record["complete"] = True
                compatibility[left][right] = rows
                compatibility[right][left] = reverse
        report["compatibility_graph_complete"] = True
        report["compatible_pair_count"] = sum(row["compatible_pair_count"] for row in report["compatibility_graph"])

        phase = "compatibility_search"
        report["normalization"] = {"fixed_group": 0, "fixed_variant": 0,
                                   "reason": "A common inverse shear sends any chosen first-group variant to the seed and preserves every family and conflict relation."}
        current_choice[0] = 0
        domains = {group: compatibility[0][group][0] for group in range(1, 7)}

        def search(available):
            nonlocal nodes
            nodes += 1
            check_budget()
            if not available:
                return dict(current_choice)
            group = min(available, key=lambda p: (available[p].bit_count(), p))
            options = available[group]
            if not options:
                return None
            while options:
                bit = options & -options
                variant = bit.bit_length() - 1
                options ^= bit
                next_domains = {other: domain & compatibility[group][other][variant]
                                for other, domain in available.items() if other != group}
                if any(not domain for domain in next_domains.values()):
                    continue
                current_choice[group] = variant
                answer = search(next_domains)
                del current_choice[group]
                if answer is not None:
                    return answer
            return None

        answer = search(domains)
        if answer is None:
            report.update(outcome="UNSAT only for the seven fixed shear-orbit families",
                          decision_complete=True, exhaustive_search_complete=True,
                          stop_reason="entire_normalized_compatibility_search_exhausted")
        else:
            phase = "original_119_block_validation"
            signal.setitimer(signal.ITIMER_PROF, 0)
            selected = [answer[group] for group in range(7)]
            all_bases = [list(b) for b in neighbor_bases]
            for group, variant in enumerate(selected):
                all_bases.extend(report["variant_groups"][group]["variants"][variant]["block_bases"])
            validation = validate_original_blocks(all_bases)
            report.update(outcome="SAT: explicit 119-block partial configuration verified",
                          decision_complete=True, exhaustive_search_complete=False,
                          stop_reason="verified_119_block_witness_found",
                          selected_variant_by_group=selected, blocks=all_bases,
                          validation=validation)
    except BudgetStop as error:
        report.update(outcome="UNKNOWN bounded fixed-family coupling",
                      stop_reason=str(error), decision_complete=False,
                      exhaustive_search_complete=False,
                      unfinished_chosen_variant_prefix=dict(current_choice))
    except BaseException as error:
        report.update(outcome="INCOMPLETE after an exception", exception=repr(error),
                      decision_complete=False, exhaustive_search_complete=False,
                      unfinished_chosen_variant_prefix=dict(current_choice))
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
        report.update(last_phase=phase, search_nodes=nodes,
                      cpu_seconds_before_report_write=process_time() - started,
                      peak_rss_bytes=peak_rss(), claim_sha256=digest(CLAIM))
        OUTPUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({k: report[k] for k in
                          ("outcome", "decision_complete", "variant_enumeration_complete",
                           "compatibility_graph_complete", "exhaustive_search_complete",
                           "search_nodes", "cpu_seconds_before_report_write", "peak_rss_bytes")}, indent=2))


if __name__ == "__main__":
    main()
