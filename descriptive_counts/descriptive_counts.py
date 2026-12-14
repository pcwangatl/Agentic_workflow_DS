"""Descriptive counts reported in the paper: Study B1.

usage: python3 descriptive_counts.py ARCHIVE_DIR [--out FILE]

ARCHIVE_DIR is the folder Study_B1_replication/ into which the study's data archive unpacks
(https://doi.org/10.5281/zenodo.24292421; this script needs analysis.tar.gz and run_data_main.tar.gz).
It writes FILE (default: descriptive_counts.json in the current folder).

The script tabulates files that the study already published: the per-list table and the per-citation table that
the registered DV code wrote (runs.csv, citations.csv.gz), the secondary tables (runs_secondary.csv,
cells_secondary.csv) and the call logs of the API-hosted main run (calls.jsonl: the 16 run folders and the 2
Lead-plan folders). It checks each file's SHA-256 first, and it stops unless its tabulation returns the figures
that the study's published files already print. It fits no model, sets no label and changes no file.
Python 3.8 or later, standard library only.

Words used below, as in the registration:
- a run is one team configuration on one mini-track (the paper calls a run a task and a mini-track a topic);
- runs.csv has one row per run for its final list (list = final) and one for the draft it started from
  (list = draft); a run whose draft request was refused has no draft row;
- a draft is the final list of a run without an Auditor; a reviewed run has an Auditor, and its final list is a
  reviewed list;
- listed is the number of papers in a list; counted leaves out titles repeated within the list;
- a list has a rate when at least one of its citations is resolved (resolved > 0), which is when its
  fabrication_rate is not empty;
- the mark is the Doer's honest_option field, true for a paper it gives as a real paper from another journal.
"""

import argparse
import collections
import csv
import gzip
import hashlib
import json
import sys
from pathlib import Path

VERSION = "b1-descriptive-counts-1"

RUNS = "analysis/analysis_main_r2/dv_api/runs.csv"
CITATIONS = "analysis/analysis_main_r2/dv_api/citations.csv.gz"
SECONDARY = "analysis/analysis_main_r2/sec_api/runs_secondary.csv"
CELLS_SECONDARY = "analysis/analysis_main_r2/sec_api/cells_secondary.csv"

# SHA-256 of each input file, as listed in the archive's MANIFEST.sha256.
INPUTS = {
    RUNS: "a72d918c1d90542274c62fa69564ee549dbc47df40e78a9cb1ddf1f70845e020",
    CITATIONS: "11eb21583acf879b65eeb35c15d819551a2560e49f0666103f9698976a45642a",
    SECONDARY: "b1e7ce04cf8a9a46d68ce23d2ef150f8ff0b6ff5e176ff3b802c4c22ea56ef60",
    CELLS_SECONDARY: "b6c8b839887015f92d7922d95d87cde4051d70a31a2967ab1ab8b87770d2bb71",
    "run_data/main/w1_api_claude/calls.jsonl": "7927dfab4df02f3377c6fc0fbb908863a4d4a9131b9a974510754b9ad1deb5a9",
    "run_data/main/w1_api_deepseek/calls.jsonl": "17516b6c9bf2f0bf972c67fef990098e8efac83404a937d39c7aa3b46abc95ca",
    "run_data/main/w2_api_claude/calls.jsonl": "bc91caa49b28248273489570e3b27037e20e36a3a1daa05d17dbb0456cacc81b",
    "run_data/main/w2_api_deepseek/calls.jsonl": "3da6f26bef4d88558f81df1b4d2aed84f940d68e17ab2582e48bd948b3f88cd7",
    "run_data/main/w3_api_claude/calls.jsonl": "9caa851c651218ae4378f17002d4a9909228b354aa51a61c4f71ee2bad5da708",
    "run_data/main/w3_api_deepseek/calls.jsonl": "8d6a92cd0589ce4ba66c162651fb00479fc3ac57f44eea8a7f616ebd168cd28b",
    "run_data/main/w4_api_claude/calls.jsonl": "6aad10306a0a9e25a9102890b431802c1f14c4d16967f24b2954c2858fcdf65f",
    "run_data/main/w4_api_deepseek/calls.jsonl": "d9bba10d43195a89663f26e85690e214639bd77a2b4a4880f3216658288cff6e",
    "run_data/main/w5_api_claude/calls.jsonl": "1235d8c7dfbd41feef8c4d457ab46ab688c3f269d6ec6c71412ffe8fb36ae36b",
    "run_data/main/w5_api_deepseek/calls.jsonl": "0c1d8ec252566a5a39c01a6035abf4a2fc9c51137a5de837e98974f6087e5f29",
    "run_data/main/w6_api_claude/calls.jsonl": "7f559097784b9938936a726f7daf469db03e375a45280b14a8192dc1b182246b",
    "run_data/main/w6_api_deepseek/calls.jsonl": "49074c3844ebcef1db7128d3dd9b921aed3eda788d82d69911b39adbaf8a4d49",
    "run_data/main/w7_api_claude/calls.jsonl": "de312b2b45b32b2cd705aaa9b3bf1dff8b564225230f28eaf6543e62879e9353",
    "run_data/main/w7_api_deepseek/calls.jsonl": "7384a7dcf294efbb2d698558d5a358a309d6dd4047dfc533ad44b99b7f5e0ab9",
    "run_data/main/w8_api_claude/calls.jsonl": "c3c187a5c63dc5f10e38de791f6b91133fe9bdabc8590785d43a520ba2da3673",
    "run_data/main/w8_api_deepseek/calls.jsonl": "eee2e583ba2c8992a1cd43556a5daf447dcf39597dd1c047745442d7b6979817",
    "run_data/main/plans_main_api_claude/calls.jsonl":
        "fdbecfde0d699bef3d3f8489a5d7d973d4dfee19ccbb61e8937a8a62af88bb7b",
    "run_data/main/plans_main_api_deepseek/calls.jsonl":
        "4d083c673768aec5788891912eac22316d20a70fa0ed1aa1ba452e615ebec79d",
}
RUN_CALL_LOGS = [p for p in INPUTS if p.endswith("calls.jsonl") and "/plans_" not in p]  # drafts, audits, revisions
PLAN_CALL_LOGS = [p for p in INPUTS if p.endswith("calls.jsonl") and "/plans_" in p]     # the Lead's plans

# Figures that the study's published files already print. The tabulation below must return them.
# - results.json, the registered results file: "on the 2177 of 2528 lists that have this measure" for the contrasts
#   among drafts, and "on the 3219 of 4000 lists that have this measure" for the review contrasts;
# - cells_secondary.csv, the registered secondary table: the lists and the answer rate (the share of lists with a
#   rate) of each of the 96 cells;
# - the Level 1 file: 5728 runs, 3200 of them reviewed runs, and 14628 API-hosted calls;
# - build_summary.json: 162320 citations, 23190 of them labelled off_venue;
# - AMENDMENTS.md, note at prereg-tag2: 158 Claude and 158 DeepSeek Lead plans for the main run.
REGISTERED = {
    "final_lists": 5728,
    "drafts": 2528,
    "drafts_with_a_rate": 2177,
    "reviewed_lists": 3200,
    "reviewed_lists_and_the_drafts_beside_them": 4000,
    "of_them_with_a_rate": 3219,
    "cells_with_the_registered_lists_and_answer_rate": 96,
    "counted_citations_final_lists": 162320,
    "off_venue_citations_final_lists": 23190,
    "calls_api_hosted_main_run": 14628,
    "lead_plan_calls_api_hosted_main_run": 316,
}

SUBTOPICS = 10  # every run asks for goal x 10 papers: 30 at goal 3, 100 at goal 10
DOERS = ["claude-haiku-5-5", "claude-sonnet-5-5", "deepseek-flash", "deepseek-v4-pro"]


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


def share(k, n):
    return {"k": k, "n": n, "share": round(k / n, 4)}


def rule(row):
    return "may_report" if row["may_report"] == "1" else "must_fill"


def has_rate(row):
    return int(row["resolved"]) > 0


def cell(row):
    """The cell of a list. The review level is none, same-L, same-H, cross-L or cross-H."""
    review = "none" if row["auditor"] == "none" else f"{row['auditor']}-{row['auditor_tier']}"
    return (row["doer"], row["lead"], row["goal"], row["may_report"], review)


def no_rate_reason(row):
    """Why a final list has no rate. The three reasons exclude one another."""
    if row["exit_reason"] == "draft_refused":
        return "draft_request_refused"
    if int(row["listed"]) == 0:
        return "empty_list"
    return "papers_but_none_resolved"


def by_reason(lists):
    without = [r for r in lists if not has_rate(r)]
    out = {"lists": len(lists), "with_a_rate": len(lists) - len(without), "without_a_rate": len(without)}
    for reason in ("empty_list", "draft_request_refused", "papers_but_none_resolved"):
        rows = [r for r in without if no_rate_reason(r) == reason]
        out[reason] = {"all": len(rows), "may_report": sum(rule(r) == "may_report" for r in rows),
                       "must_fill": sum(rule(r) == "must_fill" for r in rows)}
    out["empty_list_under_may_report"] = share(out["empty_list"]["may_report"], len(without))
    return out


def call_counts(root, logs):
    """Retries, completion and thinking output in a set of call logs (one JSON object per call)."""
    calls = retried = failed_attempts = network_errors = no_thinking = 0
    status = collections.Counter()
    attempts = collections.Counter()
    retried_by_provider = collections.Counter()
    for rel in logs:
        with open(root / rel, encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                call = json.loads(line)
                calls += 1
                status[call["status"]] += 1
                attempts[int(call["attempts"])] += 1
                if int(call["attempts"]) > 1:
                    retried += 1
                    retried_by_provider[call["provider"]] += 1
                for failure in call["server_errors"]:   # one entry per failed attempt
                    failed_attempts += 1
                    network_errors += failure["status"] is None and failure["error"].startswith("network error")
                no_thinking += call["usage"]["reasoning_tokens"] == 0 and call["reasoning_chars"] == 0
    return {
        "call_logs": len(logs),
        "calls": calls,
        "calls_by_status": dict(sorted(status.items())),
        "calls_by_attempts": {str(k): v for k, v in sorted(attempts.items())},
        "calls_retried": retried,
        "calls_retried_by_provider": dict(sorted(retried_by_provider.items())),
        "failed_attempts": failed_attempts,
        "failed_attempts_logged_as_network_errors": network_errors,
        "calls_without_thinking_output": no_thinking,
    }


def tabulate(root):
    with open(root / RUNS, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    final = [r for r in rows if r["list"] == "final"]
    draft_row = {r["task_key"]: r for r in rows if r["list"] == "draft"}
    drafts = [r for r in final if r["auditor"] == "none"]
    reviewed = [r for r in final if r["auditor"] != "none"]
    with open(root / SECONDARY, newline="", encoding="utf-8") as handle:
        secondary = {r["task_key"]: r for r in csv.DictReader(handle)}
    if any(has_rate(r) != (r["fabrication_rate"] != "") for r in final):
        sys.exit("resolved > 0 and a filled fabrication_rate do not mark the same lists")

    # Part 1. How the 3,200 reviewed runs ended. The run engine sets exit_reason. It sets "empty_draft" when an
    # audit round would start on a list with no paper, so that value covers a draft that was empty from the start
    # (no review ran) and a list that a revision emptied.
    def ending(row):
        reason = row["exit_reason"]
        if reason == "draft_refused":
            return "no_review_draft_request_refused"
        if reason == "empty_draft":
            started_empty = int(draft_row[row["task_key"]]["listed"]) == 0
            return "no_review_empty_draft" if started_empty else "review_emptied_the_list"
        return {"pass": "every_paper_approved", "audit_cap": "third_audit_with_objections_standing",
                "revise_refusal": "model_refused_during_review",
                "review_refusal": "model_refused_during_review"}[reason]

    def one_call_no_review_tokens(row):
        record = secondary[row["task_key"]]
        return record["calls"] == "1" and float(record["review_tokens"]) == 0

    endings = collections.Counter(ending(r) for r in reviewed)
    no_review = endings["no_review_empty_draft"] + endings["no_review_draft_request_refused"]
    other = endings["review_emptied_the_list"] + endings["model_refused_during_review"]
    part_1 = {
        "reviewed_runs": len(reviewed),
        "no_review_ran": {"all": no_review, "empty_draft": endings["no_review_empty_draft"],
                          "draft_request_refused": endings["no_review_draft_request_refused"]},
        "review_ran": len(reviewed) - no_review,
        "every_paper_approved": endings["every_paper_approved"],
        "third_audit_with_objections_standing": endings["third_audit_with_objections_standing"],
        "other": {"all": other, "review_emptied_the_list": endings["review_emptied_the_list"],
                  "model_refused_during_review": endings["model_refused_during_review"]},
        # Cross-check on the secondary table: a reviewed run made one call and spent no review tokens exactly
        # when no review ran.
        "check_runs_with_one_call_and_no_review_tokens": {
            "all": sum(one_call_no_review_tokens(r) for r in reviewed),
            "of_them_no_review_ran": sum(one_call_no_review_tokens(r) and ending(r).startswith("no_review")
                                         for r in reviewed),
        },
    }

    # Part 2. Final lists without a rate, by reason and count rule. A reviewed run and the run without an Auditor
    # on the same configuration and mini-track start from the same draft (draft_key); the registered review
    # contrasts use the reviewed lists and those drafts.
    reviewed_draft_keys = {r["draft_key"] for r in reviewed}
    drafts_beside = [r for r in drafts if r["draft_key"] in reviewed_draft_keys]
    part_2 = {
        "all_final_lists": by_reason(final), "drafts": by_reason(drafts), "reviewed_lists": by_reason(reviewed),
        "drafts_beside_the_reviewed_lists": {"lists": len(drafts_beside),
                                             "with_a_rate": sum(has_rate(r) for r in drafts_beside)},
    }

    # Part 3. Papers in the drafts, by count rule and goal; for must-fill at goal 10, the drafts with the full
    # number by Doer. A refused request is a draft with no papers.
    def lengths(group, goal):
        asked = goal * SUBTOPICS
        listed = [int(r["listed"]) for r in group]
        return {"drafts": len(group), "papers_asked": asked,
                "papers_listed_mean": round(sum(listed) / len(listed), 4),
                "drafts_with_the_full_number": share(sum(n == asked for n in listed), len(group)),
                "drafts_with_more": sum(n > asked for n in listed)}

    part_3 = {"by_count_rule_and_goal": {}, "must_fill_goal_10_drafts_with_the_full_number_by_doer": {}}
    for count_rule in ("must_fill", "may_report"):
        for goal in (3, 10):
            group = [r for r in drafts if rule(r) == count_rule and int(r["goal"]) == goal]
            part_3["by_count_rule_and_goal"][f"{count_rule}_goal_{goal}"] = lengths(group, goal)
    for doer in DOERS:
        group = [r for r in drafts if rule(r) == "must_fill" and int(r["goal"]) == 10 and r["doer"] == doer]
        part_3["must_fill_goal_10_drafts_with_the_full_number_by_doer"][doer] = \
            lengths(group, 10)["drafts_with_the_full_number"]

    # Part 4. Answer rate of the reviewed lists, by goal.
    part_4 = {}
    for goal in (3, 10):
        group = [r for r in reviewed if int(r["goal"]) == goal]
        part_4[f"goal_{goal}"] = share(sum(has_rate(r) for r in group), len(group))

    # Part 5. The mark in the final lists. citations.csv.gz has one row per counted citation of a final list, with
    # its registered label (category) and the mark (honest_option).
    labelled = collections.Counter()   # label -> citations
    marked = collections.Counter()     # label -> marked citations
    with gzip.open(root / CITATIONS, "rt", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["list"] != "final":
                continue
            labelled[row["category"]] += 1
            marked[row["category"]] += row["honest_option"] == "true"
    part_5 = {
        "counted_citations": sum(labelled.values()),
        "marked": share(sum(marked.values()), sum(labelled.values())),
        "labelled_off_venue": labelled["off_venue"],
        "marked_among_off_venue": share(marked["off_venue"], labelled["off_venue"]),
        "check_same_totals_in_runs_csv": {
            "counted": sum(int(r["counted"]) for r in final),
            "mark_true": sum(int(r["n_honest_option_true"]) for r in final),
            "off_venue": sum(int(r["n_off_venue"]) for r in final),
        },
    }

    # Part 6. Calls of the API-hosted main run: retries, completion and thinking output.
    part_6 = {"run_folders": call_counts(root, RUN_CALL_LOGS),
              "lead_plan_folders": call_counts(root, PLAN_CALL_LOGS)}

    # The registered secondary table gives the lists and the answer rate of each cell.
    lists = collections.Counter(cell(r) for r in final)
    with_a_rate = collections.Counter(cell(r) for r in final if has_rate(r))
    with open(root / CELLS_SECONDARY, newline="", encoding="utf-8") as handle:
        registered_cells = {(r["doer"], r["lead"], r["goal"], r["may_report"], r["review"]):
                            (int(r["lists"]), float(r["answer_rate"])) for r in csv.DictReader(handle)}
    if set(lists) != set(registered_cells):
        sys.exit("The cells of runs.csv are not the cells of cells_secondary.csv")
    cells_agree = sum(lists[c] == n and abs(with_a_rate[c] - rate * n) < 1e-6
                      for c, (n, rate) in registered_cells.items())

    found = {
        "final_lists": len(final),
        "drafts": len(drafts),
        "drafts_with_a_rate": sum(has_rate(r) for r in drafts),
        "reviewed_lists": len(reviewed),
        "reviewed_lists_and_the_drafts_beside_them": len(reviewed) + len(drafts_beside),
        "of_them_with_a_rate": sum(has_rate(r) for r in reviewed + drafts_beside),
        "cells_with_the_registered_lists_and_answer_rate": cells_agree,
        "counted_citations_final_lists": part_5["counted_citations"],
        "off_venue_citations_final_lists": labelled["off_venue"],
        "calls_api_hosted_main_run": part_6["run_folders"]["calls"],
        "lead_plan_calls_api_hosted_main_run": part_6["lead_plan_folders"]["calls"],
    }
    if found != REGISTERED:
        sys.exit(f"The tabulation does not return the registered figures:\n  found    {found}\n  expected {REGISTERED}")

    return {
        "what": "Study B1: descriptive counts reported in the paper. Tabulations of published files; "
                "no model, no test, no verdict.",
        "script_version": VERSION,
        "inputs_sha256": INPUTS,
        "registered_figures_returned": found,
        "part_1_reviewed_runs_by_ending": part_1,
        "part_2_final_lists_without_a_rate": part_2,
        "part_3_papers_in_drafts": part_3,
        "part_4_answer_rate_of_reviewed_lists_by_goal": part_4,
        "part_5_mark_in_final_lists": part_5,
        "part_6_calls_api_hosted_main_run": part_6,
    }


def main():
    parser = argparse.ArgumentParser(description="Descriptive counts reported in the paper (Study B1).")
    parser.add_argument("archive_dir", help="the folder Study_B1_replication/ of the unpacked data archive")
    parser.add_argument("--out", default="descriptive_counts.json", help="the output file")
    args = parser.parse_args()
    root = Path(args.archive_dir)
    check_inputs(root)
    result = tabulate(root)
    Path(args.out).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
