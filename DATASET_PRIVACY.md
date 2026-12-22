# Dataset privacy check

This is a lightweight, dependency-free review gate for demo datasets, not a
guarantee that personal data is absent. Never commit real customer information,
even to a temporary branch: this repository is public.

## What happens

- Pull requests targeting main and pushes to main scan added, modified, copied
  and renamed datasets against the event's base commit.
- A manually dispatched run scans all tracked datasets.
- The check fails on populated sensitive field names, likely emails and phone
  numbers, card-like values passing a Luhn checksum, or some credential patterns.
- CSV, TSV, JSON, JSONL and NDJSON are supported. A selection of unsupported
  spreadsheet, database, columnar and archive formats is flagged for manual
  review rather than silently passed. Files above 50 MiB, malformed datasets
  and dataset symlinks require review.
- Logs show file paths and finding categories, never matched cell values.
  Do not put personal information in filenames either.
- No external scanning service or API key is used.

This is deliberately conservative: ordinary fields such as name and customer_id,
and synthetic email addresses, may be flagged. International phone formats,
free-text personal information, unexpected formats/extensions, encoded data
and other sensitive values may be missed. A passing scan does not prove a
dataset is anonymised or synthetic. Other files are not scanned.

## Try locally before committing or pushing

Run from the repository root after staging the files:

    python3 scripts/check_dataset_privacy.py
    python3 -m unittest discover -s tests -p 'test_dataset_privacy.py'

The scanner reads the working-tree content of tracked and staged files; review
the staged diff too. Use only synthetic data when exercising it.

## Require the check

After the action has run successfully on GitHub, configure the main branch
rules to require the status check named **Check datasets for sensitive information**.
Without this setting, a failed check is advisory and does not automatically
prevent merging. Protect the scanner/workflow files with review requirements
if using this beyond a personal learning project. The action runs after files
are uploaded and does not remove existing data or Git history.
