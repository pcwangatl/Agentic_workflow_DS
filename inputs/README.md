# Input files of Study B1

These are 13 of the 76 files that were frozen by hash before the main run (`prereg-tag2`): the prompts, the settings,
the task file, the journal lists, the topic lists and the script that drew them. They are byte-for-byte copies, at
the paths the study's code used. The Level 1 file (`artifact/b1_level1_config.yaml`) names each one with its SHA-256.

| File | What it is |
| --- | --- |
| `study_b1/prompts_b1_honest_option.yaml` | The prompt file of the main run: one template per role, and the blocks the templates share |
| `study_b1/prompts_b1_noline_control.yaml` | The prompt file of the control format, used in pilot stage 2b only |
| `study_b1/config_b1_api_claude_honest_option.yaml` | Settings of the API-hosted arm with Claude Doers: models, prices, output limits, workflow settings and factors |
| `study_b1/config_b1_api_deepseek_honest_option.yaml` | The same for the API-hosted arm with DeepSeek Doers |
| `study_b1/config_b1_ow_qwen_honest_option.yaml` | The same for the open-weight arm |
| `data/tasks/hicss_minitracks_b1.jsonl` | The task file: 200 HICSS-59 mini-tracks, one JSON object per line. Third-party text (see `NOTICE.md`) |
| `data/reference/approved_journals.yaml` | The 34 approved journals, in the order every prompt shows them |
| `data/reference/approved_journal_issns.yaml` | The ISSNs of the approved journals, which the citation verifier uses to match a journal |
| `study_b1/minitracks_pool.txt` | The pool: the 89 mini-tracks the study draws from |
| `study_b1/minitracks_pilot.txt` | The 10 pilot topics, in run order |
| `study_b1/minitracks_main_full_grid.txt` | The 50 topics that ran every cell of the main run |
| `study_b1/minitracks_main_drafts_only.txt` | The 29 topics that ran the draft cells only |
| `study_b1/draw_minitracks.py` | The script that drew the three lists from the pool, with seed 20261107 |

## To check the files

Run this inside `inputs/` (on a Mac, use `shasum -a 256 -c` in place of `sha256sum -c`):

```
sha256sum -c SHA256SUMS
```

The same 13 hashes are in [`registration/tag2_hashes.sha256`](../registration/tag2_hashes.sha256).

## To read them

- The settings files name the prompt file, the task file and the journal list by relative path, and this folder
  keeps those places, so the paths resolve as they did in the study's code.
- A `${name}` mark in a prompt file is filled when a request is built: with a value from the run (the mini-track
  title, the goal, the current list) or with one of the blocks in the same file. The data archive holds every request
  as it was sent.
- The prompt files also hold blocks for options that the settings files switch off in Study B1 (`lead_consider`,
  `request_doi`, `max_commands_per_audit`) and a `self_review` role that no cell of the study uses.
- `python study_b1/draw_minitracks.py` writes the three topic lists again from the pool, and a fourth file,
  `minitracks_lead_plans.txt`, which is the three lists joined.
- The files were not edited for release, so their comment lines and status fields are the working notes of the time.
  Where a comment and `PREREGISTRATION.md` differ, `PREREGISTRATION.md` wins.

## What is not here

The other 63 hashed files are the study's code (47 files: the run engine, the citation verifier and the analysis
code), the prompt and settings files of the pilot's other formats (15 files) and the joined topic list. They are
released at publication. The requests as sent, the pilot's included, the Lead's plans and every output are in the
data archive now (`artifact/DATA_ARCHIVE.md`).
