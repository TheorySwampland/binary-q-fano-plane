# Independent review of the full-model CLI runner

The current [runner](global_cover_cli_search.py), SHA-256 `339bdc8193ebb7d70236149ed05361edf504e9bdba10fa9b58e9c9b9268cff1a`, passes this review. The review covers the complete extended-DIMACS input, CLI reporting and validation branches, the actual initialization probe's diagnostic correction, the linked formal-run gate, and a subsequent read-only audit of the completed formal result. The review itself never launched a solver.

The final [independent checker](data/global-cover-cli-review.py) and [retained report](data/global-cover-cli-review.json) record the actual checks and hashes. The checker source hash is `6e4030d05a9069fe6c5dcbe535bc12cf525624c63ac2b08869fcb5e667d6323e`. Its retained execution used 0.831211 CPU seconds and 103612416 bytes peak resident memory, with a three-second soft CPU limit. The executable covers the runner and preflight; the later formal-result comparison is recorded separately in the report's `formal_result_review` field.

## Input and validation

The checker compared the extended input directly with the already reviewed three-block cut model. Its ordinary CNF body is byte-for-byte identical to all 180347 source clauses. The appended 2667 positive-literal `x` rows match every source XOR row in order and retain right side one. The extended header is exactly `p cnf 35419 183014`.

Fresh isolated fixtures use a fake monitor that creates specified logs and output dumps. Each fixture checks the emitted CLI command, including one thread, explicit matrix caps, disabled Gaussian auto-disabling, and the probe's one-second and one-conflict settings. No fixture invokes the native executable. The actual prepared source, input and binary hashes are checked before the fixture tests; the already checked input is cached during these isolated branches.

The UNKNOWN branch makes no existence or nonexistence claim. A complete but invalid SAT assignment with all 35419 variables false is rejected by the original-input check, while its raw dump remains unchanged and no candidate is saved. Read-through confirms that valid-looking assignments must contain exactly one signed value for every variable, satisfy all ordinary clauses and all XOR rows, select exactly 381 original plane variables, and pass `verify_blocks(..., include_sections=True)`. That geometric verification executes after the monitored native process has exited. An existing candidate file blocks a new invocation before any monitor is called.

## Actual probe and diagnostic correction

The actual [probe log](data/global-cover-cli-probe.log) has one matrix-initialization round. It identifies matrix 0 as good, prints the shape `2646 x11178` on the following line, reports `Using 1 matrices`, and then explicitly initializes matrix 0. It ends with `s INDETERMINATE`. The result records return code 15, no monitor stop, a reaped child, and 0.126 seconds elapsed wall time.

These observations establish successful initialization of the intended coverage matrix. The probe's recorded search-time elimination-call count is zero; this short probe does not establish useful Gaussian propagation during a longer search.

The original parser required at least one space after `x`, so it missed the five-digit column count's unpadded form. The current parser accepts either `x11178` or `x 11178`, and only matches selected and initialized matrix IDs within the first initialization round. Isolated checks confirm both spacing forms, rejection when the epoch marker is absent, and rejection of an apparent match created by reusing an ID in a later round.

The [executed runner snapshot](data/global-cover-cli-probe.runner-before-diagnostic-fix.py) has SHA-256 `f0d57782d74da1a4aaac3e78a4234c6fe565dd79dec81bba2a60d23368d5d894`, exactly the source hash in the unchanged probe configuration. The [raw result](data/global-cover-cli-probe.raw-result.json) preserves the initial false diagnostic. The [corrected result](data/global-cover-cli-probe.result.json) adds explicit diagnostic-amendment metadata naming the raw-result, log, old-runner and corrected-parser hashes.

The checker verified all four amendment hashes, reproduced the corrected diagnostic from the same log, and compared raw and corrected results. Exactly three top-level fields differ: `coverage_matrix_initialized`, `gaussian_activity`, and the added `diagnostic_amendment`. Every native statistic, command, status and configuration reference remains unchanged. This is postprocessing of the same probe, with no repeated native run.

## Formal-run gate

The actual [formal configuration](data/global-cover-cli-45.run-config.json) passed the current runner's read-only checks. It fixes a 45-second native limit, 50-second outer budget, no conflict cap, one thread, the reviewed extended input, current source hashes and the corrected probe-result hash. Preparing or checking this configuration does not start the formal run.

The gate links the corrected probe result back to its exact run configuration, rechecks its inputs, dependencies and executable, and compares the source-encoding hash, extended-input hash, binary hash, matrix caps, auto-disabling setting and thread count with the formal configuration. Isolated fixtures reject an uninitialized probe, a wrong result-to-configuration hash, and differing matrix caps; the fully linked case passes.

The historical-source exception is limited to the completed preflight prefix and the runner's own filename. Its archived source must still match the old configuration's exact hash. Every other dependency is checked normally. The formal run's own runner hash must match the current source. Further isolated checks confirm that using the old runner hash for the formal configuration is rejected, and corrupting the preflight snapshot is also rejected.

## Completed formal result

The [formal log](data/global-cover-cli-45.log), [result](data/global-cover-cli-45.result.json), [Gaussian diagnostic](data/global-cover-cli-45.gaussian-diagnostic.json) and [termination record](data/global-cover-cli-45.termination.json) agree. Their referenced log, result and configuration hashes were checked, as was every original log line copied into the diagnostic.

The three initialization rounds start at log lines 23, 8542 and 9678. The first round selects and initializes the intended `2646 x11178` matrix. Its runtime statistics at lines 619–637 remain in that same round and show reduced size `2031 x11178`, `elim called: 281K`, `num_props: 40K` and `num_conflicts: 12232`. This confirms actual Gaussian inference on the target coverage matrix, without combining reused IDs from different rounds. The `K` values remain literal abbreviations and are not treated as exact integers.

The formal result is UNKNOWN, with native return code 15 and no monitor stop. It records 45.615 seconds elapsed wall time, native thread time printed as `45.39`, and 46.087491 seconds of child CPU including the process sampler. Sampled combined peak RSS is 367919104 bytes; the separate-process peak sum is a conservative 403488768-byte bound. The termination record confirms the worker was reaped and both recorded PIDs were absent. No candidate or validation artifact was produced.

The running-result statements in [the three-block model](global-cover-cut.md) match these records. The initialization probe's zero elimination-call count concerns search-time calls; the formal run supplies separate positive runtime evidence. Neither run produced a construction or a checked nonexistence proof. This followup only inspected existing evidence and did not repeat a solver, rank calculation or geometric computation.

## Reproduction

Run from the repository root with a fresh output filename:

```sh
UV_CACHE_DIR=/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/data/global-cover-cli-review.py /tmp/global-cover-cli-review-replay.json
```

The checker refuses to overwrite its output. It expects the exact reviewed source and retained probe artifacts. It reproduces the executable runner/preflight audit, while the later formal-result comparison is documented separately above. It creates only isolated temporary fixtures and its requested report; it neither modifies the reviewed input or configuration nor launches the native solver.
