---
name: spreadsheet-document
description: "Open, create, edit, or analyze spreadsheet files (.xlsx, .xlsm, .xltx, .csv, .tsv). Use the Office environment's XlsxWriter for new workbooks with cell comments. Deliver .xlsx with zero formula errors after office_tools recalc when formulas are used. Run office_tools.py share-strings after the last save. Preserve cells, formulas, and comments when recovering blank viewer output. Check the final file in the intended viewer or its importer, or report that check as unverified. Financial models, data cleanup, tabular exports. Install office + office-system for recalc. Do not use when the primary deliverable is Word, PDF, a standalone script, or a Google Sheets API integration."
---

# Spreadsheet Creator

Create and edit `.xlsx` spreadsheets with formulas, formatting, and validation. Use when the deliverable is a spreadsheet file.

## Load First

- `references/xlsx-guide.md` — formulas, pandas/openpyxl, financial model conventions, recalc workflow

For OOXML spreadsheet tooling (unpack/pack/validate):

```bash
python3 ../_shared/office-tools/office_tools.py --help
```

If installed in an editor skills folder, `_shared` must be a sibling of `spreadsheet-document`.

## Setup

```bash
bash ../_shared/office-tools/install_deps.sh
bash ../_shared/office-tools/install_deps.sh --with-system   # LibreOffice Calc for recalc
# or from repo root:
#   bash scripts/install_deps.sh office
#   bash scripts/install_deps.sh office-system
```

Prefer the uv environment:

```bash
cd ../_shared/office-tools
uv run python3 office_tools.py --help
```

The Office environment includes XlsxWriter, openpyxl and pandas.

## Decision Workflow

| Task | Primary tool |
|------|--------------|
| Create a new workbook with cell comments | XlsxWriter. For pandas, select `engine="xlsxwriter"` and call `write_comment()` on the worksheet before closing the writer. |
| Analyze data or export a plain table | pandas (`read_excel` / `to_excel`) |
| Read an existing workbook, or write a workbook without cell comments | openpyxl |
| Edit an existing workbook that contains comments | Use a comment-preserving editor or a targeted OOXML edit that preserves the comment and drawing parts and their relationships. |
| Recalculate formula values | `office_tools.py recalc` (LibreOffice Calc) |
| Rewrite inline strings for viewers | `office_tools.py share-strings` |
| Edit XLSX XML directly | `office_tools.py unpack` → edit → `pack` |
| Validate OOXML | `office_tools.py validate` |

## Requirements for every workbook

- **Professional font** (Arial or Times New Roman) unless the user says otherwise.
- **Excel formulas, never hardcoded results.** Write `sheet['B10'] = '=SUM(B2:B9)'`, not a Python-computed total. The sheet must recalculate when its inputs change.
- **Follow the user's spec.** Exact sheet names, exact column headers, and the formula they spelled out.
- **Document every assumption and hardcoded number** where the reader will see it: a cell comment, or a note at the end of the table. Cite a real source when one exists (`Source: Company 10-K, FY2024, Page 45, Revenue Note, [URL]`). When the number came from the user, say so.
- **A workbook you create for someone to fill in** needs a short legend of which cells to edit, and one example row of realistic values. Do not add that row to a file you were asked to edit.
- **Editing an existing file: match its conventions.** They override the financial-model colors below. Find designated input cells first (a distinct font color, fill, or shading), write only there, and leave existing formulas untouched.
- **Zero formula errors** (`#REF!`, `#DIV/0!`, `#VALUE!`, `#N/A`, `#NAME?`, `#NULL!`, `#NUM!`). If you think an error predates you, prove it: load the original with `data_only=True` and read that cell.

## Viewer compatibility

`openpyxl` 3.1 writes inline strings. It can also rewrite existing comments when saving an unrelated edit. VS Code Office 4.2.3 can fail to import that comment layout even after `share-strings`. Preserve existing comments when editing a template. When a new source note only needs to be readable, put it in a visible cell. For a requested Excel comment in a new workbook, use the [pandas and XlsxWriter example](references/xlsx-guide.md#creating-a-workbook-with-cell-comments).

A successful `share-strings` result proves that worksheet string cells reference a shared-string table. It does not prove that every viewer imports the sheet or that a preceding save preserved comments. Package validation and LibreOffice rendering do not prove viewer compatibility either.

### Recover a blank or incomplete viewer

1. Preserve the original file before trying another edit. Reload it with `load_workbook(path, data_only=False)` and leave `read_only` false. Do not save that workbook. Record sheet names, used ranges, cell values, formulas, merged cells, and each comment's cell and text. `read_only=True` skips comments and cannot report merged ranges. An importer that shows no cells is not evidence that the workbook is empty.
2. Compare the cells and comment parts with the intended content. If values are missing, undo the last writer or rebuild from the preserved values. If values exist but the intended viewer shows blank, stop using the failed edit path.
3. For a small change to a workbook with required comments, use targeted OOXML edits that retain the comment XML, VML drawing, worksheet relationships, and content-type entries. For a larger rebuild, use XlsxWriter and recreate the required comments with `write_comment` before closing the workbook. Do not save a commented workbook through `openpyxl` as an intermediate step.
4. Use a visible source cell only when the user accepts replacing a comment with readable text. Do not silently delete comments or add visible notes the user did not request.
5. After the last write, compare every preserved value and formula and each required comment's cell and text against the pre-rebuild snapshot. Run `share-strings`, package validation, the intended viewer's importer, and the same viewer or its render when available. Report any unavailable viewer check as unverified.

After the last save, and after `recalc` when the workbook has formulas, rewrite those cells to shared strings:

```bash
cd ../_shared/office-tools
uv run python3 office_tools.py share-strings output.xlsx
```

The command rewrites the file in place and prints JSON. Delivery requires `status` of `success` and `inline_strings` of 0. When `text_cells` is greater than 0, `shared_string_part` is true and those cells use `t="s"`. A workbook with no text does not get `xl/sharedStrings.xml`. The command checks every `xl/worksheets/sheet*.xml`. A zero `inline_strings` count is success.

An openpyxl save turns shared strings back into `inlineStr`. Run `share-strings` again after that save.

- **Check the intended viewer.** LibreOffice saves a new package during `recalc`. After `recalc` and `share-strings`, open the deliverable in the recipient's viewer or load it with that viewer's importer. Verify the expected sheet, headers and data rows. Check cached formula results separately. When the recipient needs to see a comment, check the note text in their viewer. If a check is unavailable, report what you verified and what still needs confirmation.
- **Do not normalize through LibreOffice.** `soffice --convert-to xlsx` adds `dateCompatibility`, a workbook `ext` element and `xml:space="preserve"` that this validator rejects, and it drops freeze panes. Change the writer instead of re-saving the file.

## Formulas LibreOffice can verify

`recalc` evaluates formulas with LibreOffice. A function it cannot evaluate is stored as `#NAME?`.

- Prefer Excel-2007-era functions: `SUMIFS`, `INDEX`, `MATCH`, `IFERROR`, `SUMPRODUCT`. They need no prefix.
- These six later functions work only with an `_xlfn.` prefix, because openpyxl writes the formula text verbatim and Excel stores those names prefixed: `_xlfn.TEXTJOIN`, `_xlfn.CONCAT`, `_xlfn.IFS`, `_xlfn.SWITCH`, `_xlfn.MAXIFS`, `_xlfn.MINIFS`. Written bare, each yields `#NAME?`.
- Do not use `XLOOKUP`, `XMATCH`, `SORT`, `FILTER`, `UNIQUE`, or `SEQUENCE`. This LibreOffice cannot evaluate them under any prefix. They are spilling array functions, and an openpyxl file has no spill metadata, so a newer build can fill only the top-left cell and still report `total_errors: 0`. Use `INDEX`/`MATCH`. Sort, filter, and de-duplicate in Python before writing cells.
- A formula LibreOffice could not parse is written back lowercased. That, next to `#NAME?`, means the function name did not survive.

## Recalculate

openpyxl writes formulas as strings with no cached values. Until you recalculate, those cells read as `None` to `pandas`, `load_workbook(data_only=True)`, and most previewers.

```bash
cd ../_shared/office-tools
uv run python3 office_tools.py recalc output.xlsx
# optional: timeout seconds, then --force
# uv run python3 office_tools.py recalc output.xlsx 60 --force
```

LibreOffice rewrites the file in place and prints JSON:

| Field | Meaning |
|-------|---------|
| `status` | `success` or `errors_found` |
| `total_formulas` / `total_errors` | Counts after recalc |
| `error_summary` | Up to 100 cells per error type. `locations_truncated` is how many were withheld. Trust `total_errors`. |
| `error` (no `status`) | Nothing was recalculated: missing file, not writable, LibreOffice failure, or external-link refusal |

Fix named cells and run `recalc` again. Delivery requires `status: success` from a run in this message. A non-zero exit covers both an `error` key and `errors_found`. Read the JSON.

**`status: success` means the formulas evaluated. It does not mean they are right.** An off-by-one range is a clean file with wrong numbers. Check 2–3 formulas against the values you expect before filling a grid.

### External links

A formula such as `='[1]Returns Analysis'!$B$2` points at another workbook. The `[1]` is an index into the external-reference list, not a sheet in this file. openpyxl strips the cached value on save. LibreOffice then fails the link, writes `#NAME?`, and deletes it.

`recalc` refuses when `xl/externalLinks/` is present and a linked formula's cached value is already gone. Copy those cells' values from the original before you save over them. `--force` recalculates anyway and accepts the loss. Charts and conditional formats can hold external references the cell scan does not list.

## Financial models

Unless the user says otherwise, or the existing file already does something else. Number formats in full: `references/xlsx-guide.md`.

- Blue text `RGB(0,0,255)`: inputs and scenario levers. Black: formulas. Green `RGB(0,128,0)`: another sheet in this workbook. Red `RGB(255,0,0)`: another file. Yellow fill `RGB(255,255,0)`: key assumptions and cells to fill in.
- Currency `$#,##0`, unit named in the header (`Revenue ($mm)`). Zeros render as `-`, including percentages (`$#,##0;($#,##0);-`). Negatives in parentheses. Percentages `0.0%`, **stored as fractions** (`0.15` renders `15.0%`). Multiples `0.0x`. Years as text (`"2024"`, never `2,024`).
- Every assumption lives in its own labeled cell (`=B5*(1+$B$6)`, never `=B5*1.05`). The same formula across every projection period. Guard denominators that can be zero.

## openpyxl

- Reading a model takes two loads. The default returns formula strings and no values. `data_only=True` returns cached values and drops the formulas. One pass cannot give you both.
- Saving a workbook opened with `data_only=True` replaces every formula with a literal.
- `data_only=True` on a file openpyxl just wrote returns `None` until `recalc`. A formula whose result is `""` also reads back as `None`.
- Merged cells: write the top-left anchor only. Other cells in the range are read-only.
- `.xlsm` loses its macros unless `load_workbook(..., keep_vba=True)`.
- A sheet name with a space must be quoted: `='Assumptions Inputs'!$B$5`. Unquoted, it evaluates to `#VALUE!`.

## Delivery Workflow

1. Select the writer using the [decision workflow](#decision-workflow).
2. Use Excel formulas in cells — do not hardcode Python-calculated values.
3. Save the workbook.
4. If the file contains formulas, recalculate:

```bash
cd ../_shared/office-tools
uv run python3 office_tools.py recalc output.xlsx
```

5. Fix `error_summary` and recalc again until `status` is `success`.
6. Check 2–3 calculated values against the spec.
7. Run `share-strings` after the last save. When formulas were recalculated, run it after that `recalc` ([Viewer compatibility](#viewer-compatibility)). `inline_strings` must be 0.
8. When using unpack/pack, run `validate` on the file from step 7 before delivery. A rebuild or comment-preserving edit must also compare all preserved values, formulas, and required comments with the original.
9. Check that same file in the intended viewer or its importer. Report package validation and viewer results separately if they differ.

## Completion discipline

**REQUIRED SUB-SKILL:** Read `../verification-before-completion/SKILL.md` (or `verification-before-completion` when installed globally) before any completion claim.

| Excuse | Reality |
|--------|---------|
| "File saved" | Not done if formulas are present — run `recalc` |
| "Recalc passed earlier" | Re-run `recalc` in this message |
| "Values look right" | Python-calculated cells are not verified Excel formulas |
| "`status: success`" | Formulas evaluated. Still check 2–3 results |
| "XLOOKUP is clearer" | LibreOffice verification cannot evaluate it |
| "That `#REF!` was already there" | Prove it on the original with `data_only=True` |
| "Exit code 0" | Read JSON `status`. An `error` key means nothing was recalculated |
| "`validate` passed" | Schema validity does not prove a viewer shows the cells |
| "`share-strings` succeeded" | String conversion succeeded. The intended viewer can still fail, and an earlier save can already have lost content or comments |
| "LibreOffice rendered it" | LibreOffice accepts inline strings and comment layouts that other viewers leave blank |
| "`share-strings` already ran" | Run it again after the last openpyxl save and after `recalc` |

## Delivery Checklist

1. Deliver `.xlsx` (or `.xlsm` with `keep_vba=True` if macros are required).
2. Zero formula errors when formulas are present — fresh `recalc` JSON `status: success` in this message.
3. Formulas use functions LibreOffice can evaluate (see above).
4. Match existing conventions when editing a file. New financial models use the color and number rules above.
5. `share-strings` ran after the last save, and after `recalc` when formulas were recalculated. JSON `status` is `success`, `inline_strings` is 0, and `text_cells` greater than 0 means `shared_string_part` is true ([Viewer compatibility](#viewer-compatibility)).
6. After a rebuild or recovery, every preserved value and formula and each required comment's cell and text match the original.
7. Mention skipped checks (no LibreOffice Calc, recalc not run, `--force` used on external links).
8. Verify the expected sheet contents in the intended viewer or its importer, or identify that check as unverified.
