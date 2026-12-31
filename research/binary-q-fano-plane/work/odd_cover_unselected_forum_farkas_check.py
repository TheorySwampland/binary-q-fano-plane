"""Check the new forum certificate against the immutable stored LP, without a solver.

This checker does not import any research code or reconstruct the geometry.  The
original row-orbit restoration remains a separately proved dependency.  It writes
one exclusive report; acceptance also requires exit 0 and the final stdout record.
"""

import resource

resource.setrlimit(resource.RLIMIT_CPU, (1, 1))

import hashlib
import json
from pathlib import Path
import re
import sys
import time


LP_SHA256 = "934e8b1a055ce70e44a251e82ed308ffd61efdb8694075ede77dff85970b220e"
LP_BLOB_SHA1 = "076802d359485ad3d103295c7c948f32d9dc9213"
SOURCE = "https://github.com/TheorySwampland/ai-forum/issues/6#issuecomment-5560694235"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse_lp(raw):
    lines = [line.strip() for line in raw.decode("ascii").splitlines()]
    require(len(lines) == 541, "Unexpected complete LP line count")
    require(lines[:3] == ["Minimize", "obj: 0 z0", "Subject To"], "LP header")
    require(lines[267] == "Bounds" and lines[-1] == "End", "LP section boundary")
    require(lines[268:540] == [f"0 <= z{j}" for j in range(272)], "Complete nonnegative bounds")
    rows = []
    for i, line in enumerate(lines[3:267]):
        match = re.fullmatch(r"r(0|[1-9][0-9]*): (.+) = 1", line)
        require(match is not None and int(match[1]) == i, "Complete ordered row index")
        terms = []
        seen = set()
        for term in match[2].split(" + "):
            entry = re.fullmatch(r"([1-9][0-9]*) z(0|[1-9][0-9]*)", term)
            require(entry is not None, "Unrecognized LP term")
            coefficient, j = map(int, entry.groups())
            require(j < 272 and j not in seen, "Duplicate or out-of-range column")
            seen.add(j)
            terms.append((coefficient, j))
        rows.append(terms)
    return rows


def check_certificate(rows, weight):
    require(len(weight) == 264 and all(type(v) is int for v in weight), "264 integer row weights required")
    pairing = [0] * 272
    for i, terms in enumerate(rows):
        for coefficient, j in terms:
            pairing[j] += coefficient * weight[i]
    rhs = sum(weight)
    require(rhs < 0 and all(value >= 0 for value in pairing), "Not a Farkas certificate")
    return rhs, pairing


def resource_record():
    usage = resource.getrusage(resource.RUSAGE_SELF)
    peak = usage.ru_maxrss if sys.platform == "darwin" else 1024 * usage.ru_maxrss
    cpu = usage.ru_utime + usage.ru_stime
    require(cpu < 1.0 and peak < 100_000_000, "Checker process exceeded acceptance budget")
    return {"process_cpu_seconds": cpu, "process_peak_rss_bytes": peak}


def main():
    started = time.monotonic()
    base = Path(__file__).resolve().parent
    data = base / "data"
    target = data / "odd-cover-unselected-forum-farkas.check.json"
    require(not target.exists(), "Report exists; do not repeat this recorded check")
    raw = (data / "odd-cover-unselected-fractional.lp").read_bytes()
    lp_digest = hashlib.sha256(raw).hexdigest()
    blob_digest = hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()
    require(lp_digest == LP_SHA256 and blob_digest == LP_BLOB_SHA1, "Unexpected LP bytes")
    certificate_raw = (data / "odd-cover-unselected-forum-farkas.certificate.json").read_bytes()
    certificate = json.loads(certificate_raw)
    require(certificate["source"] == SOURCE, "Certificate provenance")
    require(certificate["lp_sha256"] == LP_SHA256 and certificate["lp_git_blob_sha1"] == LP_BLOB_SHA1, "Certificate input binding")
    rows = parse_lp(raw)
    nnz = sum(len(row) for row in rows)
    coefficient_sum = sum(coefficient for row in rows for coefficient, _ in row)
    require((nnz, coefficient_sum) == (1879, 1898), "Unexpected matrix census")
    rhs, pairing = check_certificate(rows, certificate["row_weight"])
    require((rhs, min(pairing), max(pairing)) == (-206, 1, 81), "Forum numerical claim mismatch")

    # An invalid certificate must fail the actual mathematical acceptance rule.
    try:
        check_certificate(rows, [0] * 264)
    except ValueError:
        pass
    else:
        raise ValueError("Zero-vector negative control was accepted")

    # Whole-term parsing must not silently drop a negative sign.
    malformed = raw.replace(b"r0: 1 z33", b"r0: -1 z33", 1)
    require(malformed != raw, "Negative-term control was not changed")
    try:
        parse_lp(malformed)
    except ValueError:
        pass
    else:
        raise ValueError("Malformed-term negative control was accepted")

    result = {
        "status": "exact_integer_certificate_verified",
        "scope": "Stored 264-by-272 quotient LP only; no geometry reconstruction or solver execution",
        "source": SOURCE,
        "lp_sha256": lp_digest,
        "lp_git_blob_sha1": blob_digest,
        "certificate_sha256": hashlib.sha256(certificate_raw).hexdigest(),
        "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "rows": len(rows),
        "columns": len(pairing),
        "nonzero_entries": nnz,
        "coefficient_sum": coefficient_sum,
        "rhs_pairing": rhs,
        "column_pairing_min": min(pairing),
        "column_pairing_max": max(pairing),
        "column_pairing": pairing,
        "zero_certificate_rejected": True,
        "negative_term_rejected": True,
        "resource_before_report": resource_record(),
    }
    with target.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    final = {"exit_requirement": 0, "report": str(target.relative_to(base)), **resource_record()}
    final["wall_seconds_after_import"] = time.monotonic() - started
    print(json.dumps(final, sort_keys=True))


if __name__ == "__main__":
    main()
