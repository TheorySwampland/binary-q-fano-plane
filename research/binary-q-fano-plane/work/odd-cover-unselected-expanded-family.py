"""Prepare one bounded two-prototype compatibility diagnostic; Root alone runs it.

No research module is imported and no solver is called. Original seven-space
lines define all 21 full 64-by-64 tables before the planned algebra is tested.
Failure of a declared subtype count or affine identity ends the reduction
with its original-table witness. Each prototype branch has its own normal
masks and elimination. All 128 linear branches precede the enumeration gate.
"""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time


WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
PREFIX = DATA / "odd-cover-unselected-expanded-family"
OUTPUT = PREFIX.with_suffix(".json")
CLAIM = PREFIX.with_suffix(".started.json")
OLD_COUPLING = DATA / "odd-cover-unselected-coupling.json"
OLD_ALGEBRA = DATA / "odd-cover-unselected-family-algebra.json"
OLD_35 = DATA / "odd-cover-unselected-35.json"
OLD_QUOTIENT = DATA / "odd-cover-unselected-lift.json"
OLD_REVIEW = DATA / "odd-cover-unselected-family-algebra-result-review.json"
INPUTS = {
    OLD_COUPLING: "22a64922616f307a795deaaacc5ee140eab8752f6d5c9c09e0a5cfc57e6afe4c",
    OLD_ALGEBRA: "ed9a528298697d906f98b90b7eb5e3fdda71a7342108d35e5e233afd7def85d7",
    OLD_35: "7d8663220d9e33afb3d8c7ddc6ba891cfd93d58c835059267d8551086cd51d5e",
    OLD_QUOTIENT: "3bfc4c4d30508c57fde481f7536d575fa485418e625987aa8ecb79d71768635c",
    OLD_REVIEW: "4b89e44103c699f864526dc717567e8342df78f30224f2f9b7ff532f6981aeed",
    WORK / "odd-cover-unselected-coupling.py": "b8b4f6e976dc9b2b4ada59e5e6e506fea4de21248ab4c140a7e68b79d880ae08",
    WORK / "odd-cover-unselected-family-algebra.py": "ded5ac8febe1a5fb47971adf3cea4c3b1ff3ae5c652e0ca95b2c64b1ed84454c",
    WORK / "odd-cover-unselected-family.md": "80b3f27c3d78c0b0327e0ac9d1172030f35cc00b5fcfedc387e19cbb18d952c1",
    WORK / "odd-cover-unselected-lift.py": "20c76f9fda9d2c068e1f1cc1fd750a965feebff9dd01f78f34984eaec3ff985f",
    WORK / "odd-cover-unselected.py": "e9d6920b853a31805fd93f9721ea66fe0187ab6fff23e4434e8f107724292893",
}
SINGER_BASIS_IMAGES = (3, 4, 1, 16, 32, 24, 64)
POINT_LABELS = (4, 1, 3, 7, 6, 5, 2)
M_COLUMNS = (6, 1, 2)
S_COLUMNS = (3, 4, 1)
TRADE = {(4, 26, 30): (4, 25, 29),
         (14, 23, 25): (14, 20, 26),
         (9, 20, 29): (9, 23, 30)}
FANO_LINES = ((1, 2, 3), (1, 4, 5), (2, 4, 6), (3, 4, 7),
              (1, 6, 7), (2, 5, 7), (3, 5, 6))
CPU_BUDGET = 2.0
EARLY_CPU_STOP = 1.40
MEMORY_STOP = 150_000_000
MAX_BRANCH_DIMENSION = 14
MAX_TOTAL_CANDIDATES = 65_536
LOW32 = (1 << 32) - 1


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def parity(value):
    return value.bit_count() & 1


def linear(value, columns):
    image = 0
    while value:
        bit = value & -value
        image ^= columns[bit.bit_length() - 1]
        value ^= bit
    return image


def section(value):
    return (value & 3) | ((value >> 2) << 3)


def quotient(value):
    return (value & 3) | ((value >> 3) << 2)


def coordinates(basis):
    require(len(basis) == 3 and all(type(v) is int and 0 < v < 128 for v in basis), "block basis")
    a, b, c = basis
    values = (0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)
    require(len(set(values)) == 8, "dependent block basis")
    return values


def block_key(basis):
    return tuple(sorted(coordinates(basis)[1:]))


def line_codes(basis):
    values = coordinates(basis)
    codes = []
    for line in FANO_LINES:
        x, y, z = sorted(values[k] for k in line)
        require(x ^ y == z, "original line closure")
        codes.append((x << 7) | y)
    require(len(set(codes)) == 7, "original block has seven different lines")
    return codes


def word(values, width):
    return sum(value << (width * group) for group, value in enumerate(values))


def unpack(value, width):
    mask = (1 << width) - 1
    return tuple((value >> (width * group)) & mask for group in range(7))


def tuple_record(values):
    return {"tuple_word_42bit": word(values, 6), "variants_6bit": values,
            "prototype_bits": [value >> 5 for value in values],
            "shear_indices_5bit": [value & 31 for value in values]}


def peak_rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def elimination(equations, variables):
    """Process every row; save highest pivots and exact original-row provenance."""
    pivots = {}
    contradiction = None
    for index, (mask, rhs) in enumerate(equations):
        require(0 <= mask < (1 << variables) and rhs in (0, 1), "linear row format")
        provenance = 1 << index
        while mask:
            pivot = mask.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = (mask, rhs, provenance)
                break
            old_mask, old_rhs, old_provenance = pivots[pivot]
            mask ^= old_mask
            rhs ^= old_rhs
            provenance ^= old_provenance
        else:
            if rhs and contradiction is None:
                contradiction = provenance
    certificates = list(pivots.values())
    if contradiction is not None:
        certificates.append((0, 1, contradiction))
    for mask, rhs, provenance in certificates:
        recovered_mask = recovered_rhs = 0
        for index, (old_mask, old_rhs) in enumerate(equations):
            if provenance & (1 << index):
                recovered_mask ^= old_mask
                recovered_rhs ^= old_rhs
        require((recovered_mask, recovered_rhs) == (mask, rhs), "linear provenance identity")
    for mask, rhs in equations:
        while mask:
            pivot = mask.bit_length() - 1
            require(pivot in pivots, "input row outside echelon span")
            mask ^= pivots[pivot][0]
            rhs ^= pivots[pivot][1]
        require(contradiction is not None or rhs == 0, "unrecorded affine inconsistency")
    return pivots, contradiction


def affine_solution(pivots, variables):
    free = [bit for bit in range(variables) if bit not in pivots]

    def extend(value, homogeneous):
        for pivot, (mask, rhs, _) in sorted(pivots.items()):
            if parity(mask & value) != (0 if homogeneous else rhs):
                value ^= 1 << pivot
        return value

    particular = extend(0, False)
    kernel = [extend(1 << bit, True) for bit in free]
    require(all(parity(mask & particular) == rhs for mask, rhs, _ in pivots.values()), "echelon particular")
    require(all(not parity(mask & vector) for mask, _, _ in pivots.values() for vector in kernel), "echelon kernel")
    require([tuple((vector >> bit) & 1 for bit in free) for vector in kernel]
            == [tuple(int(i == j) for j in range(len(free))) for i in range(len(free))], "independent free-coordinate kernel")
    return particular, kernel, free


class BudgetStop(Exception):
    pass


class ReductionUnavailable(Exception):
    pass


class EnumerationUnavailable(Exception):
    pass


def main():
    if OUTPUT.exists() or CLAIM.exists():
        raise FileExistsError("Preserve the unique expanded-family attempt; no retry")
    claim = {"created_utc": datetime.now(timezone.utc).isoformat(),
             "source_sha256": digest(Path(__file__)),
             "input_sha256": {str(path): expected for path, expected in INPUTS.items()},
             "maximum_attempts": 1, "cpu_budget_seconds": CPU_BUDGET,
             "early_total_process_cpu_stop_seconds": EARLY_CPU_STOP,
             "memory_budget_bytes": MEMORY_STOP,
             "maximum_consistent_branch_dimension": MAX_BRANCH_DIMENSION,
             "maximum_total_affine_candidates": MAX_TOTAL_CANDIDATES,
             "scope": "Exactly the old and declared traded prototypes, seven Singer translates, and all 64 H shears"}
    # Path.open('x') requests O_CREAT|O_EXCL; an existing claim is never reused.
    with CLAIM.open("x") as stream:
        stream.write(json.dumps(claim, indent=2, sort_keys=True) + "\n")
    resource.setrlimit(resource.RLIMIT_CPU, (2, 3))
    report = {**claim, "outcome": "INCOMPLETE", "native_solver_invocations": 0,
              "diagnostic_complete": False, "input_binding_complete": False,
              "prototype_validation_complete": False, "shear_validation_complete": False,
              "variant_enumeration_complete": False, "old_variant_data_match_complete": False,
              "compatibility_graph_complete": False, "old_compatibility_graph_match_complete": False,
              "planned_structure_refuted": False, "algebra_reduction_complete": False,
              "normalized_linear_system_complete": False, "tuple_enumeration_complete": False,
              "enumeration_gate_passed": False, "enumeration_declined_by_declared_cap": False,
              "g_classification_complete": False, "gl_classification_complete": False,
              "variant_groups": [], "compatibility_graph": [], "subtype_diagnostic": [],
              "prototype_branches": [], "affine_candidates": [],
              "compatible_normalized_tuples": [], "g_classes": [],
              "line_code": "Sorted original points x<y<z: (x<<7)|y, with z=x XOR y",
              "normalization": "First shear index is zero; first prototype bit remains free",
              "extension_scope": "No extension SAT or new extendibility conclusion; old excluded class is identified only"}
    phase = "input_binding"
    exit_code = 0

    def check_budget():
        if process_time() >= EARLY_CPU_STOP:
            raise BudgetStop("total_process_cpu_soft_stop")
        if peak_rss() >= MEMORY_STOP:
            raise BudgetStop("memory_budget")

    def interrupted(*_):
        raise BudgetStop("cpu_signal")

    old_prof = signal.signal(signal.SIGPROF, interrupted)
    old_xcpu = signal.signal(signal.SIGXCPU, interrupted)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, EARLY_CPU_STOP - process_time()))
    try:
        for path, expected in INPUTS.items():
            require(digest(path) == expected, "input hash: " + str(path))
            check_budget()
        old = json.loads(OLD_COUPLING.read_text())
        algebra = json.loads(OLD_ALGEBRA.read_text())
        old35 = json.loads(OLD_35.read_text())
        local = json.loads(OLD_QUOTIENT.read_text())
        old_review = json.loads(OLD_REVIEW.read_text())
        require(old_review["verdict"] == "PASS" and old_review["audit_complete"] is True
                and old_review["fixed_family_nonextendible"] is True
                and old_review["input_sha256"][str(OLD_COUPLING)] == INPUTS[OLD_COUPLING]
                and old_review["input_sha256"][str(OLD_ALGEBRA)] == INPUTS[OLD_ALGEBRA], "frozen old-class exclusion review binding")
        report["old_exclusion_review_bound"] = True
        require(old["variant_enumeration_complete"] and old["compatibility_graph_complete"], "incomplete frozen geometry")
        require(algebra["diagnostic_complete"] and algebra["gl_classification_complete"], "incomplete frozen algebra")
        require(len(old["variant_groups"]) == 7 and len(old["compatibility_graph"]) == 21, "frozen geometry dimensions")
        old_graphs = old["compatibility_graph"]
        expected_pairs = [(i, j) for i in range(7) for j in range(i + 1, 7)]
        require([(row["left_group"], row["right_group"]) for row in old_graphs] == expected_pairs, "frozen graph order")
        require(Counter(row["compatible_pair_count"] for row in old_graphs) == {256: 14, 384: 7}, "frozen pair types")
        known_tuple = tuple(old["selected_variant_by_group"])
        require(len(known_tuple) == 7 and known_tuple[0] == 0
                and all(type(v) is int and 0 <= v < 32 for v in known_tuple), "frozen selected tuple")
        require(all(row["right_variant_bitmask_by_left_variant"][known_tuple[row["left_group"]]]
                    & (1 << known_tuple[row["right_group"]]) for row in old_graphs), "frozen seed graph check")
        report["input_binding_complete"] = True

        phase = "prototype_validation"
        neighbors = [row["basis"] for row in old35["blocks"][:21]]
        seed = [row["basis"] for row in old35["blocks"][21:]]
        require(len(neighbors) == 21 and len(seed) == 14, "frozen block counts")
        old_lines = [tuple(row) for row in local["selected_lines"]]
        require([tuple(sorted({quotient(v) for v in coordinates(b)} - {0})) for b in seed] == old_lines,
                "old 35-block quotient binding")
        require(set(TRADE) <= set(old_lines), "declared old trade lines absent")
        new_lines = [TRADE.get(line, line) for line in old_lines]
        traded = [([4, section(new_lines[i][0]), section(new_lines[i][1])]
                   if old_lines[i] in TRADE else list(b)) for i, b in enumerate(seed)]
        require(Counter(v for line in TRADE for v in line)
                == Counter(v for line in TRADE.values() for v in line), "trade does not preserve its nine points")
        for prototype, (lines, bases) in enumerate(((old_lines, seed), (new_lines, traded))):
            require(len(set(lines)) == 14 and all(len(line) == 3 and line[0] ^ line[1] == line[2] for line in lines), "prototype quotient lines")
            require(Counter(v for line in lines for v in line) == Counter(local["remaining_points"])
                    and len(set(local["remaining_points"])) == 42, "prototype does not cover the same 42 points once")
            require([tuple(sorted({quotient(v) for v in coordinates(b)} - {0})) for b in bases] == lines, "new quotient lift")
            counts = Counter(v for row in local["neighbor_lines"] for v in row["points"])
            counts.update(v for line in lines for v in line)
            require(set(counts) == set(range(1, 64)) and all(counts[v] == (3 if v < 4 else 1) for v in counts), "full local 23-line degrees")
        report["prototype"] = {"old_quotient_lines": old_lines, "traded_quotient_lines": new_lines,
                               "trade": [{"old": a, "new": b} for a, b in TRADE.items()],
                               "block_bases": [seed, traded], "same_42_points_once": True,
                               "all_63_quotient_point_degrees_checked": True}
        report["prototype_validation_complete"] = True
        neighbor_keys = {block_key(b) for b in neighbors}
        B_codes = set(line_codes((1, 2, 4)))
        neighbor_counts = Counter(code for basis in neighbors for code in line_codes(basis))
        require(len(neighbor_keys) == 21 and all(neighbor_counts[c] == 3 for c in B_codes), "fixed neighbor B lines")
        neighbor_outside = set(neighbor_counts) - B_codes
        require(len(neighbor_outside) == 126 and all(neighbor_counts[c] == 1 for c in neighbor_outside), "fixed neighbor outside lines")
        neighbor_mask = sum(1 << code for code in neighbor_outside)
        report["fixed_neighbor_bases"] = neighbors
        singer = [linear(v, SINGER_BASIS_IMAGES) for v in range(128)]
        powers = [list(range(128))]
        for _ in range(7):
            powers.append([singer[v] for v in powers[-1]])
        require(powers[7] == list(range(128)), "Singer order")
        require(tuple(powers[i][4] for i in range(7)) == POINT_LABELS, "Singer point labels")
        require({block_key([singer[v] for v in b]) for b in neighbors} == neighbor_keys, "Singer changes fixed neighbors")

        phase = "shear_validation"
        shears = []
        for parameter in range(64):
            c01, c02, c12 = parameter & 1, (parameter >> 1) & 1, (parameter >> 2) & 1
            t = parameter >> 3
            A = (2 * c01 + 4 * c02, c01 + 4 * c12, c02 + 2 * c12)
            R = (A[0] ^ A[2], A[0], A[1])
            f = [linear(u & 7, R) ^ (t if u & 8 else 0) for u in range(16)]
            table = [v ^ f[v >> 3] for v in range(128)]
            require(all(table[table[v]] == v for v in range(128)), "shear involution")
            require({block_key([table[v] for v in b]) for b in neighbors} == neighbor_keys, "shear changes fixed 21 neighbors")
            shears.append(table)
            check_budget()
        require(len({tuple(table) for table in shears}) == 64, "distinct shears")
        conjugation = [linear(q & 7, M_COLUMNS) | (linear(q >> 3, S_COLUMNS) << 3) for q in range(64)]
        for q in range(64):
            require(all(singer[shears[q][v]] == shears[conjugation[q]][singer[v]] for v in range(128)), "Singer conjugation geometry")
            for r in range(64):
                require(all(shears[q][shears[r][1 << bit]] == shears[q ^ r][1 << bit] for bit in range(7)), "shear XOR group law")
            check_budget()
        require(all(conjugation[8 * p] == 8 * POINT_LABELS[(i + 1) % 7] for i, p in enumerate(POINT_LABELS)), "stabilizer transport")
        report.update(shear_validation_complete=True, singer_basis_images=SINGER_BASIS_IMAGES,
                      shear_basis_images=[[table[1 << bit] for bit in range(7)] for table in shears],
                      shear_parameterization="q=c01+2*c02+4*c12+8*t; f|F=A*T^-1; f(h)=t")

        phase = "variant_enumeration"
        masks, keys_by_group, aliases_by_group, reps_by_group = [], [], [], []
        for group, point in enumerate(POINT_LABELS):
            record = {"P": point, "singer_power": group, "variants": [], "complete": False}
            report["variant_groups"].append(record)
            group_masks, group_keys, group_aliases, group_reps = [], [], [], []
            for prototype, original in enumerate((seed, traded)):
                baseline = [[powers[group][v] for v in basis] for basis in original]
                variants, seen, alias_map, reps = [], {}, {}, []
                for parameter, table in enumerate(shears):
                    pairs = sorted((block_key(b := [table[v] for v in basis]), b) for basis in baseline)
                    key = tuple(points for points, _ in pairs)
                    if key in seen:
                        index = seen[key]
                        variants[index]["shear_parameters"].append(parameter)
                        alias_map[parameter] = index
                        check_budget()
                        continue
                    require(len(set(key)) == 14 and all(set(points) & set(range(1, 8)) == {point} for points in key), "local spans or B intersections")
                    bases = [basis for _, basis in pairs]
                    codes = [code for basis in bases for code in line_codes(basis)]
                    require(len(codes) == len(set(codes)) == 98 and not B_codes.intersection(codes), "local original line packing")
                    mask = sum(1 << code for code in codes)
                    require(mask & neighbor_mask == 0, "local family conflicts with fixed neighbors")
                    index = len(variants)
                    seen[key] = index
                    alias_map[parameter] = index
                    reps.append(parameter)
                    variant = {"variant_index": 32 * prototype + index, "prototype_bit": prototype,
                               "shear_index": index, "shear_parameters": [parameter],
                               "block_bases": bases, "outside_line_codes": sorted(codes)}
                    variants.append(variant)
                    record["variants"].append(variant)
                    group_masks.append(mask)
                    group_keys.append(key)
                    check_budget()
                require(len(variants) == 32 and set(alias_map) == set(range(64)) and alias_map[0] == 0, "prototype H quotient size")
                require(all(len(v["shear_parameters"]) == 2
                            and v["shear_parameters"][0] ^ v["shear_parameters"][1] == 8 * point for v in variants), "prototype stabilizer aliases")
                if prototype == 0:
                    old_group = old["variant_groups"][group]
                    require(old_group["P"] == point and old_group["singer_power"] == group and old_group["complete"], "old group label")
                    require([{key: variant[key] for key in ("variant_index", "shear_parameters", "block_bases", "outside_line_codes")}
                             for variant in variants] == old_group["variants"], "original prototype variants differ from frozen data")
                group_aliases.append(alias_map)
                group_reps.append(reps)
            require(len(group_keys) == len(set(group_keys)) == 64, "two prototype H orbits overlap")
            record["complete"] = True
            masks.append(group_masks)
            keys_by_group.append(group_keys)
            aliases_by_group.append(group_aliases)
            reps_by_group.append(group_reps)
        report.update(variant_enumeration_complete=True, old_variant_data_match_complete=True,
                      variant_count_by_group=[64] * 7, prototype_orbits_disjoint=True)

        phase = "compatibility_graph"
        for graph_index, (left, right) in enumerate(expected_pairs):
            rows = []
            graph = {"left_group": left, "right_group": right,
                     "right_variant_bitmask_by_left_variant": rows, "complete": False}
            report["compatibility_graph"].append(graph)
            for a in masks[left]:
                row = 0
                for j, b in enumerate(masks[right]):
                    if a & b == 0:
                        row |= 1 << j
                rows.append(row)
                check_budget()
            graph.update(compatible_pair_count=sum(row.bit_count() for row in rows), complete=True)
        # Keep all completed geometric tables even if any later planned subtype fails.
        report["compatibility_graph_complete"] = True
        graphs = report["compatibility_graph"]
        for graph, old_graph in zip(graphs, old_graphs):
            require([row & LOW32 for row in graph["right_variant_bitmask_by_left_variant"][:32]]
                    == old_graph["right_variant_bitmask_by_left_variant"], "old graph quadrant mismatch")
        report["old_compatibility_graph_match_complete"] = True
        report["all_original_compatibility_entries_checked"] = 21 * 64 * 64

        phase = "planned_subtype_reduction"
        affine_by_graph = {row["source_graph_index"]: row for row in algebra["affine_relations"]}
        require(set(affine_by_graph) == {i for i, row in enumerate(old_graphs) if row["compatible_pair_count"] == 256}, "frozen affine graph list")
        equations_by_subtype = {}
        for graph_index, graph in enumerate(graphs):
            for left_prototype in range(2):
                for right_prototype in range(2):
                    rows = [(row >> (32 * right_prototype)) & LOW32
                            for row in graph["right_variant_bitmask_by_left_variant"][32 * left_prototype:32 * (left_prototype + 1)]]
                    count = sum(row.bit_count() for row in rows)
                    expected = old_graphs[graph_index]["compatible_pair_count"]
                    subtype = {"source_graph_index": graph_index, "left_group": graph["left_group"],
                               "right_group": graph["right_group"], "left_prototype_bit": left_prototype,
                               "right_prototype_bit": right_prototype, "original_matrix_rows": rows,
                               "actual_pair_count": count, "planned_pair_count": expected,
                               "complete": False}
                    report["subtype_diagnostic"].append(subtype)
                    subtype["row_degree_histogram"] = dict(Counter(row.bit_count() for row in rows))
                    subtype["column_degree_histogram"] = dict(Counter(sum(bool(row & (1 << b)) for row in rows) for b in range(32)))
                    if count != expected:
                        subtype["refutes_planned_structure"] = True
                        report["offending_subtype"] = subtype
                        raise ReductionUnavailable("A declared 256/384 subtype count changed; no alternate reduction attempted")
                    # Every affine subtype gets its own direction space and normals.
                    # The traded prototype is known to change some normal spaces.
                    if expected == 256:
                        allowed = [a | (b << 5) for a in range(32) for b in range(32) if rows[a] & (1 << b)]
                        origin = min(allowed)
                        directions = [(value ^ origin, 0) for value in allowed]
                        direction_pivots, contradiction = elimination(directions, 10)
                        require(contradiction is None and len(direction_pivots) >= 8, "affine direction dimension")
                        subtype.update(origin_10bit=origin, affine_hull_dimension=len(direction_pivots),
                                       direction_basis_10bit=[row[0] for _, row in sorted(direction_pivots.items())])
                        if len(direction_pivots) != 8:
                            differences = {value ^ origin for value in allowed}
                            witness = None
                            for first in sorted(differences):
                                for second in sorted(differences):
                                    if first ^ second not in differences:
                                        witness = {"origin_10bit": origin,
                                                   "allowed_first_10bit": origin ^ first,
                                                   "allowed_second_10bit": origin ^ second,
                                                   "missing_affine_sum_10bit": origin ^ first ^ second}
                                        break
                                if witness is not None:
                                    break
                                check_budget()
                            require(witness is not None, "nonaffine subtype needs explicit closure counterexample")
                            subtype.update(refutes_planned_structure=True, affine_closure_counterexample=witness)
                            report["offending_subtype"] = subtype
                            raise ReductionUnavailable("An expected 256-pair affine subtype is nonaffine; no alternate search")
                        _, normals, free = affine_solution(direction_pivots, 10)
                        require(len(normals) == len(free) == 2, "local affine codimension")
                        local_equations = [(normal, parity(normal & origin)) for normal in normals]
                        for value in range(1024):
                            predicted = all(parity(mask & value) == rhs for mask, rhs in local_equations)
                            recorded = bool(rows[value & 31] & (1 << (value >> 5)))
                            require(predicted == recorded, "reconstructed affine subtype fails an original entry")
                        old_normals = [row["mask_10bit"] for row in affine_by_graph[graph_index]["equations"]]
                        require(len(old_normals) == 2, "two frozen normals")
                        same_normal_space = set(normals + [normals[0] ^ normals[1]]) == set(old_normals + [old_normals[0] ^ old_normals[1]])
                        subtype.update(normal_masks_10bit=normals, rhs=[rhs for _, rhs in local_equations],
                                       equations=[{"mask_10bit": mask, "rhs": rhs} for mask, rhs in local_equations],
                                       same_normal_space_as_old=same_normal_space,
                                       all_1024_original_entries_checked=True)
                        equations_by_subtype[(graph_index, left_prototype, right_prototype)] = local_equations
                    subtype["complete"] = True
                    check_budget()
        require(len(report["subtype_diagnostic"]) == 84, "missing subtype diagnostic")
        report["algebra_reduction_complete"] = True

        phase = "all_128_independent_linear_branches"
        affine_order = sorted(affine_by_graph)
        total_candidates = 0
        oversized_branches = []
        for prototype_word in range(128):
            prototype_bits = tuple((prototype_word >> i) & 1 for i in range(7))
            original_rows = []
            for index in affine_order:
                row = graphs[index]
                left, right = row["left_group"], row["right_group"]
                subtype_key = (index, prototype_bits[left], prototype_bits[right])
                for local_index, (mask, rhs) in enumerate(equations_by_subtype[subtype_key]):
                    lifted = ((mask & 31) << (5 * left)) | ((mask >> 5) << (5 * right))
                    original_rows.append({"mask_35bit": lifted, "rhs": rhs, "source_graph_index": index,
                                          "left_prototype_bit": prototype_bits[left], "right_prototype_bit": prototype_bits[right],
                                          "local_equation_index": local_index})
            original_rows.extend({"mask_35bit": 1 << bit, "rhs": 0,
                                  "source": "first_group_shear_index_zero", "fixed_bit": bit} for bit in range(5))
            require(len(original_rows) == 33, "all branch rows")
            equations = [(row["mask_35bit"], row["rhs"]) for row in original_rows]
            pivots, contradiction = elimination(equations, 35)
            branch = {"prototype_word_7bit": prototype_word, "prototype_bits": prototype_bits,
                      "variables": 35, "original_rows": original_rows, "rank": len(pivots),
                      "echelon_rows": [{"pivot": pivot, "mask_35bit": mask, "rhs": rhs,
                                        "source_row_bitmask": provenance}
                                       for pivot, (mask, rhs, provenance) in sorted(pivots.items())],
                      "contradiction_source_row_bitmask": contradiction,
                      "consistent": contradiction is None, "linear_complete": False,
                      "candidate_indices": [], "enumeration_complete": False}
            report["prototype_branches"].append(branch)
            if contradiction is None:
                particular, kernel, free = affine_solution(pivots, 35)
                require(all(parity(mask & particular) == rhs for mask, rhs in equations), "branch particular original rows")
                require(all(not parity(mask & vector) for mask, _ in equations for vector in kernel), "branch kernel original rows")
                dimension = len(kernel)
                candidate_count = 1 << dimension
                branch.update(particular_35bit=particular, nullspace_basis_35bit=kernel,
                              free_variable_bits=free, affine_dimension=dimension, affine_candidate_count=candidate_count)
                total_candidates += candidate_count
                if dimension > MAX_BRANCH_DIMENSION:
                    oversized_branches.append(prototype_word)
            else:
                branch.update(affine_dimension=None, affine_candidate_count=0)
            if prototype_word == 0:
                require(contradiction is None and branch["rank"] == 33 and branch["affine_dimension"] == 2,
                        "all-original branch must reproduce the certified rank and dimension")
                require(all(parity(mask & word(known_tuple, 5)) == rhs for mask, rhs in equations),
                        "known old seed obeys all-original branch equations")
            branch["linear_complete"] = True
            check_budget()
        require(len(report["prototype_branches"]) == 128 and all(row["linear_complete"] for row in report["prototype_branches"]), "all 128 branch linear certificates")
        report.update(normalized_linear_system_complete=True, prototype_branch_count=128,
                      planned_total_affine_candidate_count=total_candidates,
                      consistent_branch_count=sum(row["consistent"] for row in report["prototype_branches"]),
                      branch_affine_dimension_histogram=dict(Counter(row["affine_dimension"] for row in report["prototype_branches"] if row["consistent"])),
                      oversized_branch_indices=oversized_branches)
        if oversized_branches or total_candidates > MAX_TOTAL_CANDIDATES:
            raise EnumerationUnavailable("All linear branches saved; a declared dimension or aggregate candidate cap forbids enumeration")
        report["enumeration_gate_passed"] = True

        phase = "complete_bounded_branch_filter"
        nonlinear = [i for i, row in enumerate(old_graphs) if row["compatible_pair_count"] == 384]

        def allowed_by_graph(values, index):
            graph = graphs[index]
            return bool(graph["right_variant_bitmask_by_left_variant"][values[graph["left_group"]]]
                        & (1 << values[graph["right_group"]]))

        legal = set()
        for branch in report["prototype_branches"]:
            if not branch["consistent"]:
                branch["enumeration_complete"] = True
                continue
            prototype_word = branch["prototype_word_7bit"]
            prototype_bits = branch["prototype_bits"]
            kernel = branch["nullspace_basis_35bit"]
            shear_word = branch["particular_35bit"]
            for counter in range(branch["affine_candidate_count"]):
                if counter:
                    shear_word ^= kernel[(counter & -counter).bit_length() - 1]
                parameter = counter ^ (counter >> 1)
                shear_values = unpack(shear_word, 5)
                require(shear_values[0] == 0, "branch shear normalization")
                values = tuple((prototype_bits[i] << 5) | shear_values[i] for i in range(7))
                failures = [index for index in nonlinear if not allowed_by_graph(values, index)]
                candidate = {**tuple_record(values), "prototype_word_7bit": prototype_word,
                             "kernel_parameter_gray": parameter, "shear_word_35bit": shear_word,
                             "all_rejected_nonlinear_graph_indices": failures,
                             "first_rejected_nonlinear_graph_index": failures[0] if failures else None,
                             "accepted": not failures}
                branch["candidate_indices"].append(len(report["affine_candidates"]))
                report["affine_candidates"].append(candidate)
                if not failures:
                    require(all(allowed_by_graph(values, index) for index in range(21)), "accepted tuple original graph entry")
                    tuple_word = word(values, 6)
                    require(tuple_word not in legal, "duplicate accepted branch candidate")
                    legal.add(tuple_word)
                    report["compatible_normalized_tuples"].append({**tuple_record(values), "all_21_original_tables_checked": True})
                check_budget()
            require(len(branch["candidate_indices"]) == branch["affine_candidate_count"], "complete branch candidate count")
            branch["enumeration_complete"] = True
        require(len(report["affine_candidates"]) == total_candidates
                and all(row["enumeration_complete"] for row in report["prototype_branches"]), "complete declared affine candidate set")
        known_word = word(known_tuple, 6)
        require(known_word in legal, "old seed missing from all-zero prototype branch")
        frozen_legal = {word(row["variants"], 6) for row in algebra["compatible_normalized_tuples"]}
        require({w for w in legal if all(v < 32 for v in unpack(w, 6))} == frozen_legal, "all-original normalized legal set mismatch")
        report.update(tuple_enumeration_complete=True, affine_candidate_count=total_candidates,
                      prototype_branch_count=128, compatible_normalized_tuple_count=len(legal),
                      rejected_affine_tuple_count=total_candidates - len(legal), old_seed_present=True)

        phase = "group_action_and_classification"
        singer_maps = []
        for group, record in enumerate(report["variant_groups"]):
            target = (group + 1) % 7
            action = []
            for variant in record["variants"]:
                prototype = variant["prototype_bit"]
                images = {32 * prototype + aliases_by_group[target][prototype][conjugation[q]] for q in variant["shear_parameters"]}
                require(len(images) == 1, "Singer variant action depends on alias")
                image = images.pop()
                geometric_image = tuple(sorted(block_key([singer[v] for v in basis]) for basis in variant["block_bases"]))
                require(geometric_image == keys_by_group[target][image], "Singer original block action")
                action.append(image)
                check_budget()
            require(len(set(action)) == 64, "Singer variant permutation")
            singer_maps.append(action)

        def rotate(values):
            result = [0] * 7
            for group, value in enumerate(values):
                result[(group + 1) % 7] = singer_maps[group][value]
            return tuple(result)

        def shear(values, parameter):
            return tuple((value & 32) | aliases_by_group[group][value >> 5]
                         [reps_by_group[group][value >> 5][value & 31] ^ parameter]
                         for group, value in enumerate(values))

        report["group_action"] = {"group_order": 448, "H_order": 64, "Singer_order": 7,
                                 "M_columns": M_COLUMNS, "S_columns": S_COLUMNS,
                                 "Singer_shear_conjugation": conjugation,
                                 "parameter_representative_by_group_prototype_shear_index": reps_by_group,
                                 "shear_index_by_group_prototype_parameter": [[[m[q] for q in range(64)] for m in group] for group in aliases_by_group],
                                 "singer_variant_maps_to_next_group": singer_maps,
                                 "first_group_normalization_stabilizer": [0, 32],
                                 "witness_order": "Apply Singer power first, then the indicated H shear",
                                 "all_tuple_count_reason": "Each normalized member has 32 first-group shear-index translates; prototype bit is retained",
                                 "GL_scope": "GL equivalence intersected with this fixed expanded family, using recovery of B,N and the pinned stabilizer theorem; not ambient GL orbit size"}
        unseen = set(legal)
        while unseen:
            representative_word = min(unseen)
            representative = unpack(representative_word, 6)
            current = representative
            members = {}
            all_witnesses = []
            for power in range(7):
                prototype, index = current[0] >> 5, current[0] & 31
                normalizing = reps_by_group[0][prototype][index]
                for parameter in (normalizing, normalizing ^ 32):
                    normalized = shear(current, parameter)
                    member_word = word(normalized, 6)
                    require(normalized[0] & 31 == 0 and member_word in legal
                            and all(allowed_by_graph(normalized, i) for i in range(21)), "orbit member left complete normalized legal set")
                    witness = {"singer_power": power, "shear_parameter": parameter, "image_tuple_word_42bit": member_word}
                    all_witnesses.append(witness)
                    members.setdefault(member_word, {**tuple_record(normalized), "transform_from_representative": witness})
                current = rotate(current)
            require(current == representative and len(members) in (2, 14), "normalized orbit size")
            require(set(members) <= unseen, "class partition overlaps earlier class")
            if len({value >> 5 for value in representative}) == 2:
                require(len(members) == 14, "mixed prototype pattern has nontrivial Singer stabilizer")
            unseen.difference_update(members)
            family_size = 32 * len(members)
            contains_old = known_word in members
            report["g_classes"].append({"class_index": len(report["g_classes"]),
                "representative": tuple_record(representative), "normalized_orbit_size": len(members),
                "family_G_orbit_size": family_size, "stabilizer_order": 448 // family_size,
                "members": [members[w] for w in sorted(members)], "all_14_normalizing_witnesses": all_witnesses,
                "identifies_previously_excluded_old_class": contains_old,
                "extension_status": "Previously excluded old class identified; no exclusion proof rerun" if contains_old else "Not evaluated"})
            check_budget()
        require(sum(row["normalized_orbit_size"] for row in report["g_classes"]) == len(legal), "complete orbit partition")
        require(sum(row["identifies_previously_excluded_old_class"] for row in report["g_classes"]) == 1, "unique old class identity")
        report.update(g_classification_complete=True, gl_classification_complete=True,
                      g_class_count=len(report["g_classes"]), all_compatible_tuple_count=32 * len(legal),
                      class_stabilizer_histogram=dict(Counter(row["stabilizer_order"] for row in report["g_classes"])),
                      outcome="COMPLETE expanded-family classification; extension of any new class remains unevaluated")
    except ReductionUnavailable as error:
        report.update(planned_structure_refuted=True,
                      outcome="COMPLETE graph diagnostic; planned algebraic structure refuted",
                      stop_reason=str(error))
    except EnumerationUnavailable as error:
        report.update(enumeration_declined_by_declared_cap=True,
                      outcome="COMPLETE linear branch diagnostic; tuple enumeration declined by declared cap",
                      stop_reason=str(error))
    except BudgetStop as error:
        exit_code = 2
        report.update(outcome="INCOMPLETE bounded expanded-family diagnostic", stop_reason=str(error),
                      g_classification_complete=False, gl_classification_complete=False)
    except BaseException as error:
        exit_code = 3
        report.update(outcome="INCOMPLETE after exception", exception=repr(error),
                      g_classification_complete=False, gl_classification_complete=False)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_prof)
        signal.signal(signal.SIGXCPU, old_xcpu)
        # Input rehash and final JSON hashing are part of the total-process footer.
        try:
            for path, expected in INPUTS.items():
                require(digest(path) == expected, "input changed during diagnostic: " + str(path))
            require(digest(Path(__file__)) == claim["source_sha256"], "source changed during diagnostic")
            report["input_binding_unchanged_at_end"] = True
        except BaseException as error:
            exit_code = max(exit_code, 3)
            report.update(outcome="INCOMPLETE final binding failure", final_binding_exception=repr(error),
                          g_classification_complete=False, gl_classification_complete=False)
        diagnostic_complete = exit_code == 0 and report["compatibility_graph_complete"] and (
            report["g_classification_complete"] or report["planned_structure_refuted"]
            or (report["normalized_linear_system_complete"] and report["enumeration_declined_by_declared_cap"]))
        report.update(last_phase=phase, diagnostic_complete=diagnostic_complete,
                      claim_sha256=digest(CLAIM),
                      total_process_cpu_seconds_before_report_write=process_time(),
                      peak_rss_bytes_before_report_write=peak_rss(),
                      acceptance_rule="Require actual exit 0 and stdout footer complete=true and within_budget=true; JSON phase flags alone are insufficient")
        with OUTPUT.open("x") as stream:
            stream.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
        report_hash = digest(OUTPUT)
        cpu_after_write_and_hash = process_time()
        rss_after_write_and_hash = peak_rss()
        within_budget = cpu_after_write_and_hash <= CPU_BUDGET and rss_after_write_and_hash <= MEMORY_STOP
        if not within_budget:
            exit_code = max(exit_code, 2)
        footer = {key: report[key] for key in ("outcome", "diagnostic_complete",
                  "variant_enumeration_complete", "compatibility_graph_complete",
                  "planned_structure_refuted", "algebra_reduction_complete",
                  "normalized_linear_system_complete", "enumeration_gate_passed",
                  "enumeration_declined_by_declared_cap", "tuple_enumeration_complete",
                  "g_classification_complete", "gl_classification_complete")}
        footer.update({key: report[key] for key in ("affine_candidate_count", "compatible_normalized_tuple_count", "g_class_count") if key in report})
        footer.update(complete=diagnostic_complete and within_budget and exit_code == 0,
                      within_budget=within_budget, exit_code=exit_code, result_sha256=report_hash,
                      total_process_cpu_seconds_after_report_write_and_hash=cpu_after_write_and_hash,
                      peak_rss_bytes_after_report_write_and_hash=rss_after_write_and_hash,
                      measurement_scope="Total process CPU includes imports, source/input hashes, report serialization/write and final report hash; excludes this footer serialization/printing")
        print(json.dumps(footer, indent=2, sort_keys=True), flush=True)
    if exit_code:
        raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
