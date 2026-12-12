"""Serial replay using the Mathlib checkout locked by lake-manifest.json."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
LIB = Path(".lake/build/lib/lean")
OVERLAY = Path(".lake/overlay")
IMPORT = re.compile(r"^(?:(?:public|private|meta) )*import ([\w.]+)", re.M)


def out(*cmd):
    return subprocess.check_output(cmd, text=True).strip()


def require(ok, why):
    if not ok:
        raise SystemExit(why)


def checkout(mathlib, readonly):
    """Use all nine checkouts by path, rejecting a revision mismatch."""
    packages = []
    for item in json.loads(Path("lake-manifest.json").read_text())["packages"]:
        name = item["name"]
        src = mathlib if name == "mathlib" else mathlib / ".lake/packages" / name
        require((src / item["configFile"]).is_file(), f"missing dependency {src}")
        rev = out("git", "-C", src, "rev-parse", "HEAD")
        require(rev == item["rev"], f"wrong {name} revision {rev}")
        fields = ("name", "scope", "inherited", "configFile", "manifestFile")
        packages.append(dict({k: item[k] for k in fields}, type="path", dir=str(src)))
    path = Path(".lake/package-overrides.json")
    config = {"schemaVersion": "1.2.0", "packages": packages}
    if path.exists():
        require(json.loads(path.read_text()) == config, f"incompatible {path}")
    elif not readonly:
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(config, indent=2) + "\n")
    else:
        require(False, f"create {path} with a build first")


def relative(name, ext):
    return Path(*name.split(".")).with_suffix(ext)


def symlink_cache(src, dest, missing):
    """Only the directories on the way to a local object file need copying."""
    require(not dest.is_symlink(), f"refusing to write through {dest}")
    dest.mkdir(parents=True, exist_ok=True)
    for entry in src.iterdir():
        target = dest / entry.name
        parts = [p.relative_to(entry.name) for p in missing if p.parts[0] == entry.name]
        if parts:
            symlink_cache(entry, target, parts)
        elif not target.exists():
            target.symlink_to(entry, target_is_directory=entry.is_dir())


def plan(mathlib, target):
    # Every import in this project occupies one line. Stop at cached Mathlib objects.
    seen = set()
    building = set()
    order = []
    holes = []

    def visit(name):
        if name in seen:
            return
        seen.add(name)
        external = name.startswith("Mathlib.")
        root = mathlib if external else Path(".")
        obj = relative(name, ".olean")
        if external and (mathlib / LIB / obj).exists():
            return
        if external:
            holes.append(obj.relative_to("Mathlib"))
        source = root / relative(name, ".lean")
        dest = (OVERLAY if external else LIB) / obj
        deps = IMPORT.findall(source.read_text())
        sources = [source, Path("lean-toolchain"), Path("lake-manifest.json")]
        for dep in deps:
            if dep.startswith(("D5.", "AlphaPointBound.", "Mathlib.")):
                visit(dep)
                if not dep.startswith("Mathlib."):
                    sources.append(LIB / relative(dep, ".olean"))
        if (not dest.exists() or building.intersection(deps)
                or any(f.stat().st_mtime_ns > dest.stat().st_mtime_ns for f in sources)):
            building.add(name)
            order.append((root, source, dest))

    visit(target)
    return order, holes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mathlib", type=Path, required=True,
                        help="local Mathlib Git checkout with dependencies and cached oleans")
    parser.add_argument("--target", default="AlphaPointBound", help="root module to compile")
    parser.add_argument("--audit", action="append", default=[], metavar="AuditNN.lean",
                        help="import an audit file after a successful build, repeatable")
    parser.add_argument("--import-only", action="store_true", help="use existing object files")
    parser.add_argument("--plan", action="store_true", help="print incremental build order only")
    parser.add_argument("--kernel", action="store_true",
                        help="also run leanchecker over both local libraries")
    args = parser.parse_args()
    mathlib = args.mathlib.resolve()
    os.chdir(ROOT)
    os.environ["LEAN_NUM_THREADS"] = "1"
    require(re.fullmatch(r"(?:AlphaPointBound|D5)(?:\.\w+)*", args.target), "invalid module")
    for audit in args.audit:
        require(re.fullmatch(r"(?:Audit\w*|Upstream)\.lean", audit)
                and Path(audit).is_file(), f"unknown audit {audit}")
    order, holes = plan(mathlib, args.target) if not args.import_only else ([], [])
    if args.plan:
        for _, source, _ in order:
            print(source)
        return
    checkout(mathlib, args.import_only)
    require("eb6cafb7290e8bd5f2937522d8d804f58f02bafc" in out("lean", "--version"),
            "wrong Lean revision")
    if holes:
        require(not OVERLAY.is_symlink(), f"refusing to write through {OVERLAY}")
        symlink_cache(mathlib / LIB / "Mathlib", OVERLAY / "Mathlib", holes)
    os.environ["LEAN_PATH"] = str(OVERLAY.resolve()) + os.pathsep + out(
        "lake", "env", "printenv", "LEAN_PATH")
    for root, src, dest in order:
        print("Compiling", src, flush=True)
        require(dest.resolve().is_relative_to(ROOT / ".lake"), f"nonlocal object {dest}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        require(not dest.is_symlink(), f"refusing to overwrite {dest}")
        subprocess.run(["lean", "-j1", "-R", root, "-o", dest, src], check=True)
    for audit in args.audit:
        subprocess.run(["lean", "-j1", audit], check=True)
    if args.kernel:
        subprocess.run(["leanchecker", "-v", "D5", "AlphaPointBound"], check=True)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
