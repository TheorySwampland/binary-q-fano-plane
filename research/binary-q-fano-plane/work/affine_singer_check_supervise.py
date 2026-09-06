#!/usr/bin/env python3
"""Run the independent Singer checker once and record its complete wait4 usage.

This supervisor performs no mathematical search or verification. It was added
after the producer's time(1) monitor failed at a sandboxed sysctl call. It never
reruns the producer and does not repair or accept that failed invocation.
The child CPU/RSS sample includes interpreter startup, stdout, and shutdown;
uv and this supervisor's own resource use are outside that child measurement.
"""

import json
import os
from pathlib import Path
import sys
import tempfile
import time


def main():
    if sys.platform != "darwin" and not sys.platform.startswith("linux"):
        raise RuntimeError("unsupported peak RSS units")
    directory = Path(__file__).resolve().parent
    checker = directory / "affine_singer_orbit_result_check.py"
    report_path = directory / "data" / "affine-singer-orbit-search.check.json"
    execution_path = directory / "data" / "affine-singer-orbit-check.execution.json"
    # Existing evidence prevents another execution, even if it was incomplete.
    if report_path.exists() or execution_path.exists():
        raise FileExistsError("checker evidence already exists; no retry permitted")
    command = [sys.executable, str(checker)]
    started_utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    started = time.monotonic()
    with tempfile.TemporaryFile(mode="w+b") as output, tempfile.TemporaryFile(mode="w+b") as error:
        pid = os.fork()
        if pid == 0:
            try:
                os.dup2(output.fileno(), 1)
                os.dup2(error.fileno(), 2)
                os.execv(command[0], command)
            except BaseException as failure:
                os.write(2, ("child launch failed: " + repr(failure) + "\n").encode())
                os._exit(127)
        while True:
            try:
                waited_pid, wait_status, usage = os.wait4(pid, 0)
                break
            except InterruptedError:
                continue
        finished = time.monotonic()
        if waited_pid != pid:
            raise RuntimeError("unexpected child identity")
        output.seek(0)
        error.seek(0)
        stdout = output.read().decode("utf-8")
        stderr = error.read().decode("utf-8")
    exit_code = os.waitstatus_to_exitcode(wait_status)
    cpu = float(usage.ru_utime + usage.ru_stime)
    rss = int(usage.ru_maxrss) * (1 if sys.platform == "darwin" else 1024)
    resource_pass = 0 <= cpu < 1.0 and 0 <= rss < 100_000_000
    try:
        summary = json.loads(stdout)
    except (ValueError, TypeError):
        summary = None
    accepted = (exit_code == 0 and resource_pass and stderr == ""
                and isinstance(summary, dict)
                and summary.get("accepted") is True
                and summary.get("mathematical_pass") is True
                and summary.get("exit_code") == 0)
    record = {
        "schema": "affine-singer-orbit-check-execution-v1",
        "started_utc": started_utc,
        "command": command,
        "child_pid": pid,
        "raw_wait_status": wait_status,
        "exit_code": exit_code,
        "stdout": stdout,
        "stderr": stderr,
        "resource_usage": {
            "user_cpu_seconds": float(usage.ru_utime),
            "system_cpu_seconds": float(usage.ru_stime),
            "total_cpu_seconds": cpu,
            "peak_rss_bytes": rss,
            "elapsed_wall_seconds": finished - started,
        },
        "resource_scope": "CPU/RSS: complete checker child including startup and shutdown; excludes uv and supervisor",
        "elapsed_wall_scope": "supervisor before temporary-file creation through wait4 return",
        "resource_source": "os.wait4",
        "resource_pass": resource_pass,
        "accepted": accepted,
        "producer_invocation_accepted": False,
        "producer_monitor_failure": "time -l returned 1: sysctl kern.clockrate: Operation not permitted",
        "producer_not_rerun": True,
    }
    with execution_path.open("x", encoding="utf-8") as handle:
        json.dump(record, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write("\n")
    print(json.dumps(record, ensure_ascii=False, allow_nan=False), flush=True)
    return 0 if accepted else 1


if __name__ == "__main__":
    raise SystemExit(main())
