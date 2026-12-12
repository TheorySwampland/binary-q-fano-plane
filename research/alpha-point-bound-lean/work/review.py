"""Read-only consistency checks for the input, distributed sources and saved logs.

This is a provenance and record check. Each proof is checked separately by Lean.
"""

from hashlib import sha1, sha256
from pathlib import Path
import re
from runpy import run_path
import sys
import tarfile


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output"
INPUT = ROOT / "input"
TRURETURING = INPUT / "trureturing"
PAPERLIB = INPUT / "paperlib"
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def require(condition, detail):
    if not condition:
        raise SystemExit(f"failed check: {detail}")


def sources():
    inventory = (ROOT / "work/verification/source.sha256").read_text().splitlines()
    for line in inventory:
        digest, name = line.split("  ", 1)
        require(sha256((OUTPUT / name).read_bytes()).hexdigest() == digest, name)
    print(f"{len(inventory)} files match the output SHA-256 inventory")
    base = INPUT / "source/input/arxiv-2105.00365v1"
    archive = base / "source.tar.gz"
    digest = "dbab222babdc96bffab9bf2b7636f4a8b1607e2784c2d907245a2e308921eaf3"
    require(sha256(archive.read_bytes()).hexdigest() == digest, archive)
    with tarfile.open(archive, "r:gz") as tar:
        for name in ("fano_alpha_point.tex", "fano_alpha_point.bbl"):
            require(tar.extractfile(name).read() == (base / "source" / name).read_bytes(), name)
    print("Kiermaier archive and both files match")

    for name in ("trureturing", "paperlib"):
        require((INPUT / name / "LICENSE").read_bytes() ==
                (OUTPUT / f"LICENSE.{name}").read_bytes(), name)
    blobs = {name: rev for rev, name in
             (s.split() for s in (TRURETURING / "git-blob.txt").read_text().splitlines())}
    require(len(blobs) == 10, "expected ten upstream files")
    files = set()
    for line in (TRURETURING / "SHA256").read_text().splitlines():
        digest, name = line.split()
        current = OUTPUT / name
        files.add(current)
        data = current.read_bytes()
        if current.name == "SpanningFoci.lean":
            data = (TRURETURING / current.name).read_bytes()
            s = current.read_text().splitlines(keepends=True)[2:]
            t = data.decode().splitlines(keepends=True)
            require(len(s) == len(t), "unexpected change of upstream line count")
            pairs = [(a, b) for a, b in zip(s, t, strict=True) if a != b]
            require(len(pairs) == 9 and all(b == "private " + a for a, b in pairs),
                    "expected exactly nine visibility changes")
        require(sha256(data).hexdigest() == digest, name)
        blob = b"blob " + str(len(data)).encode() + b"\0" + data
        require(sha1(blob).hexdigest() == blobs[current.name], current.name)
    require(len(files) == 10 and files == set((OUTPUT / "D5").rglob("*.lean")), "D5 inventory")
    print("10 trureturing sources match both hash lists after reversing the visibility patch")

    target = (OUTPUT / "AlphaPointBound/PaperLib.lean").read_text()
    for name, intervals in (("SubspaceDesign", [(94, 112), (125, 141)]),
                            ("Spread", [(89, 97), (102, 105)])):
        lines = (PAPERLIB / f"{name}.lean").read_text().splitlines()
        for start, end in intervals:
            require("\n".join(lines[start - 1:end]) in target, f"{name} lines {start}–{end}")
    print("4 PaperLib excerpts and 2 upstream licenses match")


def code():
    todo = ["AlphaPointBound"]
    visited = set()
    while todo:
        name = todo.pop()
        if name in visited:
            continue
        visited.add(name)
        source = OUTPUT / Path(*name.split(".")).with_suffix(".lean")
        text = source.read_text()
        for dep in re.findall(r"^import (\S+)", text, re.M):
            if dep.startswith(("D5.", "AlphaPointBound.")):
                todo.append(dep)
            else:
                require(dep == "Init" or dep.startswith("Mathlib."), dep)
    library = [OUTPUT / "AlphaPointBound.lean", *(OUTPUT / "AlphaPointBound").glob("*.lean"),
               *(OUTPUT / "D5").rglob("*.lean")]
    require(visited == {".".join(f.relative_to(OUTPUT).with_suffix("").parts) for f in library},
            "incomplete import closure")
    for src in library + list(OUTPUT.glob("Audit*.lean")) + [OUTPUT / "Upstream.lean"]:
        require(not re.search(r"\b(sorry|admit|native_decide|sorryAx|ofReduceBool|unsafe)\b"
                              r"|^(axiom|opaque)\s|^import .*Challenge", src.read_text(), re.M),
                src.name)
    print(f"{len(visited)} library modules in the root import closure")
    original = [f for f in library if f.parent.name == "AlphaPointBound"
                and f.name != "PaperLib.lean"] + [OUTPUT / "AlphaPointBound.lean"]
    print("Local Lean lines including root, comments and blanks",
          sum(len(f.read_text().splitlines()) for f in original))


def records():
    names = {"Upstream": "upstream-exposed", "Audit": "final", "AuditCode": "code",
             "AuditSection": "section", "AuditBoundary": "boundary"}
    for source in sorted([OUTPUT / "Upstream.lean", *OUTPUT.glob("Audit*.lean")]):
        slug = names.get(source.stem, source.stem.replace("Audit", "bound"))
        saved = (ROOT / "work/verification" / f"{slug}.log").read_text()
        require("error:" not in saved and "sorryAx" not in saved, slug)
        expected = re.findall(r"^#print axioms (\S+)", source.read_text(), re.M)
        actual = re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]", saved, re.M)
        require(len(actual) == len(expected) > 0, slug)
        for short, (full, axioms) in zip(expected, actual, strict=True):
            require(full == short or full.endswith("." + short), short)
            require(set(axioms.split(", ")) <= AXIOMS, full)
        print(f"{source.name} matches {slug}.log ({len(actual)} axiom reports)")


if __name__ == "__main__":
    sources()
    code()
    records()
    if "--pg3" in sys.argv[1:]:
        run_path(str(ROOT / "work/check_pg3.py"))
