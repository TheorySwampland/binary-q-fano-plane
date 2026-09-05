# Independent review of the prescribed-section runner

The prepared [runner](odd_cover_section_run.py), SHA-256 `026048f7a8f037657b97ffb9f4dd7e6c6272832f9b1ffe97eda442e8ddab9065`, and [configuration](data/odd-cover-section.run-config.json), SHA-256 `31e0a2938999f05501b20ac3b30c045e53cc458c7d89c4f18335111f5dd344e1`, pass review for the separately authorized single attempt. This review did not launch a solver, checker binary or other child process. The [retained report](data/odd-cover-section-run-review.json) and [isolated checker](data/odd-cover-section-run-review.py) record the audit. The checker used 0.039868 CPU seconds with a one-second soft CPU limit; its source hash is `8c419d64be591615369a4c8ea0cc88e9f620a855f849e962cf8076d3be1a8aef`.

The [separate encoding review](odd-cover-section-review.md) establishes the model's meaning. A verified satisfying assignment here supplies a six-dimensional 45-plane regular section containing the specified fourteen planes and excluding \(B\). A checked unsatisfiability certificate excludes precisely that local condition. Its implication for a distance-30 repair is conditional on the separately reviewed template reduction. Neither branch by itself establishes a global binary \(q\)-Fano design.

## Input and invocation

The actual configuration names every consumed source, the four prepared input files, and both installed binaries. The checker compared these source and input paths with the paths used by the live module, checked all hashes and byte counts, and checked the exact CLI argument lists. All reserved output paths were absent at this pre-execution audit.

The installed CaDiCaL binary's embedded usage strings identify `-t <sec>` as a wall-clock limit, `-w <sol>` as competition-format result/witness output, and the second positional argument as the DRAT file. The installed DRAT-trim binary's strings confirm its input/proof argument order, `-t <lim>` and `s VERIFIED` status. These were read as binary data; neither binary was invoked, including for help.

Default invocation calls only preparation. The explicit run path checks all existing reserved outputs, then creates its persistent claim with exclusive file creation. Two simultaneous invocations cannot both acquire that claim, and a completed or interrupted attempt leaves evidence that prevents another attempt at the same prefix. There is no retry loop. The prepared command makes one ten-second CaDiCaL call. Only return code 20 with no recorded external stop and an existing proof permits one separate ten-second DRAT-trim call.

## Resource and cleanup

The monitor uses an RSS stop threshold of 285000000 bytes, a recorded total memory budget of 300000000 bytes, a proof-file stop threshold of 50000000 bytes, and a nominal half-second sampling interval. The RSS and proof checks are sampled stopping mechanisms; they are not operating-system hard limits and can overshoot. The 300000000-byte value is budget metadata, while 285000000 is the value actually used in the RSS comparison.

Each stage has a 14-second watchdog stop, a 14.5-second supervisor alarm, and a stated 15-second outer budget reserving cleanup time. The final child wait is deliberately unconditional after termination, so the outer budget is a target rather than a strict mathematical upper bound on shutdown time.

The proof-size exception inherits from `RuntimeError`, so the monitor's ordinary sampling-error catch does not swallow it. Once a child has launched, the ordinary proof-size exception path runs the monitor's `BaseException` handler and `finally` cleanup, terminates and reaps the child, and writes the terminal heartbeat before propagating. The CLI adapter restores time constants, alarm and signal handler. The wrapper then records `proof_size_limit` and restores its sampler and both memory constants in its own `finally`. A separate reviewer independently traced these three layers and checked that they modify the same shared memory constants.

An isolated fake monitor exercises the normal and proof-threshold branches and checks shared-state restoration, the corrected stop reason, and retained reap evidence. It does not substitute for the static audit of real process cleanup. One rare overlap remains: the supervisor alarm can interrupt final cleanup of a preceding proof exception. The cleanup's inner `finally` still kills and reaps the direct child, but the final heartbeat update may be skipped. Reading that earlier heartbeat can then produce an incomplete result. This does not authorize a repeated solve or produce a false mathematical certificate, but the wrapper cannot promise a complete termination record for every possible asynchronous interruption.

## Result validation

The isolated checker disables `subprocess.Popen` before importing the wrapper. Its fake stages cover UNKNOWN, externally stopped UNSAT, and five checker-result combinations. Certification occurs only for checker code zero, no stop reason, and an exact `s VERIFIED` line. `s NOT VERIFIED`, extra trailing text, a nonzero code and an external stop all fail. Every fixture also confirms that the persistent claim and outputs reject a second invocation before a fake stage can run.

The real UNSAT branch checks the sources and prepared inputs before checking, binds the proof file by path, byte count and SHA-256, then checks that the proof is unchanged and rechecks the configuration afterward. The certification flag is set only after these checks and the exact status test. An exception records an incomplete run without a mathematical conclusion.

The SAT branch preserves the native model and calls the pinned generator after another configuration check. The [encoding review](odd-cover-section-review.md) separately examined that verifier: every original CNF clause must have a true assigned literal, and the selected planes must independently pass dimension, uniqueness, forced-plane, excluded-plane, point-degree and line-packing checks. The wrapper fixture supplies a fake SAT model to this actual original-CNF verifier; it is rejected, the raw model remains unchanged, and no candidate appears. No positive local witness was invented for testing, so acceptance of a real satisfying assignment remains subject to those actual checks when one is available.

## Reproduction

The retained checker audits the untouched prepared state and refuses a preflight with any native output already present. From the repository root, before the separately authorized attempt and with a fresh report path, its invocation is:

```sh
UV_CACHE_DIR=/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/data/odd-cover-section-run-review.py /tmp/odd-cover-section-run-review-replay.json
```

After native execution, keep the original outputs. The preflight's no-output check is intentionally no longer expected to pass; its retained report identifies the exact state reviewed before that execution. The checker creates only isolated temporary fixtures and its requested report. The preceding sections concern that preflight; the completed native result received the separate read-only audit below.

## Completed result

The actual [run result](data/odd-cover-section.run-result.json), [stage result](data/odd-cover-section-solve.result.json), [heartbeat](data/odd-cover-section-solve.heartbeat.json), [log](data/odd-cover-section-solve.log), [claim](data/odd-cover-section.run-started.json) and [termination record](data/odd-cover-section.termination.json) pass the completed-result review. This later audit used 0.024009 CPU seconds and did not launch a solver or checker. Its checks and hashes are retained in the report's `completed_run_review` field.

The result is **UNKNOWN**: native return code zero, no external stop, one solver invocation and zero checker invocations. The model file consists exactly of `c UNKNOWN` followed by a newline. The partial DRAT file contains 31759731 bytes; it was not checked and is not an unsatisfiability certificate. No candidate, validation or checker output exists, and both the local-nonexistence and complete-global-design flags remain false. The claim's zero invocation counts describe the state before launch; the completed result's counts describe the actual attempt.

The audit rechecked all configured source, input and binary hashes, plus every one of the six output hashes bound by the final result. It compared every heartbeat field with the stage result and the complete stage object with the top-level result. The configuration hash, scope and starting timestamp agree with the persistent claim. The log contains one solver banner and one parse of the expected `p cnf 20295 199851` header, records the ten-second native wall-clock limit, and ends with `c exit 0`. Its seven recorded statistics agree exactly with the result, including 142100 conflicts and 92284706 propagations.

The wrapper records 10.021165334001125 seconds wall time, 0.038458 seconds supervisor CPU and 10.118988 seconds child CPU including the `ps` samplers. The sampled combined peak RSS is 92307456 bytes; the conservative sum of separate process high-water marks is 92340224 bytes. Both remain below the 285000000-byte sampled stop threshold. The largest sampled proof size is 29188096 bytes and the final size is 31759731, below the 50000000-byte proof threshold. No proof-size stop was triggered, and shared settings were restored.

The heartbeat records that solver PID 35851 was reaped. Root's retained post-completion `ps` check at `2026-09-05T22:07:49.081955+00:00` reports exit code one, empty stdout and stderr, and absence of both solver PID 35851 and supervisor PID 35849. This audit read that recorded check and verified its links to the exact result and log; it did not repeat the process query. The termination record agrees on both invocation counts and the UNKNOWN outcome.

The final run-result SHA-256 is `1f57367c0c01fa44fd77c0898a4266ab8b62442cddb5935c6fad272073455f8f`; the log hash is `013f981ebbc3e09762f698d16007f0299f3e46deeb1616681cc69c55ebe3c488`; the termination-record hash is `d7992e9b0be282fc200b7524443052f2d9ac94584860c42010acc1bf5f69a15b`. These records support freezing this completed single attempt. They provide no exclusion or construction for the local section, the repair problem or the global design.
