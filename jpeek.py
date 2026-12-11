#!/usr/bin/env python3
"""jpeek - Zero-dependency streaming JSON / NDJSON / CSV filter (<100 lines)."""
from __future__ import annotations
import argparse, csv, json, sys
from pathlib import Path
from typing import Any, Iterator

def get_nested(obj: Any, dotted_key: str) -> Any:
    cur = obj
    for part in dotted_key.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        else:
            return None
    return cur

def iter_records(path: Path | None, fmt: str) -> Iterator[dict[str, Any]]:
    fh = sys.stdin if path is None else path.open("r", encoding="utf-8", errors="replace")
    try:
        if fmt == "csv" or (path and path.suffix.lower() == ".csv" and fmt == "auto"):
            yield from csv.DictReader(fh)
            return
        lines = iter(fh)
        for line in lines:
            s = line.strip()
            if not s:
                continue
            if s[0] == "[":
                for item in json.loads(s + "".join(lines)):
                    if isinstance(item, dict):
                        yield item
                return
            rec = json.loads(s)
            if isinstance(rec, dict):
                yield rec
            break
        for line in lines:
            if s := line.strip():
                rec = json.loads(s)
                if isinstance(rec, dict):
                    yield rec
    finally:
        if path is not None:
            fh.close()

def match_where(rec: dict[str, Any], expr: str | None) -> bool:
    if not expr:
        return True
    for op, fn in (("!=", lambda a, b: a != b), ("=", lambda a, b: a == b)):
        if op in expr:
            k, v = expr.split(op, 1)
            return fn(str(get_nested(rec, k.strip())), v.strip())
    return True

def main() -> int:
    p = argparse.ArgumentParser(description="Zero-dependency streaming JSON/NDJSON/CSV filter")
    p.add_argument("file", nargs="?", help="Input file path (omit for stdin)")
    p.add_argument("-s", "--select", help="Comma-separated fields (supports nested a.b.0)")
    p.add_argument("-w", "--where", help="Filter e.g. status=500 or env!=dev")
    p.add_argument("-f", "--format", choices=["auto", "json", "ndjson", "csv"], default="auto")
    p.add_argument("-o", "--out", choices=["ndjson", "json", "csv"], default="ndjson")
    p.add_argument("-n", "--limit", type=int, default=0, help="Max records to output")
    args = p.parse_args()

    fields = [f.strip() for f in args.select.split(",") if f.strip()] if args.select else []
    path = Path(args.file) if args.file else None
    rows, writer, emitted = [], None, 0

    for rec in iter_records(path, args.format):
        if not match_where(rec, args.where):
            continue
        out_rec = {f: get_nested(rec, f) for f in fields} if fields else rec
        if args.out == "ndjson":
            sys.stdout.write(json.dumps(out_rec, ensure_ascii=False) + "\n")
        elif args.out == "csv":
            if writer is None:
                writer = csv.DictWriter(sys.stdout, fieldnames=list(out_rec.keys()), extrasaction="ignore")
                writer.writeheader()
            writer.writerow(out_rec)
        else:
            rows.append(out_rec)
        emitted += 1
        if args.limit and emitted >= args.limit:
            break
    if args.out == "json":
        sys.stdout.write(json.dumps(rows, ensure_ascii=False, indent=2) + "\n")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
