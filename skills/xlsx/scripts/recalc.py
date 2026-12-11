#!/usr/bin/env python3
"""Excel formula recalculation for the xlsx skill (Muse-native).

Recalculates all formulas in an .xlsx/.xlsm workbook using LibreOffice.

Method (written fresh for Muse; no code copied from any other skill):
  1. Copy the workbook to a temp dir and convert the copy with LibreOffice
     (``soffice --headless --convert-to xlsx``). LibreOffice recalculates
     on conversion and writes cached values into the converted copy.
  2. Scan the converted copy's sheet XML for formula cells: count them,
     collect error values (#VALUE!, #DIV/0!, ...), and note formulas
     LibreOffice could not compute (no cached value at all).
  3. Write only the computed values back into the ORIGINAL file's sheet
     XML (insert/update the <v> element of each formula cell). Formulas,
     formatting, drawings and everything else in the file are untouched.

Output is JSON, same shape as the reference design:
  {"status": "success" | "errors_found", "total_formulas": N,
   "total_errors": N, "error_summary": {...}, "not_computed": {...}}
On any failure the JSON has an "error" key and no "status", and the
process exits non-zero. "errors_found" exits 0 -- never treat a clean
exit as a clean workbook.

Requires: LibreOffice (soffice) on PATH. Stdlib only -- no third-party
dependencies.
"""

import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

SOFFICE_MISSING = "soffice not found on PATH; LibreOffice is required to recalculate"
MAX_LOCATIONS = 100

EXCEL_ERRORS = ["#VALUE!", "#DIV/0!", "#REF!", "#NAME?", "#NULL!", "#NUM!", "#N/A"]
UNBALANCED = "unbalanced brackets"
TOO_LONG = "sheet name over 31 characters"

MAIN_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
CELL_REF_RE = re.compile(r"([A-Z]{1,3})([0-9]+)")
_QUOTED_RE = re.compile(r'"[^"]*"|\[[^\[\]]*\]')


def _row_major(coordinate):
    m = CELL_REF_RE.fullmatch(coordinate)
    if m is None:
        raise ValueError(f"{coordinate[:20]!r} is not the address of a cell")
    column, row = m.groups()
    number = 0
    for letter in column:
        number = number * 26 + ord(letter) - ord("A") + 1
    return int(row), number


def _coordinate(row, column):
    letters = ""
    while column:
        column, index = divmod(column - 1, 26)
        letters = chr(ord("A") + index) + letters
    return f"{letters}{row}"


def _is_workbook(path):
    try:
        with zipfile.ZipFile(path) as archive:
            return "xl/workbook.xml" in archive.namelist() or any(
                n.endswith("workbook.xml") for n in archive.namelist()
            )
    except Exception:
        return False


def _workbook_part(archive):
    for name in archive.namelist():
        if name.endswith("workbook.xml") and "/_rels/" not in name:
            return name
    return None


def _worksheets(archive):
    """Return [(sheet_name, part_name)] using workbook.xml + its rels."""
    wb_part = _workbook_part(archive)
    if wb_part is None:
        return []
    folder = wb_part.rsplit("/", 1)[0] if "/" in wb_part else ""
    try:
        wb = ET.fromstring(archive.read(wb_part))
    except ET.ParseError:
        return []
    rels_name = f"{folder}/_rels/workbook.xml.rels" if folder else "_rels/workbook.xml.rels"
    rels = {}
    try:
        rels_root = ET.fromstring(archive.read(rels_name))
        for rel in rels_root:
            rels[rel.get("Id")] = rel.get("Target")
    except Exception:
        pass
    found = []
    for sheet in wb.iter(f"{MAIN_NS}sheet"):
        rid = next((v for k, v in sheet.attrib.items() if k.endswith("}id")), None)
        target = rels.get(rid)
        if not target:
            continue
        part = target.lstrip("/") if target.startswith("/") else f"{folder}/{target}" if folder else target
        # normalise ./ and ../ segments
        part = os.path.normpath(part).replace(os.sep, "/")
        found.append((sheet.get("name"), part))
    return found


def _sheet_names(archive):
    wb_part = _workbook_part(archive)
    if wb_part is None:
        return []
    try:
        wb = ET.fromstring(archive.read(wb_part))
    except ET.ParseError:
        return []
    return [s.get("name") for s in wb.iter(f"{MAIN_NS}sheet")]


def _has_formulas(path):
    try:
        with zipfile.ZipFile(path) as archive:
            for _, part in _worksheets(archive):
                raw = archive.read(part)
                if re.search(rb"<(?:\w+:)?f[\s/>]", raw):
                    return True
        return False
    except Exception:
        return True


def _scan_converted(path):
    """Scan a LibreOffice-converted copy.

    Returns (error_details, formula_count, not_computed) where
    error_details maps error string -> [Sheet!Cell, ...] and
    not_computed is [Sheet!Cell, ...] for formulas with no cached value.
    """
    error_details = {err: [] for err in EXCEL_ERRORS}
    not_computed = []
    formula_count = 0
    with zipfile.ZipFile(path) as archive:
        for sheet_name, part_name in _worksheets(archive):
            try:
                root = ET.fromstring(archive.read(part_name))
            except ET.ParseError:
                continue
            for cell in root.iter(f"{MAIN_NS}c"):
                ref = cell.get("r")
                if ref is None:
                    continue
                f = cell.find(f"{MAIN_NS}f")
                if f is None:
                    continue
                formula_count += 1
                where = f"{sheet_name}!{ref}"
                v = cell.find(f"{MAIN_NS}v")
                if v is None or v.text is None:
                    # No cached value: LibreOffice could not compute it
                    # (unknown function, external link, ...). An empty
                    # string result "" DOES carry <v></v> with t="str",
                    # so a missing <v> is genuinely not computed.
                    not_computed.append(where)
                    continue
                text = v.text
                cell_type = cell.get("t", "n")
                if cell_type == "e" and text in EXCEL_ERRORS:
                    error_details[text].append(where)
                elif cell_type == "str" and text in EXCEL_ERRORS:
                    error_details[text].append(where)
    return error_details, formula_count, not_computed


def _formula_texts(path):
    """Map (sheet, cell) -> formula string, for the unbalanced check."""
    out = {}
    with zipfile.ZipFile(path) as archive:
        for sheet_name, part_name in _worksheets(archive):
            try:
                root = ET.fromstring(archive.read(part_name))
            except ET.ParseError:
                continue
            for cell in root.iter(f"{MAIN_NS}c"):
                f = cell.find(f"{MAIN_NS}f")
                if f is not None and f.text:
                    out[(sheet_name, cell.get("r"))] = f.text
    return out


def _unbalanced(formula):
    bare = _QUOTED_RE.sub("", formula)
    return bare.count("(") != bare.count(")")


def _write_values(original_path, converted_path):
    """Copy cached values from the converted copy into the original file.

    Only sheet-XML <v> elements of formula cells are touched; every other
    part is copied byte-for-byte. Returns the list of not_computed cells
    (formulas the converted copy has no value for) so their old values
    are left exactly as they were.
    """
    # Collect computed values: {(sheet, ref): (type, text)}
    values = {}
    with zipfile.ZipFile(converted_path) as archive:
        for sheet_name, part_name in _worksheets(archive):
            try:
                root = ET.fromstring(archive.read(part_name))
            except ET.ParseError:
                continue
            for cell in root.iter(f"{MAIN_NS}c"):
                ref = cell.get("r")
                if ref is None:
                    continue
                if cell.find(f"{MAIN_NS}f") is None:
                    continue
                v = cell.find(f"{MAIN_NS}v")
                if v is None or v.text is None:
                    continue
                values[(sheet_name, ref)] = (cell.get("t", "n"), v.text)

    ET.register_namespace("", "http://schemas.openxmlformats.org/spreadsheetml/2006/main")
    ET.register_namespace("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships")

    with zipfile.ZipFile(original_path) as archive:
        items = archive.infolist()
        names = [i.filename for i in items]
        sheets = _worksheets(archive)
        new_parts = {}
        for sheet_name, part_name in sheets:
            root = ET.fromstring(archive.read(part_name))
            changed = False
            for cell in root.iter(f"{MAIN_NS}c"):
                ref = cell.get("r")
                if ref is None:
                    continue
                if cell.find(f"{MAIN_NS}f") is None:
                    continue
                got = values.get((sheet_name, ref))
                if got is None:
                    continue
                cell_type, text = got
                v = cell.find(f"{MAIN_NS}v")
                if v is None:
                    v = ET.Element(f"{MAIN_NS}v")
                    f = cell.find(f"{MAIN_NS}f")
                    idx = list(cell).index(f) + 1
                    cell.insert(idx, v)
                if v.text != text or cell.get("t") != (cell_type if cell_type != "n" else None):
                    v.text = text
                    if cell_type == "n":
                        cell.attrib.pop("t", None)
                    else:
                        cell.set("t", cell_type)
                    changed = True
            if changed:
                new_parts[part_name] = ET.tostring(root, xml_declaration=True, encoding="UTF-8")

    if not new_parts:
        return

    handle, new_path = tempfile.mkstemp(
        dir=os.path.dirname(original_path) or ".",
        prefix=".recalc-",
        suffix=Path(original_path).suffix,
    )
    try:
        with (
            os.fdopen(handle, "wb") as out,
            zipfile.ZipFile(original_path) as old,
            zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as new,
        ):
            new.comment = old.comment
            for item in old.infolist():
                if item.filename in new_parts:
                    new.writestr(item, new_parts[item.filename])
                    continue
                with old.open(item) as source:
                    new.writestr(item, source.read())
        shutil.copystat(original_path, new_path)
        os.replace(new_path, original_path)
    except BaseException:
        with __import__("contextlib").suppress(OSError):
            os.unlink(new_path)
        raise


def _report(path, not_computed):
    try:
        error_details, formula_count, nc = _scan_converted(path)
    except Exception as e:
        return {"error": f"Could not scan the recalculated file: {e}"}
    not_computed = sorted(set(not_computed) | set(nc))
    for where in not_computed:
        # A not-computed cell must not also be reported as an error.
        for err in EXCEL_ERRORS:
            if where in error_details[err]:
                error_details[err].remove(where)

    unbalanced = []
    try:
        for (sheet, ref), formula in _formula_texts(path).items():
            if _unbalanced(formula):
                unbalanced.append(f"{sheet}!{ref}")
    except Exception:
        pass

    too_long = []
    try:
        with zipfile.ZipFile(path) as archive:
            too_long = [n for n in _sheet_names(archive) if len(n or "") > 31]
    except Exception:
        pass

    error_details[UNBALANCED] = sorted(unbalanced)
    error_details[TOO_LONG] = [f"sheet {n!r}" for n in too_long]

    total_errors = sum(len(v) for v in error_details.values())
    result = {
        "status": "success" if total_errors == 0 else "errors_found",
        "total_errors": total_errors,
        "error_summary": {},
    }
    for err_type, locations in error_details.items():
        if locations:
            entry = {"count": len(locations), "locations": sorted(locations)[:MAX_LOCATIONS]}
            if len(locations) > MAX_LOCATIONS:
                entry["locations_truncated"] = len(locations) - MAX_LOCATIONS
            result["error_summary"][err_type] = entry
    result["total_formulas"] = formula_count
    if not_computed:
        result["not_computed"] = {
            "count": len(not_computed),
            "locations": not_computed[:MAX_LOCATIONS],
        }
        if len(not_computed) > MAX_LOCATIONS:
            result["not_computed"]["locations_truncated"] = len(not_computed) - MAX_LOCATIONS
    return result


def recalc(filename, timeout=30):
    if not Path(filename).exists():
        return {"error": f"File {filename} does not exist"}
    abs_path = os.path.realpath(filename)
    if not _is_workbook(abs_path):
        return {"error": f"{filename} is not an .xlsx or .xlsm workbook; recalc.py cannot read it"}
    if not _has_formulas(abs_path):
        return {"status": "success", "total_errors": 0, "error_summary": {}, "total_formulas": 0}
    if not (os.access(abs_path, os.W_OK) and os.access(os.path.dirname(abs_path) or ".", os.W_OK)):
        return {"error": f"{filename} or its folder is not writable; recalc.py needs to write to both"}
    soffice = shutil.which("soffice")
    if not soffice:
        return {"error": SOFFICE_MISSING}

    with tempfile.TemporaryDirectory(prefix="recalc-lo-") as work:
        copy_dir = os.path.join(work, "copy")
        os.mkdir(copy_dir)
        copy_path = os.path.join(copy_dir, os.path.basename(abs_path))
        try:
            shutil.copyfile(abs_path, copy_path)
        except OSError as e:
            return {"error": f"Could not copy {filename} for LibreOffice to work on: {e}"}
        profile_url = f"file://{work}/profile"
        out_dir = os.path.join(work, "out")
        os.mkdir(out_dir)
        cmd = [
            soffice, "--headless", "--norestore",
            f"-env:UserInstallation={profile_url}",
            "--convert-to", "xlsx", "--outdir", out_dir, copy_path,
        ]
        if shutil.which("timeout"):
            cmd = ["timeout", str(max(5, timeout))] + cmd
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 15)
        except subprocess.TimeoutExpired:
            return {"error": f"LibreOffice timed out after {timeout}s; formulas were NOT recalculated. Re-run with a longer timeout."}
        except FileNotFoundError:
            return {"error": SOFFICE_MISSING}
        if result.returncode == 124:
            return {"error": f"LibreOffice timed out after {timeout}s; formulas were NOT recalculated. Re-run with a longer timeout."}
        converted = os.path.join(out_dir, os.path.basename(copy_path))
        if not os.path.exists(converted):
            detail = (result.stderr or "").strip() or f"soffice exited {result.returncode}"
            return {"error": f"LibreOffice failed to recalculate: {detail}"}
        try:
            _write_values(abs_path, converted)
        except Exception as e:
            return {"error": f"Could not write the new values into {filename}, which is unchanged: {e}"}
        # not_computed comes from the scan of the converted copy
        report = _report(converted, [])
        # _report re-scans the converted copy; the original file now
        # holds the same cached values.
        return report


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    args = [a for a in sys.argv[1:] if a != "--force"]
    if not args:
        print("Usage: python recalc.py <excel_file> [timeout_seconds] [--force]")
        print("\nRecalculates all formulas in an Excel file using LibreOffice.")
        print("LibreOffice works on a copy; only the values it computes are written into the file.")
        print("\nReturns JSON with error details:")
        print("  - status: 'success' or 'errors_found'")
        print("  - total_errors: Total number of Excel errors found")
        print("  - total_formulas: Number of formulas in the file")
        print("  - error_summary: Breakdown by error type with locations")
        print("    - #VALUE!, #DIV/0!, #REF!, #NAME?, #NULL!, #NUM!, #N/A, unbalanced brackets")
        print("  - not_computed: only if LibreOffice could not compute some formulas: a function")
        print("    it lacks, or a link to another workbook. Those cells are left as they were, and")
        print("    Excel computes them when it opens a file openpyxl saved.")
        print("\nOn any failure the JSON has an 'error' key and no 'status'.")
        print("--force is accepted and ignored.")
        sys.exit(1)

    filename = args[0]
    try:
        timeout = int(args[1]) if len(args) > 1 else 30
    except ValueError:
        print(json.dumps({"error": f"timeout must be an integer number of seconds, got {args[1]!r}"}, indent=2))
        sys.exit(1)

    result = recalc(filename, timeout)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    sys.exit(1 if "error" in result else 0)


if __name__ == "__main__":
    main()
