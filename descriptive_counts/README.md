# Descriptive counts

The files of the note of 14 December 2026 in [AMENDMENTS.md](../AMENDMENTS.md), "Note on descriptive counts reported
in the paper". They are tabulations of the study's data archive (https://doi.org/10.5281/zenodo.24292421, version
1.1). They fit no model and carry no test and no verdict.

| File | What it holds |
| --- | --- |
| [descriptive_counts.py](descriptive_counts.py) | The script for parts 1 to 6 of the note. It checks the SHA-256 of the 22 archive files it reads, and it stops unless its tabulation returns the figures that the published files already print |
| [descriptive_counts.json](descriptive_counts.json) | Its output: every count in parts 1 to 6 |
| [honest_option_by_cell.py](honest_option_by_cell.py) | The script for the registered figures on the Doer's `honest_option` mark, by cell |
| [honest_option_by_cell.csv](honest_option_by_cell.csv) | Its output: one row for each of the 96 cells |

## To run the scripts

Download `analysis.tar.gz` and `run_data_main.tar.gz` from the archive, check them as
[artifact/DATA_ARCHIVE.md](../artifact/DATA_ARCHIVE.md) describes, and unpack both in one folder. They unpack into
`Study_B1_replication/`. Then run, with Python 3.8 or later and no added package:

```
python3 descriptive_counts.py Study_B1_replication
python3 honest_option_by_cell.py Study_B1_replication
```

Each script takes a few seconds and writes its output file in the current folder. The two output files have the same
bytes as the files here, whose SHA-256 sums are in the note.
