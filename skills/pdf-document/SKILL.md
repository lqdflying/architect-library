---
name: pdf-document
description: Read, extract, create, merge, split, rotate, watermark, fill forms, encrypt, decrypt, or OCR PDF files when the task requests that operation. Incidental PDF mentions do not trigger this skill. For an IaC environment handoff PDF, use iac-handoff-pdf. Complete the relevant validation and delivery checklist before delivery.
---

# PDF Document Skill

Read, create, merge, split, and fill PDF files. Deliver the requested `.pdf` unless the user asks for extracted text or images only.

## Load First

- `references/pdf-guide.md` — common operations (pypdf, pdfplumber, reportlab, CLI tools)
- `references/pdf-reference.md` — advanced APIs and troubleshooting
- `references/forms.md` — PDF form fill workflows and validation scripts

## Setup

`pypdf`, `pdfplumber`, and `reportlab` are in this skill's uv project at `references/`. System Python has no `pdfplumber`. The office-tools environment has none of these three. Do not install them into either place.

Run PDF Python with that project:

```bash
uv run --project <skill-root>/references python -c "import pypdf, pdfplumber, reportlab"
```

`<skill-root>` is `skills/pdf-document` in this repo, and `~/.cursor/skills/pdf-document`, `~/.copilot/skills/pdf-document`, `~/.claude/skills/pdf-document`, `~/.agents/skills/pdf-document`, or `~/.gemini/config/skills/pdf-document` when the skill is installed.

If that import fails, install once:

```bash
bash <skill-root>/references/install_deps.sh
# or from repo root:
#   bash scripts/install_deps.sh pdf
```

Optional system tools (documented in `pdf-guide.md`, not installed by default): `qpdf`, `pdftk`, Poppler (`pdftotext`, `pdfimages`). OCR: `pytesseract`, `pdf2image`.

## Form Fill Workflow

When filling PDF forms, follow `references/forms.md` and run validation scripts under `scripts/` (uv project is `references/`). Use the installed skill root — e.g. `~/.cursor/skills/pdf-document` on Cursor, `~/.copilot/skills/pdf-document` on Copilot, `~/.claude/skills/pdf-document` on Claude Code, `~/.agents/skills/pdf-document` on Codex, or `~/.gemini/config/skills/pdf-document` on Antigravity:

```bash
uv run --project <skill-root>/references python <skill-root>/scripts/check_fillable_fields.py form.pdf
uv run --project <skill-root>/references python <skill-root>/scripts/create_validation_image.py ...
```

In this repo clone, `<skill-root>` is `skills/pdf-document`.

## Delivery Checklist

1. Deliver the requested `.pdf` (or agreed export format).
2. For form fills: run check/validation scripts per `forms.md` before finishing.
3. Note skipped optional tools (OCR, qpdf) if used workarounds.
