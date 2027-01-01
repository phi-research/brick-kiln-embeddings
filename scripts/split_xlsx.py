"""Split a single-sheet .xlsx file into smaller files by rows.

Each part keeps the header row, and rows stay in their original order.
Parts are written next to the input as <name>_part<i>of<N>.xlsx. After
writing, the script reads every part back and checks that together they
hold exactly the same rows as the input.

Usage:
    python scripts/split_xlsx.py data/test_dataset_spatial_split.xlsx --parts 3

Rebuild the original with scripts/merge_xlsx.py.

Requires: openpyxl
"""
import argparse
import hashlib
import math
import os
import sys

import openpyxl

GITHUB_LIMIT_MB = 100


def open_sheet(path):
    """Open the first sheet of a workbook in read-only mode."""
    wb = openpyxl.load_workbook(path, read_only=True)
    return wb, wb[wb.sheetnames[0]]


def split(src, n_parts):
    stem = os.path.splitext(src)[0]
    wb, ws = open_sheet(src)

    n_rows = ws.max_row
    if n_rows is None:  # the file has no size record: count the rows
        n_rows = sum(1 for _ in ws.iter_rows(values_only=True))
    n_data = n_rows - 1
    if not 1 <= n_parts <= n_data:
        sys.exit(f"--parts must be between 1 and {n_data} (the number of data rows)")
    per_part = math.ceil(n_data / n_parts)
    print(f"{src}: {n_data} data rows -> {n_parts} parts of up to {per_part} rows")

    rows = ws.iter_rows(values_only=True)
    header = next(rows)
    src_hash = hashlib.sha256()
    src_count = 0
    outputs = []
    out_wb = out_ws = None
    for row in rows:
        if src_count % per_part == 0:
            if out_wb is not None:
                out_wb.save(outputs[-1])
            out_wb = openpyxl.Workbook(write_only=True)
            out_ws = out_wb.create_sheet(ws.title)
            out_ws.append(header)
            outputs.append(f"{stem}_part{len(outputs) + 1}of{n_parts}.xlsx")
            print(f"  writing {outputs[-1]}", flush=True)
        out_ws.append(row)
        src_hash.update(repr(row).encode("utf-8") + b"\n")
        src_count += 1
    out_wb.save(outputs[-1])
    wb.close()
    return header, src_count, src_hash.hexdigest(), outputs


def verify(header, src_count, src_digest, outputs):
    """Read the parts back and compare their rows with the source."""
    part_hash = hashlib.sha256()
    part_count = 0
    too_big = []
    for path in outputs:
        wb, ws = open_sheet(path)
        rows = ws.iter_rows(values_only=True)
        if next(rows) != header:
            sys.exit(f"header in {path} does not match the source")
        n = 0
        for row in rows:
            part_hash.update(repr(row).encode("utf-8") + b"\n")
            n += 1
        wb.close()
        part_count += n
        size_mb = os.path.getsize(path) / 1e6
        if size_mb >= GITHUB_LIMIT_MB:
            too_big.append(path)
        print(f"  {path}: {n} rows, {size_mb:.1f} MB")

    same = part_count == src_count and part_hash.hexdigest() == src_digest
    print(f"source rows: {src_count}, rows in parts: {part_count}, identical: {same}")
    if too_big:
        print(f"warning: {len(too_big)} part(s) are {GITHUB_LIMIT_MB} MB or more; "
              f"run again with more --parts")
    return same


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("input", help="the .xlsx file to split")
    parser.add_argument("--parts", type=int, default=3, help="number of parts (default 3)")
    args = parser.parse_args()

    header, count, digest, outputs = split(args.input, args.parts)
    sys.exit(0 if verify(header, count, digest, outputs) else 1)


if __name__ == "__main__":
    main()
