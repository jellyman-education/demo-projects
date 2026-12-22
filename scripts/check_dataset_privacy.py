"""Flag possible personal information without printing dataset values."""
import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

TEXT_FORMATS = {".csv", ".tsv", ".json", ".jsonl", ".ndjson"}
UNSUPPORTED = {".xlsx", ".xls", ".xlsm", ".parquet", ".feather", ".avro", ".zip", ".gz", ".7z", ".sqlite", ".db"}
HEADER = re.compile(
    r"^(?:(?:customer|user|client|member|contact|billing|shipping)_)?"
    r"(?:e_?mail(?:_address)?|(?:mobile|phone|telephone)(?:_number)?|"
    r"first_name|last_name|full_name|given_name|surname|name|"
    r"(?:home_|street_|postal_|residential_)?address(?:_line_?[12])?|"
    r"date_of_birth|birth_date|dob|"
    r"credit_card(?:_number)?|card_number|bank_account(?:_number)?|"
    r"tax_file_number|tfn|ssn|passport(?:_number)?|"
    r"(?:customer|user|client|member)_id|password|api_key|access_token|secret)$"
)
EMAIL = re.compile(r"\b[A-Z0-9._%+\-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
PHONE = re.compile(r"(?<!\d)(?:\+?61[ .-]?|0)[2-478](?:[ .-]?\d){8}(?!\d)|(?<!\d)\+\d(?:[ .()-]*\d){9,14}(?!\d)")
CARD = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")
TOKEN = re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16})\b")
MAX_BYTES = 50 * 1024 * 1024


def normalized(key):
    key = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", str(key))
    return re.sub(r"[^a-z0-9]+", "_", key.lower()).strip("_")


def meaningful(value):
    if value is None:
        return False
    if isinstance(value, str):
        return value.strip().lower() not in {"", "null", "none", "n/a", "redacted", "[redacted]"}
    if isinstance(value, (list, dict)):
        return bool(value)
    return True


def luhn(number):
    digits = [int(x) for x in number if x.isascii() and x.isdigit()]
    if not 13 <= len(digits) <= 19 or len(set(digits)) == 1:
        return False
    return sum((d * 2 - 9 if d > 4 else d * 2) if i % 2 else d
               for i, d in enumerate(reversed(digits))) % 10 == 0


def scan_value(value, findings, key=""):
    if not meaningful(value):
        return
    if HEADER.fullmatch(normalized(key)):
        findings.add("populated potentially sensitive field")
    if isinstance(value, dict):
        for k, v in value.items():
            scan_value(v, findings, k)
    elif isinstance(value, list):
        for v in value:
            scan_value(v, findings, key)
    else:
        value = str(value)
        if EMAIL.search(value):
            findings.add("email-like value")
        if PHONE.search(value):
            findings.add("phone-like value")
        if any(luhn(m.group()) for m in CARD.finditer(value)):
            findings.add("payment-card-like value")
        if TOKEN.search(value):
            findings.add("credential-like value")


def scan_file(path):
    suffix = path.suffix.lower()
    if suffix not in TEXT_FORMATS | UNSUPPORTED:
        return set()
    if path.is_symlink() or not path.is_file():
        return {"dataset is not a regular file; review required"}
    if suffix in UNSUPPORTED:
        return {"unsupported dataset or archive format; review required"}
    if path.stat().st_size > MAX_BYTES:
        return {"dataset exceeds scan size limit; review required"}
    findings = set()
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            if suffix in {".csv", ".tsv"}:
                reader = csv.reader(stream, delimiter="," if suffix == ".csv" else "\t", strict=True)
                headers = next(reader, [])
                for row in reader:
                    if len(row) != len(headers):
                        findings.add("inconsistent delimited row; review required")
                    for i, value in enumerate(row):
                        scan_value(value, findings, headers[i] if i < len(headers) else "")
            elif suffix == ".json":
                scan_value(json.load(stream), findings)
            else:
                for line in stream:
                    if line.strip():
                        scan_value(json.loads(line), findings)
    except (OSError, UnicodeError, ValueError, csv.Error, RecursionError):
        findings.add("dataset could not be parsed; review required")
    return findings


def changed_files(base):
    if base and set(base) != {"0"}:
        args = ["git", "diff", "--name-only", "-z", "--diff-filter=ACMRT", base, "HEAD", "--"]
    else:
        args = ["git", "ls-files", "-z"]
    result = subprocess.check_output(args)
    return [Path(p.decode("utf-8", errors="surrogateescape")) for p in result.split(b"\0") if p]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", help="Compare tracked files to this Git commit; omit to scan all.")
    args = parser.parse_args()
    failures = scanned = 0
    for path in changed_files(args.base):
        if path.suffix.lower() not in TEXT_FORMATS | UNSUPPORTED:
            continue
        scanned += 1
        findings = scan_file(path)
        if findings:
            failures += 1
            print(f"Review required: dataset #{scanned}, file {json.dumps(str(path))}")
            for reason in sorted(findings):
                print(f"  - {reason}")
    print(f"Dataset privacy scan: {scanned} files checked; {failures} require review.")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
