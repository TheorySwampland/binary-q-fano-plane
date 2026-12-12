"""Assemble a local, history-free review copy from a locked proof tree.

Run under the sidecar with uv run --no-project python check/bundle.py.
This command never checks out another branch, builds Lean, or uses the network.
"""

from hashlib import sha256
from pathlib import Path, PurePosixPath
import json
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
PROOF = "research/alpha-point-bound-lean/output"
LOCK = json.loads((ROOT / "check/proof.json").read_text(encoding="utf-8"))
PREFIX = "alpha-point-bound/"
OUTPUT = ROOT / "output/alpha-point-bound.zip"
TARGETS = ("paper-en", "paper-zh", "significance-en", "significance-zh")


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", REPO, *args])


def read_inside(path):
    if not path.is_file() or path.is_symlink() or ROOT not in path.resolve().parents:
        raise ValueError(f"Not a local regular file: {path.name}")
    return path.read_bytes()


def locked_proof():
    rev = LOCK["commit"]
    if not re.fullmatch("[0-9a-f]{40}", rev):
        raise ValueError("Expected a full local commit ID")
    tree = git("rev-parse", f"{rev}:{PROOF}").decode("ascii").strip()
    if tree != LOCK["tree"]:
        raise ValueError("The proof tree differs from the lock file")
    entries = {}
    root_files = {
        "lean-toolchain", "lake-manifest.json", "lakefile.toml",
        "LICENSE.paperlib", "LICENSE.trureturing", "ORIGIN.md",
    }
    for row in git("ls-tree", "-rz", tree).split(b"\0"):
        if not row:
            continue
        header, raw_name = row.split(b"\t", 1)
        mode, kind, oid = header.decode("ascii").split(" ")
        name = raw_name.decode("utf-8")
        rel = PurePosixPath(name)
        if mode not in {"100644", "100755"} or kind != "blob":
            raise ValueError(f"Unexpected tree entry: {name}")
        support = {
            "license/Cli", "license/Dependency", "license/Lean", "license/Mathlib",
            "script/replay.py",
        }
        if name in root_files or name in support or (
            rel.suffix == ".lean" and
            (len(rel.parts) == 1 or rel.parts[0] in {"D5", "AlphaPointBound"})
        ):
            entries[f"lean/{name}"] = oid
    for required in root_files | {"AlphaPointBound.lean", f"Audit{LOCK['bound']}.lean"}:
        if f"lean/{required}" not in entries:
            raise ValueError(f"Missing proof component: {required}")
    response = subprocess.run(
        ["git", "--no-optional-locks", "-C", REPO, "cat-file", "--batch"],
        input="".join(f"{oid}\n" for oid in entries.values()).encode("ascii"),
        stdout=subprocess.PIPE, check=True,
    ).stdout
    result = {}
    pos = 0
    for name, oid in entries.items():
        end = response.index(b"\n", pos)
        actual, kind, size = response[pos:end].decode("ascii").split(" ")
        if (actual, kind) != (oid, "blob"):
            raise ValueError("Git returned an unexpected object")
        pos = end + 1
        result[name] = response[pos:pos + int(size)]
        pos += int(size) + 1
    if pos != len(response):
        raise ValueError("Incomplete batch read")
    return result


def prepare():
    files = locked_proof()
    for doc in ("README.md", "MAP.md"):
        files[doc] = read_inside(ROOT / "release" / doc)
    for name in ("Statement.lean", "spread.py", "arithmetic.py"):
        files[f"check/{name}"] = read_inside(ROOT / "check" / name)
    for path in (ROOT / "tex").rglob("*.tex"):
        if not any(part.startswith(".") for part in path.relative_to(ROOT).parts):
            files[path.relative_to(ROOT).as_posix()] = read_inside(path)
    for name in TARGETS:
        pdf = f"output/pdf/{name}.pdf"
        files[pdf] = read_inside(ROOT / pdf)
        if files[pdf] != read_inside(ROOT / f"tex/.aux/{name}.pdf"):
            raise ValueError(f"Review PDF differs from latest local build: {name}")
    # Public sources use the stock amsthm branch, dropping the optional local package.
    thm = files["tex/theorem.tex"].decode("utf-8")
    body = thm.split("\n}{%\n", 1)[1]
    portable, localization = body.split("\n}\n\\ifChinese", 1)
    files["tex/theorem.tex"] = (portable + "\n\\ifChinese" + localization).encode()
    threshold = f"binary_q_fano_{LOCK['bound']}"
    for path in ("check/Statement.lean", "MAP.md", "README.md",
                 f"lean/AlphaPointBound/Bound{LOCK['bound']}.lean"):
        if threshold.encode("ascii") not in files[path]:
            raise ValueError(f"Theorem version mismatch in {path}")
    for name, data in files.items():
        if name.endswith(".md"):
            for href in re.findall(r"\]\(([^)\s]+)\)", data.decode("utf-8")):
                link = href.partition("#")[0]
                if not link or link.startswith("https://"):
                    continue
                target = str(PurePosixPath(name).parent / link)
                if target not in files and not any(k.startswith(target + "/") for k in files):
                    raise ValueError(f"Broken link in {name}: {href}")
        if name.endswith(".pdf"):
            continue
        txt = data.decode("utf-8")
        if re.search(r"/(?:Users|home|private/tmp)/|file://|\.codex\d|localhost|(?<!\w)t(?:145|155|13y|159)(?!\w)", txt):
            raise ValueError(f"Review nonpublic data in {name}")
        if name.endswith(".lean") and re.search(r"^\s*(?:axiom |sorry\b|admit\b)|\bnative_decide\b", txt, re.M):
            raise ValueError(f"Check proof dependency in {name}")
    files["SHA256SUMS"] = "".join(
        f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())
    ).encode("utf-8")
    return files


def main():
    entries = prepare()
    with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(PREFIX + name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(OUTPUT) as archive:
        if archive.testzip() is not None or len(archive.infolist()) != len(entries):
            raise ValueError("ZIP validation failed")
        for name, data in entries.items():
            if archive.read(PREFIX + name) != data:
                raise ValueError(name)
    print(f"{OUTPUT.name}: {len(entries)} files, {sum(k.endswith('.lean') for k in entries)} Lean sources")
    print(f"SHA-256 {sha256(OUTPUT.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
