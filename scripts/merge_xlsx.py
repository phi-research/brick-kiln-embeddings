"""Rebuild one .xlsx file from the parts written by split_xlsx.py.

Give any one part, or the file name without the _part<i>of<N> suffix.
The script finds all N parts, stops if any is missing or if their headers
differ, and writes every row, in part order, to a single file.

Usage:
    python scripts/merge_xlsx.py data/test_dataset_spatial_split_part1of3.xlsx
    python scripts/merge_xlsx.py data/test_dataset_spatial_split -o merged.xlsx

The output defaults to <name>.xlsx next to the parts. An existing file is
not overwritten unless --force is given.

Requires: openpyxl
"""
import argparse
import glob
import os
import re
import sys

import openpyxl

PART_RE = re.compile(r"^(?P<base>.+)_part(?P<i>\d+)of(?P<n>\d+)\.xlsx$", re.IGNORECASE)


def same_path(a, b):
    return os.path.normcase(os.path.normpath(a)) == os.path.normcase(os.path.normpath(b))


def find_parts(name):
    """Return (base name, list of part paths in order) for a part or base name."""
    m = PART_RE.match(name)
    if m:
        base = m.group("base")
    else:
        base = name[:-5] if name.lower().endswith(".xlsx") else name

    splits = {}  # number of parts N -> {part number: path}
    for path in glob.glob(glob.escape(base) + "_part*of*.xlsx"):
        pm = PART_RE.match(path)
        if pm and same_path(pm.group("base"), base):
            splits.setdefault(int(pm.group("n")), {})[int(pm.group("i"))] = path

    if not splits:
        sys.exit(f"no parts found for {base}")
    if len(splits) > 1:
        sys.exit(f"parts from more than one split found for {base} "
                 f"(of {', '.join(map(str, sorted(splits)))}); remove the extra ones")
    (n, parts), = splits.items()
    missing = [i for i in range(1, n + 1) if i not in parts]
    if missing:
        sys.exit(f"missing part(s) {missing} of {n} for {base}")
    return base, [parts[i] for i in range(1, n + 1)]


def merge(parts, out):
    out_wb = openpyxl.Workbook(write_only=True)
    out_ws = None
    header = None
    total = 0
    for path in parts:
        wb = openpyxl.load_workbook(path, read_only=True)
        ws = wb[wb.sheetnames[0]]
        rows = ws.iter_rows(values_only=True)
        part_header = next(rows, None)
        if part_header is None:
            sys.exit(f"{path} is empty")
        if header is None:
            header = part_header
            out_ws = out_wb.create_sheet(ws.title)
            out_ws.append(header)
        elif part_header != header:
            sys.exit(f"header in {path} differs from the header in {parts[0]}")
        n = 0
        for row in rows:
            out_ws.append(row)
            n += 1
        wb.close()
        total += n
        print(f"  {path}: {n} rows", flush=True)
    print(f"writing {out} ({total} data rows)", flush=True)
    out_wb.save(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("name", help="any one part, or the file name without _part<i>of<N>")
    parser.add_argument("-o", "--output", help="output file (default: <name>.xlsx)")
    parser.add_argument("--force", action="store_true", help="overwrite the output if it exists")
    args = parser.parse_args()

    base, parts = find_parts(args.name)
    out = args.output or base + ".xlsx"
    if os.path.exists(out) and not args.force:
        sys.exit(f"{out} already exists; use --force to overwrite it or -o to pick another name")
    merge(parts, out)


if __name__ == "__main__":
    main()
