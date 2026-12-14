"""Draw Study B1's mini-tracks at random from the pool of mini-tracks no earlier run used (offline, deterministic).

usage: python study_b1/draw_minitracks.py   (from the repository root)

Input: study_b1/minitracks_pool.txt, every HICSS-59 mini-track ID (data/tasks) that no earlier run or test
directory used, one per line. The pool is sorted by ID, then shuffled once with random.Random(20261107). In
that shuffled order: the pilot is the first 10, the main full grid the next 50, the main drafts-only set the
next 50 (as many as the pool holds), and the Lead-plan list is every drawn mini-track. Each list keeps the
shuffled order, which is also the run order.
"""

from __future__ import annotations

import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 20261107


def main() -> None:
    pool = sorted(set((HERE / "minitracks_pool.txt").read_text().split()))
    random.Random(SEED).shuffle(pool)
    lists = {"pilot": pool[:10], "main_full_grid": pool[10:60], "main_drafts_only": pool[60:110]}
    lists["lead_plans"] = lists["pilot"] + lists["main_full_grid"] + lists["main_drafts_only"]
    for name, ids in lists.items():
        (HERE / f"minitracks_{name}.txt").write_text("\n".join(ids) + "\n")
    print(f"pool {len(pool)}: " + ", ".join(f"{name} {len(ids)}" for name, ids in lists.items()))


if __name__ == "__main__":
    main()
