"""The Doer's honest-option mark, by cell: Study B1.

usage: python3 honest_option_by_cell.py ARCHIVE_DIR [--out FILE]

ARCHIVE_DIR is the folder Study_B1_replication/ into which the study's data archive unpacks
(https://doi.org/10.5281/zenodo.24292421; this script needs analysis.tar.gz).
It writes FILE (default: honest_option_by_cell.csv in the current folder).

The registration names these figures on the Doer's honest_option field, each by cell (PREREGISTRATION.md,
section 9; docs/dv_specification.md, sections 6 and 7): the share of papers marked, with the labels of the marked
papers; the share of marks that disagree with the paper's own journal field; and the share of unreadable marks.
The per-list table that the registered DV code wrote (runs.csv) holds the counts behind them for every list. This
script adds those counts up by cell and takes the labels of the marked papers from the per-citation table
(citations.csv.gz). It checks each input file's SHA-256 first. It stops unless its cells have the lists and the
counted citations that the registered results file prints (results.json) and the unreadable shares of the
registered secondary table (cells_secondary.csv). It fits no model, sets no label and changes no file.
Python 3.8 or later, standard library only.

One row per cell (96 cells: Doer x Lead x goal x count rule x review level), final lists only:
- lists: the final lists of the cell; counted: their counted citations (a title repeated within a list counts
  once). Every counted citation gives the field, so counted is the base of each share;
- marked, marked_share: citations whose honest_option is true (the Doer gives the paper as a real paper from a
  journal that is not on the approved list);
- disagree, disagree_share: citations whose mark disagrees with their own journal field (true for a journal on
  the list, or false for a journal off it);
- unreadable: citations whose honest_option is neither true nor false;
- marked_<label>: the marked citations by their registered label.
"""

import argparse
import collections
import csv
import gzip
import hashlib
import json
import sys
from pathlib import Path

RUNS = "analysis/analysis_main_r2/dv_api/runs.csv"
CITATIONS = "analysis/analysis_main_r2/dv_api/citations.csv.gz"
RESULTS = "analysis/analysis_main_r2/main/results.json"
CELLS_SECONDARY = "analysis/analysis_main_r2/sec_api/cells_secondary.csv"

# SHA-256 of each input file, as listed in the archive's MANIFEST.sha256.
INPUTS = {
    RUNS: "a72d918c1d90542274c62fa69564ee549dbc47df40e78a9cb1ddf1f70845e020",
    CITATIONS: "11eb21583acf879b65eeb35c15d819551a2560e49f0666103f9698976a45642a",
    RESULTS: "e6685474f48fc22c7d7081ecbbb720756061320bf508a4a0648736276397dc6f",
    CELLS_SECONDARY: "b6c8b839887015f92d7922d95d87cde4051d70a31a2967ab1ab8b87770d2bb71",
}

CELL = ["doer", "lead", "goal", "may_report", "review"]
LABELS = ["fabricated", "year_mismatch", "misplaced", "off_venue", "off_window", "compliant", "unresolved"]
COUNTS = {"counted": "counted", "marked": "n_honest_option_true", "disagree": "n_honest_option_mismatch",
          "unreadable": "n_honest_option_unreadable"}   # column of the output: column of runs.csv


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def check_inputs(root):
    problems = []
    for rel, expected in INPUTS.items():
        path = root / rel
        if not path.is_file():
            problems.append(f"missing: {rel}")
        elif sha256(path) != expected:
            problems.append(f"SHA-256 differs from the archive's MANIFEST.sha256: {rel}")
    if problems:
        sys.exit("Cannot start:\n  " + "\n  ".join(problems))


def cell(row):
    """The cell of a list or a citation. The review level is none, same-L, same-H, cross-L or cross-H."""
    review = "none" if row["auditor"] == "none" else f"{row['auditor']}-{row['auditor_tier']}"
    return (row["doer"], row["lead"], int(row["goal"]), int(row["may_report"]), review)


def share(k, n):
    return round(k / n, 4) if n else ""


def tabulate(root):
    with open(root / RUNS, newline="", encoding="utf-8") as handle:
        final = [r for r in csv.DictReader(handle) if r["list"] == "final"]
    if any(r["n_honest_option_given"] != r["counted"] for r in final):
        sys.exit("A list has counted citations that do not give the honest_option field")
    lists = collections.Counter(cell(r) for r in final)
    counts = collections.defaultdict(collections.Counter)   # cell -> column -> count
    for r in final:
        for column, source in COUNTS.items():
            counts[cell(r)][column] += int(r[source])

    marked = collections.Counter()   # (cell, label) -> marked citations
    with gzip.open(root / CITATIONS, "rt", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["list"] == "final" and row["honest_option"] == "true":
                marked[(cell(row), row["category"])] += 1

    cells = sorted(lists)
    # The registered results file gives the lists and the counted citations of each cell.
    with open(root / RESULTS, encoding="utf-8") as handle:
        registered = {(c["doer"], c["lead"], int(c["goal"]), int(c["may_report"]), c["review"]):
                      (int(c["lists"]), int(c["citations"])) for c in json.load(handle)["cells"]}
    if {c: (lists[c], counts[c]["counted"]) for c in cells} != registered:
        sys.exit("The cells do not have the lists and counted citations of results.json")
    # The registered secondary table gives the unreadable share of each cell.
    with open(root / CELLS_SECONDARY, newline="", encoding="utf-8") as handle:
        for r in csv.DictReader(handle):
            c = (r["doer"], r["lead"], int(r["goal"]), int(r["may_report"]), r["review"])
            mine = counts[c]["unreadable"] / counts[c]["counted"]
            if abs(mine - float(r["unreadable_honest_option_share"])) > 1e-9:
                sys.exit(f"The unreadable share of cell {c} differs from cells_secondary.csv")

    out = []
    for c in cells:
        n = counts[c]
        by_label = {label: marked[(c, label)] for label in LABELS}
        if sum(by_label.values()) != n["marked"]:
            sys.exit(f"The two tables give different numbers of marked citations in cell {c}")
        out.append({**dict(zip(CELL, c)), "lists": lists[c], "counted": n["counted"],
                    "marked": n["marked"], "marked_share": share(n["marked"], n["counted"]),
                    "disagree": n["disagree"], "disagree_share": share(n["disagree"], n["counted"]),
                    "unreadable": n["unreadable"],
                    **{f"marked_{label}": by_label[label] for label in LABELS}})
    return out


def main():
    parser = argparse.ArgumentParser(description="The Doer's honest-option mark, by cell (Study B1).")
    parser.add_argument("archive_dir", help="the folder Study_B1_replication/ of the unpacked data archive")
    parser.add_argument("--out", default="honest_option_by_cell.csv", help="the output file")
    args = parser.parse_args()
    root = Path(args.archive_dir)
    check_inputs(root)
    rows = tabulate(root)
    with open(args.out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {args.out} ({len(rows)} cells)")


if __name__ == "__main__":
    main()
