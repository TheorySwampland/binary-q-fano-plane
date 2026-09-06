"""One independent certificate readback; no author import, geometry, or solver."""

from datetime import datetime, timezone
from functools import reduce
from hashlib import sha256
from itertools import combinations, product
import json
from operator import xor
from pathlib import Path
import resource
import signal
import sys
from time import process_time


DATA = Path(__file__).resolve().parent
WORK = DATA.parent
OUTPUT = DATA / "odd-cover-unselected-family-algebra-result-review.json"
CLAIM = DATA / "odd-cover-unselected-family-algebra-result-review.started.json"
INPUTS = {
    DATA / "odd-cover-unselected-family-algebra.json": "ed9a528298697d906f98b90b7eb5e3fdda71a7342108d35e5e233afd7def85d7",
    DATA / "odd-cover-unselected-family-algebra.started.json": "f41efa7d32a58b7e8b091145c51c8af7006b21d3cf6e9e1f88f105ffcc0b77bd",
    DATA / "odd-cover-unselected-family-algebra.execution.json": "30b48aecef9670211f765b51d48b8059ee18c8b81456c9cbe27aa4b555e72aaa",
    WORK / "odd-cover-unselected-family-algebra.py": "ded5ac8febe1a5fb47971adf3cea4c3b1ff3ae5c652e0ca95b2c64b1ed84454c",
    DATA / "odd-cover-unselected-coupling.json": "22a64922616f307a795deaaacc5ee140eab8752f6d5c9c09e0a5cfc57e6afe4c",
    WORK / "odd-cover-unselected-coupling.py": "b8b4f6e976dc9b2b4ada59e5e6e506fea4de21248ab4c140a7e68b79d880ae08",
    WORK / "odd-cover-unselected-family.md": "80b3f27c3d78c0b0327e0ac9d1172030f35cc00b5fcfedc387e19cbb18d952c1",
    DATA / "odd-cover-unselected-completion-run-review.json": "a940bc7e33f438f2e1962d9ca63d177972bac45898c70a24e20980ce77900ba2",
}
MEMORY_LIMIT = 100_000_000


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def parity(n):
    return n.bit_count() % 2


def sum_xor(values):
    return reduce(xor, values, 0)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def unpack(n):
    require(type(n) is int and 0 <= n < 2**35, "35-bit word range")
    return tuple((n >> (5 * i)) % 32 for i in range(7))


def linear(n, columns):
    return sum_xor(column for i, column in enumerate(columns) if n & (1 << i))


def verify(report):
    artifacts = {}
    for path, expected in INPUTS.items():
        raw = path.read_bytes()
        actual = sha256(raw).hexdigest()
        require(actual == expected, "frozen input: " + path.name)
        artifacts[str(path)] = {"path": str(path), "bytes": len(raw), "sha256": actual}
    actual = json.loads((DATA / "odd-cover-unselected-family-algebra.json").read_text())
    claim = json.loads((DATA / "odd-cover-unselected-family-algebra.started.json").read_text())
    execution = json.loads((DATA / "odd-cover-unselected-family-algebra.execution.json").read_text())
    saved = json.loads((DATA / "odd-cover-unselected-coupling.json").read_text())
    exclusion = json.loads((DATA / "odd-cover-unselected-completion-run-review.json").read_text())
    require(actual["claim_sha256"] == INPUTS[DATA / "odd-cover-unselected-family-algebra.started.json"], "original claim hash")
    require(actual["source_sha256"] == claim["source_sha256"] == INPUTS[WORK / "odd-cover-unselected-family-algebra.py"], "original source")
    expected_author_inputs = {str(path): INPUTS[path] for path in (
        DATA / "odd-cover-unselected-coupling.json", WORK / "odd-cover-unselected-coupling.py", WORK / "odd-cover-unselected-family.md")}
    require(actual["input_sha256"] == claim["input_sha256"] == expected_author_inputs, "original input bindings")
    require(claim["maximum_attempts"] == 1 and actual["maximum_attempts"] == 1, "original single attempt")
    for name in ("affine_relations_complete", "normalized_linear_system_complete", "tuple_enumeration_complete", "gl_classification_complete", "diagnostic_complete"):
        require(actual[name] is True, "original completion flag: " + name)
    require(actual["geometry_enumerations"] == actual["native_solver_invocations"] == 0, "original scope")
    require(execution["exit_code"] == 0 and execution["stderr"] == "" and execution["time_wrapper_used"] is False, "Root actual execution status")
    require(execution["source_sha256"] == actual["source_sha256"] and execution["result_sha256"] == INPUTS[DATA / "odd-cover-unselected-family-algebra.json"] and execution["claim_sha256"] == actual["claim_sha256"], "Root execution artifact bindings")
    footer = execution["stdout_json"]
    for key, value in footer.items():
        if key in actual:
            require(value == actual[key], "Root stdout versus result: " + key)
    require(footer["complete"] is True and footer["within_budget"] is True, "Root postwrite acceptance")
    require(footer["total_process_cpu_seconds_after_report_write"] <= 1 and footer["peak_rss_bytes_after_report_write"] <= MEMORY_LIMIT, "Root postwrite resource values")
    require(saved["variant_enumeration_complete"] is True and saved["compatibility_graph_complete"] is True, "source table completeness")
    graphs = saved["compatibility_graph"]
    require(len(graphs) == 21 and {(r["left_group"], r["right_group"]) for r in graphs} == set(combinations(range(7), 2)), "21 source pairs")
    for row in graphs:
        require(row["complete"] is True, "complete source pair")
        masks = row["right_variant_bitmask_by_left_variant"]
        require(len(masks) == 32 and all(type(x) is int and 0 <= x < 2**32 for x in masks), "source matrix dimensions")
        require(sum(x.bit_count() for x in masks) == row["compatible_pair_count"], "source pair count")
    affine_indices = [i for i, row in enumerate(graphs) if row["compatible_pair_count"] == 256]
    other_indices = [i for i, row in enumerate(graphs) if row["compatible_pair_count"] == 384]
    require(len(affine_indices) == 14 and len(other_indices) == 7, "source graph types")
    require(actual["saved_graph_pair_count_histogram"] == {"256": 14, "384": 7}, "reported type counts")

    global_rows = []
    require(len(actual["affine_relations"]) == 14, "14 certificates")
    for index, cert in zip(affine_indices, actual["affine_relations"], strict=True):
        source = graphs[index]
        left, right = source["left_group"], source["right_group"]
        require((cert["source_graph_index"], cert["left_group"], cert["right_group"]) == (index, left, right), "local source identity")
        masks = source["right_variant_bitmask_by_left_variant"]
        require(cert["original_matrix_rows"] == masks, "local original table copy")
        equations = [(r["mask_10bit"], r["rhs"]) for r in cert["equations"]]
        require(len(equations) == 2 and all(0 < m < 1024 and b in (0, 1) for m, b in equations), "two local equations")
        require(equations[0][0] != equations[1][0], "independent local normals")
        origin = cert["origin_10bit"]
        require(0 <= origin < 1024 and all(parity(origin & m) == b for m, b in equations), "affine origin")
        directions = cert["direction_basis_10bit"]
        require(len(directions) == 8 and all(0 < v < 1024 for v in directions), "direction range")
        require(len({v.bit_length() for v in directions}) == 8, "independent triangular direction basis")
        require(all(parity(v & m) == 0 for v in directions for m, _ in equations), "direction kernel")
        for a, b in product(range(32), repeat=2):
            truth = bool(masks[a] & (1 << b))
            prediction = all(parity((a | (b << 5)) & m) == rhs for m, rhs in equations)
            require(truth == prediction, "original affine truth table entry")
        require(cert["allowed_pair_count"] == 256 and cert["affine_dimension"] == 8 and cert["all_1024_original_entries_checked"] is True, "local reported dimensions")
        for local_index, (mask, rhs) in enumerate(equations):
            lifted = ((mask % 32) << (5 * left)) ^ ((mask // 32) << (5 * right))
            global_rows.append({"mask_35bit": lifted, "rhs": rhs, "source_graph_index": index, "local_equation_index": local_index})
        require(process_time() < 0.75 and rss() < MEMORY_LIMIT, "budget during truth tables")
    global_rows.extend({"mask_35bit": 1 << bit, "rhs": 0, "source": "first_group_variant_zero", "fixed_bit": bit} for bit in range(5))
    require(global_rows == actual["global_equations"], "all 33 original equation sources")
    equations = [(r["mask_35bit"], r["rhs"]) for r in global_rows]
    elim = actual["normalized_elimination"]
    echelon = elim["echelon_rows"]
    require(len(echelon) == 33 and len({row["pivot"] for row in echelon}) == 33, "33 independent certificate rows")
    for row in echelon:
        provenance = row["source_row_bitmask"]
        require(type(provenance) is int and 0 < provenance < 2**33, "source support range")
        rebuilt = (sum_xor(m for i, (m, _) in enumerate(equations) if provenance & (1 << i)),
                   sum_xor(b for i, (_, b) in enumerate(equations) if provenance & (1 << i)))
        require(rebuilt == (row["mask_35bit"], row["rhs"]), "XOR provenance expansion")
        require(row["mask_35bit"].bit_length() - 1 == row["pivot"], "highest-pivot certificate")
    free = sorted(set(range(35)) - {row["pivot"] for row in echelon})
    require(free == elim["free_variable_bits"] == [5, 9], "two free positions")
    require((elim["variables"], elim["original_rows"], elim["rank"], elim["affine_dimension"]) == (35, 33, 33, 2), "reported rank and nullity")
    require(elim["contradiction_source_row_bitmask"] is None, "no contradiction")
    particular = elim["particular_35bit"]
    basis = elim["nullspace_basis_35bit"]
    require(len(basis) == 2 and all(0 < v < 2**35 for v in basis) and basis[0] != basis[1], "independent two-dimensional nullspace")
    require(all(parity(particular & m) == b for m, b in equations), "particular original-row substitution")
    require(all(parity(v & m) == 0 for v in basis for m, _ in equations), "kernel original-row substitution")

    candidates = {particular ^ sum_xor(basis[i] for i in range(2) if parameter & (1 << i)): parameter for parameter in range(4)}
    require(len(candidates) == 4 and len(actual["affine_candidates"]) == 4, "all four affine candidates")
    require({r["tuple_word_35bit"] for r in actual["affine_candidates"]} == set(candidates), "complete candidate set")
    legal = {}
    rejection = []
    for record in actual["affine_candidates"]:
        value = record["tuple_word_35bit"]
        values = unpack(value)
        require(values[0] == 0 and record["gray_parameter"] == candidates[value], "candidate parameter and normalization")
        failed = [i for i in range(21) if not (graphs[i]["right_variant_bitmask_by_left_variant"][values[graphs[i]["left_group"]]] & (1 << values[graphs[i]["right_group"]]))]
        require(set(failed) <= set(other_indices), "affine candidate obeys14 affine tables")
        require(record["first_rejected_graph_index"] == (min(failed) if failed else None), "first original rejecting pair")
        if failed:
            rejection.append({"tuple_word_35bit": value, "all_rejecting_graph_indices": failed})
        else:
            legal[value] = values
    reported_legal = {r["tuple_word_35bit"]: tuple(r["variants"]) for r in actual["compatible_normalized_tuples"]}
    require(legal == reported_legal and len(legal) == len(reported_legal) == len(actual["compatible_normalized_tuples"]) == 2, "two and only two legal tuples")
    known = tuple(saved["selected_variant_by_group"])
    require(known == (0, 7, 2, 6, 4, 5, 3) and known in legal.values(), "previously excluded seed present")

    labels = (4, 1, 3, 7, 6, 5, 2)
    groups = saved["variant_groups"]
    require(len(groups) == 7, "seven variant groups")
    aliases_by_parameter, representatives = [], []
    for i, group in enumerate(groups):
        require(group["P"] == labels[i] and len(group["variants"]) == 32, "group point label")
        mapping, reps = {}, []
        for j, variant in enumerate(group["variants"]):
            aliases = variant["shear_parameters"]
            require(variant["variant_index"] == j and len(aliases) == 2 and aliases[0] ^ aliases[1] == 8 * labels[i], "two-element stabilizer coset")
            for parameter in aliases:
                require(type(parameter) is int and 0 <= parameter < 64 and parameter not in mapping, "parameter partition")
                mapping[parameter] = j
            reps.append(min(aliases))
        require(set(mapping) == set(range(64)) and mapping[0] == 0, "full64 parameter partition")
        aliases_by_parameter.append(mapping)
        representatives.append(reps)
    action = actual["group_action"]
    require(action["parameter_representative_by_group_variant"] == representatives, "saved representatives")
    require(action["variant_by_group_shear_parameter"] == [[mapping[p] for p in range(64)] for mapping in aliases_by_parameter], "saved shear action tables")
    require(action["M_columns"] == [6, 1, 2] and action["S_columns"] == [3, 4, 1], "hand-proved Singer action")
    phi = [linear(p % 8, (6, 1, 2)) | (linear(p // 8, (3, 4, 1)) << 3) for p in range(64)]
    singer = []
    for i, group in enumerate(groups):
        images = []
        for variant in group["variants"]:
            aliases = {aliases_by_parameter[(i + 1) % 7][phi[p]] for p in variant["shear_parameters"]}
            require(len(aliases) == 1, "Singer map independent of alias")
            images.append(aliases.pop())
        singer.append(images)
    require(action["singer_variant_maps_to_next_group"] == singer, "saved Singer action tables")
    require(action["normalization_stabilizer_parameters"] == [0, 32], "first-group stabilizer")
    require(set.intersection(*({0, 8 * p} for p in labels)) == {0}, "H free on full tuples")
    require((action["order"], action["shear_order"], action["singer_order"]) == (448, 64, 7), "group orders")
    require(len(actual["gl_classes"]) == 1, "one reported class")
    orbit = actual["gl_classes"][0]
    representative = tuple(orbit["representative_variants"])
    require(representative == known and legal[orbit["representative_word_35bit"]] == representative, "class representative equals excluded seed")
    member_words = []
    for member in orbit["members"]:
        transformation = member["transform_from_representative"]
        require(transformation["singer_power"] == 0 and transformation["shear_parameter"] in (0, 32), "actual explicit H witnesses")
        parameter = transformation["shear_parameter"]
        transformed = tuple(aliases_by_parameter[i][representatives[i][representative[i]] ^ parameter] for i in range(7))
        require(transformed == tuple(member["variants"]) == legal[member["tuple_word_35bit"]], "explicit member transformation")
        member_words.append(member["tuple_word_35bit"])
    require(len(member_words) == 2 and set(member_words) == set(legal), "one H orbit covers both normalized choices")
    require((orbit["normalized_orbit_size"], orbit["family_GL_orbit_size"], orbit["stabilizer_order"]) == (2, 64, 7), "orbit sizes")
    require(orbit["contains_previously_selected119"] is True, "excluded representative flag")
    require((actual["affine_candidate_count"], actual["compatible_normalized_tuple_count"], actual["rejected_affine_tuple_count"], actual["all_compatible_tuple_count"], actual["gl_class_count"]) == (4, 2, 2, 64, 1), "final counts")
    require(actual["class_stabilizer_histogram"] == {"7": 1}, "class stabilizer histogram")
    require(exclusion["verdict"] == "PASS" and exclusion["audit_complete"] is True and exclusion["fixed_seed_nonextendible"] is True, "prior checked seed exclusion")
    prior_seed = exclusion["all_bound_artifacts_verified"][str(DATA / "odd-cover-unselected-coupling.json")]
    require(prior_seed == artifacts[str(DATA / "odd-cover-unselected-coupling.json")], "same previously excluded seed artifact")
    require(exclusion["native_return_codes"] == {"solver": 20, "checker": 0} and exclusion["exact_checker_verified_status"] is True, "prior exact checked UNSAT status")
    for path, expected in INPUTS.items():
        require(digest(path) == expected, "input changed during independent readback")
    report.update(verdict="PASS", audit_complete=True, all_bound_artifacts_verified=artifacts,
                  source_table_entries_checked=14 * 1024, original_rows_checked=33,
                  rank_certified=33, affine_dimension_certified=2, complete_affine_candidate_count=4,
                  compatible_normalized_tuple_count=2, compatible_normalized_tuples=[list(legal[k]) for k in sorted(legal)],
                  rejected_candidate_certificates=rejection, explicit_H_witness_parameters=[0, 32],
                  all_compatible_tuple_count=64, H_orbit_count=1, H_orbit_size=64, family_GL_class_count=1,
                  H_action_free_from_stabilizer_intersection=True, normalization_multiplicity=32,
                  full_unnormalized_tuple_enumeration_performed=False,
                  prior_seed_checked_UNSAT_bound=True, fixed_family_nonextendible=True,
                  original_execution_postwrite_cpu_seconds=footer["total_process_cpu_seconds_after_report_write"],
                  original_execution_postwrite_peak_rss_bytes=footer["peak_rss_bytes_after_report_write"],
                  original_execution_status_read_from_Root_record=True,
                  global_nonexistence_claimed=False, geometry_enumerations=0, native_processes_launched=0)


def main():
    require(not OUTPUT.exists() and not CLAIM.exists(), "preserve unique independent readback")
    metadata = {"created_utc": datetime.now(timezone.utc).isoformat(), "source_sha256": digest(Path(__file__)),
                "maximum_attempts": 1, "cpu_budget_seconds": 1, "memory_budget_bytes": MEMORY_LIMIT,
                "input_sha256": {str(path): expected for path, expected in INPUTS.items()}}
    with CLAIM.open("x") as stream:
        json.dump(metadata, stream, indent=2, sort_keys=True)
        stream.write("\n")
    report = {**metadata, "verdict": "INCOMPLETE", "audit_complete": False,
              "scope": "Only the seven frozen full32-variant shear families; previous geometry and UNSAT proof are bound, not regenerated"}
    resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
    prior_handler = signal.getsignal(signal.SIGPROF)

    def stop(*_):
        raise TimeoutError("independent readback CPU threshold")

    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.75 - process_time()))
    exit_code = 0
    try:
        verify(report)
        require(process_time() < 0.75 and rss() < MEMORY_LIMIT, "prewrite budget")
    except BaseException as error:
        exit_code = 2
        report.update(verdict="INCOMPLETE", audit_complete=False, fixed_family_nonextendible=False, error=repr(error))
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, prior_handler)
        report.update(process_cpu_seconds_before_report_write=process_time(), peak_rss_bytes_before_report_write=rss(),
                      resource_boundary="JSON measurements precede report serialization; stdout records postwrite CPU and RSS before its own printing")
        with OUTPUT.open("x") as stream:
            json.dump(report, stream, indent=2, sort_keys=True)
            stream.write("\n")
        output_digest = digest(OUTPUT)
        post_cpu, post_rss = process_time(), rss()
        within = post_cpu <= 1 and post_rss <= MEMORY_LIMIT
        if not within:
            exit_code = 2
        print(json.dumps({"output": str(OUTPUT), "output_sha256": output_digest,
                          "verdict": report["verdict"], "audit_complete": report["audit_complete"],
                          "postwrite_process_cpu_seconds": post_cpu, "postwrite_peak_rss_bytes": post_rss,
                          "within_budget": within, "complete": report["audit_complete"] and within,
                          "exit_code": exit_code}, sort_keys=True))
    if exit_code:
        raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
