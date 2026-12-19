# text-extract

A lightweight, dependency-free CLI for extracting text fields from CSV, JSON and JSON Lines datasets. Useful for cleaning exported notes, preparing text corpora, and processing structured exports.

## Usage

Requires Python 3.10+.

```bash
python3 text_extract.py data.csv -f title -f description --clean --unique
python3 text_extract.py records.json -f text > corpus.txt
python3 text_extract.py events.jsonl -f message --jsonl-output
cat records.jsonl | python3 text_extract.py - --format jsonl -f text
```

- Repeat `-f` to join multiple top-level fields in the specified order.
- Use `--clean` to collapse whitespace and trim each field.
- Use `--unique` to keep only the first occurrence of each output record.
- Use `--separator` to customize the separator between fields.
- Use `--jsonl-output` to preserve multiline records as one JSON string per line.

JSON input must contain an array of objects; JSONL must contain one object per nonempty line. Field names are case-sensitive. Missing fields or malformed records cause an error. Because CSV and JSONL are processed incrementally, output may contain earlier records if a later record fails. Nulls and empty strings are omitted. Non-string values use JSON representation.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT
