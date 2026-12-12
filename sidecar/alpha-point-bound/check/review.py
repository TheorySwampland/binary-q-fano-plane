"""Check the four local builds. Pass --copy to refresh the review PDFs."""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
AUX = ROOT / "tex/.aux"
DESTINATION = ROOT / "output/pdf"
BOUND = json.loads((ROOT / "check/proof.json").read_text())["bound"]

HIDDEN = re.compile(
    r"/(?:Users|home|private/tmp)/|file://|\.codex[0-9]|localhost|"
    r"(?<!\w)t(?:145|155|13y|159)(?!\w)|[A-Za-z0-9._+-]+@[A-Za-z0-9.-]+\.[a-z]+",
    re.IGNORECASE,
)
BAD_LOG = re.compile(
    r"Missing character:|Overfull \\[hv]box|Underfull \\[hv]box|"
    r"(?:Package \S+|LaTeX(?: Font)?|Class \S+) Warning:|^! ",
    re.MULTILINE,
)
MATH_NUMBER = re.compile(r"^\\newlabel\{([^{}]+)\}\{\{([^{}]*)\}", re.MULTILINE)
REFERENCE = re.compile(r"^\\bibcite\{([^{}]+)\}\{([^{}]+)\}", re.MULTILINE)
CITATION = re.compile(r"^\\citation\{([^{}]+)\}", re.MULTILINE)


def read(*args):
    return subprocess.check_output(args, text=True, encoding="utf-8")


def require(ok, tag, detail):
    if not ok:
        raise ValueError(f"{tag}: {detail}")


def inspect(job):
    log = (AUX / f"{job}.log").read_text(errors="replace")
    pdf = AUX / f"{job}.pdf"
    faults = BAD_LOG.findall(log)
    require(not faults and "Output written on " in log, job, faults)
    metadata = read("pdfinfo", pdf)
    xmp = read("pdfinfo", "-meta", pdf)
    urls = read("pdfinfo", "-url", pdf)
    text = read("pdftotext", "-enc", "UTF-8", pdf, "-")
    fields = dict((k, v.strip()) for k, v in re.findall(r"^([^:\n]+):(.*)$", metadata, re.M))
    title = re.search(r"\\newcommand\{\\MetaTitle\}\{([^{}]*)\}",
                      (ROOT / f"tex/{job}.tex").read_text()).group(1)
    require(fields["Title"] == title and not fields.get("Author"), job, "title or author")
    require(fields["Creator"] == "XeLaTeX" and fields["Producer"].startswith("xdvipdfmx"),
            job, "check PDF creator or producer")
    require(not xmp.strip() and not HIDDEN.search(metadata + urls + text), job, "private data or XMP")
    require("??" not in text and "\ufffd" not in text, job, "unresolved reference or bad character")
    normalized = unicodedata.normalize("NFKC", text)
    require(str(BOUND) in normalized and str(127 - BOUND) in normalized, job, "check headline numbers")
    require("α" in normalized, job, "missing alpha")
    pages = int(fields["Pages"])
    require(len(text.rstrip("\f").split("\f")) == pages, job, "inconsistent page count")
    if job.startswith("significance-"):
        require(pages == 2, job, f"note uses {pages} pages")
    fonts = read("pdffonts", pdf).splitlines()[2:]
    for line in fonts:
        # Last columns are embedded, subset, ToUnicode, object number, generation.
        require(line.split()[-5] == "yes", job, f"unembedded font {line.split()[0]}")
    aux = (AUX / f"{job}.aux").read_text()
    labels = MATH_NUMBER.findall(aux)
    citations = CITATION.findall(aux)
    refs = REFERENCE.findall(aux)
    require(len(dict(labels)) == len(labels), job, "duplicate cross-reference")
    require(set(dict(refs)) == set(citations), job, "uncited or missing reference")
    links = set(re.findall(r"Annotation\s+(\S+)", urls))
    require(links and all(url.startswith("https://") for url in links), job, "unexpected link")
    print(f"{job}: {pages} pages, {len(labels)} labels, {len(refs)} references, {len(links)} URLs")
    return labels, refs, links


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--copy", action="store_true")
    args = parser.parse_args()
    reviewed = []
    for role in ("paper", "significance"):
        en, zh = f"{role}-en", f"{role}-zh"
        require(inspect(en) == inspect(zh), role, "different numbering, references or URLs")
        reviewed.extend([en, zh])
    if args.copy:
        DESTINATION.mkdir(parents=True, exist_ok=True)
        for job in reviewed:
            shutil.copyfile(AUX / f"{job}.pdf", DESTINATION / f"{job}.pdf")
    print("Both language pairs agree on numbering, references and external links.")


if __name__ == "__main__":
    main()
