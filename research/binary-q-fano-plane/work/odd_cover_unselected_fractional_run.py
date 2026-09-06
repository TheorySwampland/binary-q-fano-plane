"""One bounded exact PPL attempt on the already prepared fractional quotient.

This source is inert unless --run-prepared is explicitly supplied. A successful
run produces only an exact candidate; the independent original-incidence
checker must establish the mathematical conclusion. No integer variables,
enumeration, elimination, automatic retry, or research-module import occurs.
"""

from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
from time import monotonic, process_time, sleep


START = monotonic()
WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
PREFIX = "odd-cover-unselected-fractional"
SOURCE = Path(__file__).resolve()
INPUTS = {
    "odd-cover-unselected-completion.geometry.json": "7de236f6ffa4ac806134d07aab2b41bf5e16ec6bf841b57b7f5ea85b4de17382",
    "odd_cover_unselected_fractional_prepare.py": "4ee8192037277a11eb2c92fea2157d0bde14a8b554e434c490d153705ae74c48",
    PREFIX + ".prepare.started.json": "87f7890d908ed68ef88f2db46cf119e25c971539e19cb7ad6c2e5cb755274dc5",
    PREFIX + ".quotient.json": "aa867b2be054dc8de649949c209a3f33fdf13b714dfd0f6d7cfbd2567da27933",
    PREFIX + ".lp": "934e8b1a055ce70e44a251e82ed308ffd61efdb8694075ede77dff85970b220e",
    PREFIX + ".prepare.json": "e28c689c42006aa77faee35441e3463a22364a5fd0be14d275b00f284408bee1",
}
CLAIM = DATA / (PREFIX + ".run.started.json")
WORKER_CLAIM = DATA / (PREFIX + ".worker.started.json")
CANDIDATE = DATA / (PREFIX + ".candidate.json")
WORKER_RESULT = DATA / (PREFIX + ".worker.json")
LOG = DATA / (PREFIX + ".solve.log")
RESULT = DATA / (PREFIX + ".run.json")
OUTPUTS = (CLAIM, WORKER_CLAIM, CANDIDATE, WORKER_RESULT, LOG, RESULT)
CPU_BUDGET = 5.0
RSS_BUDGET = 300_000_000
WALL_BUDGET = 8.0
WORKER_HARD_CPU = 4
WORKER_SOFT_CPU = 3.75
PARENT_CPU_GUARD = 0.5
RSS_GUARD = 280_000_000
WALL_GUARD = 7.0


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def input_path(name):
    return WORK / name if name.endswith(".py") else DATA / name


def verify_inputs():
    for name, expected in INPUTS.items():
        require(digest(input_path(name)) == expected, "Frozen input hash: " + name)


def save_new(path, document):
    with path.open("x") as stream:
        json.dump(document, stream, indent=2, sort_keys=True)
        stream.write("\n")


def peak(who=resource.RUSAGE_SELF):
    scale = 1 if sys.platform == "darwin" else 1024
    return int(resource.getrusage(who).ru_maxrss * scale)


def children_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def stop_signal(*_):
    raise TimeoutError("Shared worker CPU guard reached")


def worker_guard():
    require(process_time() < WORKER_SOFT_CPU, "Shared worker CPU guard reached")
    require(peak() < RSS_GUARD, "Worker RSS guard reached")


def event(phase, **extra):
    print(json.dumps({"phase": phase, "cpu_seconds": process_time(),
                      "peak_rss_bytes": peak(), **extra}, sort_keys=True), flush=True)


def vector_at(problem, count, Variable):
    point = problem.optimizing_point()
    divisor = int(point.divisor())
    require(divisor > 0, "Positive optimizing-point divisor")
    return [Fraction(int(point.coefficient(Variable(index))), divisor)
            for index in range(count)]


def worker():
    source_hash = digest(SOURCE)
    claim = json.loads(CLAIM.read_text())
    require(claim["source_sha256"] == source_hash and claim["input_sha256"] == INPUTS,
            "Parent claim frozen bindings")
    require(claim["parent_pid"] == os.getppid(), "Worker must be launched by claimant")
    require(not any(path.exists() for path in (WORKER_CLAIM, CANDIDATE, WORKER_RESULT)),
            "Preserve the unique worker attempt")
    report = {"source_sha256": source_hash, "input_sha256": INPUTS,
              "parent_claim_sha256": digest(CLAIM), "worker_pid": os.getpid(),
              "complete": False, "fractional_feasibility": None,
              "native_statuses": {}, "primal_solve_calls": 0, "dual_solve_calls": 0,
              "requires_independent_original_check": True}
    save_new(WORKER_CLAIM, report)
    # These cover the SAME process throughout both possible solves, including
    # the PPL import. Four CPU seconds leave room inside the combined five.
    resource.setrlimit(resource.RLIMIT_CPU, (WORKER_HARD_CPU, WORKER_HARD_CPU))
    signal.signal(signal.SIGPROF, stop_signal)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORKER_SOFT_CPU - process_time()))
    candidate = None
    try:
        verify_inputs()
        prepared = json.loads((DATA / (PREFIX + ".prepare.json")).read_text())
        require(prepared["complete"] is True and prepared["all_original_rows_recover_quotient"] is True,
                "Completed quotient preparation")
        quotient = json.loads((DATA / (PREFIX + ".quotient.json")).read_text())
        matrix = quotient["matrix"]
        require(quotient["row_count"] == 264 and quotient["column_count"] == 272
                and quotient["right_hand_side"] == [1] * 264, "Quotient shape")
        require(len(matrix) == 264 and all(len(row) == 272 for row in matrix)
                and all(type(v) is int and v >= 0 for row in matrix for v in row),
                "Nonnegative integral quotient")
        worker_guard()
        event("ppl_import_started")
        from ppl import Linear_Expression, MIP_Problem, Variable
        event("ppl_import_completed")
        worker_guard()
        variables = [Variable(index) for index in range(272)]
        primal = MIP_Problem()
        primal.add_space_dimensions_and_embed(272)
        for variable in variables:
            primal.add_constraint(variable >= 0)
        for row in matrix:
            expression = Linear_Expression(0)
            for index, coefficient in enumerate(row):
                if coefficient:
                    expression += coefficient * variables[index]
            primal.add_constraint(expression == 1)
        primal.set_objective_function(Linear_Expression(0))
        primal.set_optimization_mode("minimization")
        worker_guard()
        report["primal_solve_calls"] = 1
        event("primal_solve_started")
        native = primal.solve()
        require(isinstance(native, dict) and isinstance(native.get("status"), str), "Native primal status format")
        status = native["status"]
        report["native_statuses"]["primal"] = status
        event("primal_solve_completed", native_status=status)
        worker_guard()
        if status == "optimized":
            vector = vector_at(primal, 272, Variable)
            require(all(value >= 0 for value in vector), "Exact quotient nonnegativity")
            require(all(sum(coefficient * vector[index] for index, coefficient in enumerate(row) if coefficient) == 1
                        for row in matrix), "Exact quotient primal equations")
            kind = "primal"
        elif status == "unfeasible":
            # The dual variables are unrestricted. Do not add y >= 0.
            # No other status, exception, or resource stop enters this branch.
            del primal
            variables = [Variable(index) for index in range(264)]
            dual = MIP_Problem()
            dual.add_space_dimensions_and_embed(264)
            for column in range(272):
                expression = Linear_Expression(0)
                for index, row in enumerate(matrix):
                    if row[column]:
                        expression += row[column] * variables[index]
                dual.add_constraint(expression >= 0)
            expression = Linear_Expression(0)
            for variable in variables:
                expression += variable
            dual.add_constraint(expression == -1)
            dual.set_objective_function(Linear_Expression(0))
            dual.set_optimization_mode("minimization")
            worker_guard()
            report["dual_solve_calls"] = 1
            event("dual_solve_started")
            native = dual.solve()
            require(isinstance(native, dict) and isinstance(native.get("status"), str), "Native dual status format")
            dual_status = native["status"]
            report["native_statuses"]["dual"] = dual_status
            event("dual_solve_completed", native_status=dual_status)
            worker_guard()
            require(dual_status == "optimized", "No exact optimized dual point")
            vector = vector_at(dual, 264, Variable)
            require(sum(vector) == -1, "Exact quotient dual normalization")
            require(all(sum(matrix[row][column] * vector[row] for row in range(264) if matrix[row][column]) >= 0
                        for column in range(272)), "Exact quotient dual inequalities")
            kind = "farkas"
        else:
            raise ValueError("No accepted exact primal status: " + status)
        worker_guard()
        verify_inputs()
        require(digest(SOURCE) == source_hash, "Worker source unchanged")
        candidate = {
            "source_sha256": source_hash, "input_sha256": INPUTS,
            "parent_claim_sha256": digest(CLAIM), "worker_claim_sha256": digest(WORKER_CLAIM),
            "candidate_kind": kind, "vector": [[value.numerator, value.denominator] for value in vector],
            "native_statuses": dict(report["native_statuses"]),
            "requires_independent_original_check": True, "fractional_feasibility": None,
        }
        save_new(CANDIDATE, candidate)
        report.update(complete=True, status="EXACT CANDIDATE: original-incidence check pending",
                      candidate_kind=kind, candidate_sha256=digest(CANDIDATE))
    except Exception as error:
        report.update(complete=False, status="UNDECIDED: incomplete bounded attempt", exception=repr(error))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    report.update(cpu_seconds_before_report_write=process_time(), peak_rss_bytes_before_report_write=peak(),
                  wall_seconds_before_report_write=monotonic() - START)
    save_new(WORKER_RESULT, report)
    event("worker_finished", complete=report["complete"])
    return 0 if report["complete"] else 2


def terminate_and_reap(child):
    if child.poll() is None:
        try:
            os.killpg(child.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            child.wait(timeout=0.2)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            try:
                child.wait(timeout=0.5)
            except subprocess.TimeoutExpired:
                # SIGKILL was sent, but exit/reaping was not observed inside
                # the cleanup reserve. Preserve that uncertainty as failure.
                return None
    return child.returncode


def supervise():
    require(not any(path.exists() for path in OUTPUTS), "Preserve the unique fractional LP attempt")
    verify_inputs()
    source_hash = digest(SOURCE)
    report = {"source_sha256": source_hash, "input_sha256": INPUTS,
              "parent_pid": os.getpid(), "complete": False, "fractional_feasibility": None,
              "requires_independent_original_check": True,
              "cpu_budget_seconds": CPU_BUDGET, "rss_budget_bytes": RSS_BUDGET,
              "wall_budget_seconds": WALL_BUDGET, "worker_hard_cpu_seconds": WORKER_HARD_CPU,
              "worker_soft_cpu_seconds": WORKER_SOFT_CPU,
              "parent_cpu_guard_seconds": PARENT_CPU_GUARD,
              "rss_guard_bytes": RSS_GUARD, "wall_guard_seconds": WALL_GUARD,
              "single_worker_shared_budget": True}
    save_new(CLAIM, report)
    child = None
    stop_reason = None
    sampler_peak = 0
    sampled_combined_peak = 0
    try:
        environment = dict(os.environ)
        environment.update(PYTHONOPTIMIZE="0", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                           MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
        with LOG.open("x") as log:
            child = subprocess.Popen([sys.executable, str(SOURCE), "--worker"],
                                     stdout=log, stderr=subprocess.STDOUT,
                                     start_new_session=True, env=environment)
            report["worker_pid"] = child.pid
            while child.poll() is None:
                if monotonic() - START >= WALL_GUARD:
                    stop_reason = "Outer wall guard"
                    break
                if process_time() >= PARENT_CPU_GUARD:
                    stop_reason = "Supervisor CPU reserve guard"
                    break
                # Only ps children have been reaped at this point: the worker
                # was live at the top of this iteration. Do not poll it again
                # until the sampler high-water mark has been recorded.
                try:
                    sampled = subprocess.run(["/bin/ps", "-o", "rss=", "-p", str(child.pid)],
                                             capture_output=True, text=True, timeout=0.2, check=False)
                finally:
                    # subprocess.run reaps a timed-out sampler before raising;
                    # account for that sampler even on an exceptional path.
                    sampler_peak = max(sampler_peak, peak(resource.RUSAGE_CHILDREN))
                fields = sampled.stdout.split()
                if not fields and sampled.returncode in (0, 1):
                    # It may have exited during ps; the next poll observes and
                    # reaps it. A live but unsampleable worker is an error.
                    if child.poll() is None:
                        raise RuntimeError("Live worker RSS unavailable")
                    break
                require(sampled.returncode == 0 and len(fields) == 1 and fields[0].isdigit(),
                        "RSS sampler output")
                sampled_rss = peak() + int(fields[0]) * 1024 + sampler_peak
                sampled_combined_peak = max(sampled_combined_peak, sampled_rss)
                if sampled_rss >= RSS_GUARD:
                    stop_reason = "Combined sampled RSS guard"
                    break
                sleep(0.05)
    except Exception as error:
        stop_reason = "Supervisor exception: " + repr(error)
    finally:
        if child is not None:
            report["worker_exit_code"] = terminate_and_reap(child)
            report["worker_reaped"] = report["worker_exit_code"] is not None
    report["external_stop_reason"] = stop_reason
    report["sampled_combined_peak_rss_bytes"] = sampled_combined_peak
    # At most one sampler runs alongside worker and supervisor. The sum of
    # individual lifetime peaks is a conservative simultaneous-RSS upper bound.
    report["sampler_peak_rss_bytes"] = sampler_peak
    report["combined_peak_rss_upper_bound_bytes"] = peak() + peak(resource.RUSAGE_CHILDREN) + sampler_peak
    report["combined_cpu_seconds_before_report_write"] = process_time() + children_cpu()
    report["wall_seconds_before_report_write"] = monotonic() - START
    report["budget_observation_passed"] = (
        report["combined_peak_rss_upper_bound_bytes"] < RSS_BUDGET
        and report["combined_cpu_seconds_before_report_write"] < CPU_BUDGET
        and report["wall_seconds_before_report_write"] < WALL_BUDGET)
    try:
        verify_inputs()
        require(digest(SOURCE) == source_hash, "Supervisor source unchanged")
        require(child is not None and report["worker_exit_code"] == 0 and stop_reason is None,
                "Normal worker completion without external stop")
        require(report["budget_observation_passed"], "Combined observed resource budget")
        worker_report = json.loads(WORKER_RESULT.read_text())
        candidate = json.loads(CANDIDATE.read_text())
        require(worker_report["complete"] is True and worker_report["source_sha256"] == source_hash
                and worker_report["input_sha256"] == INPUTS
                and worker_report["parent_claim_sha256"] == digest(CLAIM), "Bound completed worker report")
        require(worker_report["candidate_sha256"] == digest(CANDIDATE)
                and candidate["source_sha256"] == source_hash and candidate["input_sha256"] == INPUTS
                and candidate["parent_claim_sha256"] == digest(CLAIM)
                and candidate["worker_claim_sha256"] == digest(WORKER_CLAIM), "Exact candidate frozen bindings")
        report.update(complete=True, status="EXACT CANDIDATE: independent original-incidence check required",
                      candidate_kind=candidate["candidate_kind"], native_statuses=worker_report["native_statuses"],
                      primal_solve_calls=worker_report["primal_solve_calls"], dual_solve_calls=worker_report["dual_solve_calls"])
    except Exception as error:
        report.update(complete=False, status="UNDECIDED: incomplete bounded attempt", acceptance_exception=repr(error))
    report["artifact_sha256"] = {path.name: digest(path) for path in (CLAIM, WORKER_CLAIM, CANDIDATE, WORKER_RESULT, LOG)
                                 if path.exists()}
    save_new(RESULT, report)
    observed = {"complete": report["complete"], "status": report["status"],
                "combined_cpu_seconds_after_report_write": process_time() + children_cpu(),
                "combined_peak_rss_upper_bound_bytes_after_report_write": peak() + peak(resource.RUSAGE_CHILDREN) + sampler_peak,
                "wall_seconds_after_report_write": monotonic() - START}
    final_budget = (observed["combined_cpu_seconds_after_report_write"] < CPU_BUDGET
                    and observed["combined_peak_rss_upper_bound_bytes_after_report_write"] < RSS_BUDGET
                    and observed["wall_seconds_after_report_write"] < WALL_BUDGET)
    observed["final_budget_observation_passed"] = final_budget
    print(json.dumps(observed, sort_keys=True), flush=True)
    return 0 if report["complete"] and final_budget else 2


def main():
    if sys.argv[1:] == ["--run-prepared"]:
        return supervise()
    if sys.argv[1:] == ["--worker"]:
        return worker()
    raise ValueError("Execution requires --run-prepared; no automatic action")


if __name__ == "__main__":
    sys.exit(main())
