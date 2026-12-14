# Agent-team set-up and literature-reference errors: pre-registration

This repository is the pre-registration record for a study of how the set-up of an AI agent team affects invented or misreported literature references. The team has a Lead, a Doer and an Auditor, and it works from memory without tools. The study's code name is B1.

Authors are withheld during peer review.

## Files

| File | What it holds |
| --- | --- |
| [PREREGISTRATION.md](PREREGISTRATION.md) | The frozen design: the treatments, sample, hypotheses and verdict rules, dependent variables, manipulation check, pilot gates, exclusion and stopping rules, analysis plan and run-to-run tolerance |
| [docs/dv_specification.md](docs/dv_specification.md) | The formula for every dependent variable, citation label and reported share |
| [registration/tag1_hashes.sha256](registration/tag1_hashes.sha256) | SHA-256 hashes of the 62 code, prompt, config, task and list files frozen at `prereg-tag1` |
| [registration/amendment3_hashes.sha256](registration/amendment3_hashes.sha256) | SHA-256 hashes of the 70 files frozen after amendment no. 3 (pilot stage 2b) |
| [AMENDMENTS.md](AMENDMENTS.md) | Every dated change made after the first registration tag |
| [artifact/b1_level1_config.yaml](artifact/b1_level1_config.yaml) | The Level 1 research configuration: the design, actors, parameters, data provenance, analytical targets, replication requirements and scope conditions as structured fields |
| [artifact/ARTIFACT_NOTE.md](artifact/ARTIFACT_NOTE.md) | A short note on the artifact files: what they are, what they cover, what an agent can do with them, their limits and where they are |
| [artifact/b1_level2_reasoning.yaml](artifact/b1_level2_reasoning.yaml) | The Level 2 reasoning front-end: motivations, typed positioning, a concept graph, the reasoning journey and extension directions |
| [artifact/DATA_ARCHIVE.md](artifact/DATA_ARCHIVE.md) | The data archive on Zenodo: DOI, record and the SHA-256 of every file |
| [registration/tag2_hashes.sha256](registration/tag2_hashes.sha256) | SHA-256 hashes of the 76 files frozen at `prereg-tag2`, before the main run |
| [inputs/](inputs/) | The 13 input files frozen before the main run: the prompts, the settings, the task file, the journal lists and the topic lists, each matching its hash in that list |
| [descriptive_counts/](descriptive_counts/) | The scripts and output files of the note on descriptive counts of 14 December 2026 in AMENDMENTS.md: tabulations of the data archive |
| [LICENSE.md](LICENSE.md) | The licences: CC BY 4.0 for text, configuration and data; MIT for code |
| [NOTICE.md](NOTICE.md) | Third-party material that the licences do not cover, and the note on AI-generated content |

The prompt files, the settings files, the task file, the journal lists and the topic lists are in [inputs/](inputs/). The run engine, the citation verifier and the analysis code are released at publication. The hash lists above hold the SHA-256 of every frozen file, so each released file can be checked against the registration.

## Registration tags

| Tag | When | What it fixes |
| --- | --- | --- |
| `prereg-tag1` | Before the first paid pilot call | Hypotheses, contrasts, deciding DVs, verdict rules, DV rules, exclusion, stopping and gate rules, the ceiling and tolerance formulas, prompts and config |
| `prereg-tag2` | Before the main run | Values set from the pilot (manipulation-check ceilings, the author-rule decision, tolerance numbers), main-run spending caps, the analysis code and the hash file |
| `prereg-tag2b` | After data collection, before any main-run citation was labelled | The hand-check results and the labelling decisions they set, and the SHA-256 of every main-run output file |

Any change after `prereg-tag1` is recorded in [AMENDMENTS.md](AMENDMENTS.md) with its date, the reason, and which data, if any, existed when it was made.

The `release-` tags (`release-1.0` and `release-1.1`, both of 16 November 2026, US Eastern, and later ones on the Releases page) mark versions of the files in `artifact/` or a dated note added to [AMENDMENTS.md](AMENDMENTS.md). They fix nothing in the registration.
