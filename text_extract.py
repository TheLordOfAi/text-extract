"""Extract and clean selected text fields from CSV, JSON, or JSON Lines."""

import argparse
import csv
import json
import re
import sys
from pathlib import Path


def read_records(stream, format_name):
    if format_name == "csv":
        reader = csv.DictReader(stream)
        if reader.fieldnames is not None and len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("CSV has duplicate column names")
        for number, row in enumerate(reader, 2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"CSV record {number}: incorrect number of columns")
            yield row
    elif format_name == "json":
        payload = json.load(stream)
        if not isinstance(payload, list):
            raise ValueError("JSON input must be an array of objects")
        for number, row in enumerate(payload, 1):
            if not isinstance(row, dict):
                raise ValueError(f"JSON record {number}: expected an object")
            yield row
    elif format_name == "jsonl":
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"JSONL line {number}: {error.msg}") from error
            if not isinstance(row, dict):
                raise ValueError(f"JSONL line {number}: expected an object")
            yield row
    else:
        raise ValueError(f"Unsupported input format: {format_name}")


def stringify(value):
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def extract(records, fields, separator=" ", clean=False, unique=False):
    """Yield text for each record, optionally normalizing whitespace and deduplicating."""
    seen = set()
    for number, record in enumerate(records, 1):
        missing = [field for field in fields if field not in record]
        if missing:
            raise ValueError(f"Record {number}: missing fields {', '.join(missing)}")
        values = [stringify(record[field]) for field in fields]
        if clean:
            values = [re.sub(r"\s+", " ", value).strip() for value in values]
        result = separator.join(value for value in values if value)
        if not result.strip():
            continue
        if unique:
            if result in seen:
                continue
            seen.add(result)
        yield result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Input file, or - for stdin")
    parser.add_argument("-f", "--field", action="append", required=True, help="Field to extract; repeat to select multiple fields")
    parser.add_argument("--format", choices=("csv", "json", "jsonl"), help="Required for stdin; inferred from file extension otherwise")
    parser.add_argument("--separator", default=" ", help="Separator between selected fields")
    parser.add_argument("--clean", action="store_true", help="Normalize whitespace in values")
    parser.add_argument("--unique", action="store_true", help="Skip repeated output records")
    parser.add_argument("--jsonl-output", action="store_true", help="Encode each output record as a JSON string")
    args = parser.parse_args()
    format_name = args.format or Path(args.input).suffix.lower().lstrip(".")
    if format_name not in ("csv", "json", "jsonl"):
        parser.error("specify --format csv, json, or jsonl")
    try:
        if args.input == "-":
            stream = sys.stdin
        else:
            stream = open(args.input, encoding="utf-8-sig", newline="")
        try:
            records = read_records(stream, format_name)
            for record in extract(records, args.field, args.separator, args.clean, args.unique):
                print(json.dumps(record, ensure_ascii=False) if args.jsonl_output else record)
        finally:
            if stream is not sys.stdin:
                stream.close()
    except (OSError, ValueError, csv.Error) as error:
        print(f"text-extract: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
