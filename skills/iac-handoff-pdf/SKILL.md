---
name: iac-handoff-pdf
description: Write or update an IaC environment handoff PDF for application vendors or developers when PDF is requested or selected without a conflicting format. Not the review-handoff ledger. Default to repository scripts/ and docs/, honoring authorized output paths. Done when values trace to applied IaC or live queries, the secret scan is clean, every rendered page was viewed, and artifact locations are reported. Requires uv and Poppler.
---

# IaC Handoff PDF

Write the handoff a platform team sends once an environment is applied. The reader cannot see the IaC repository. The handoff gives exact names, addresses, identities, copy-ready commands, the check for each task, what is withheld or not ready yet, and which tasks other teams own.

**REQUIRED SUB-SKILL:** `verification-before-completion` before you claim the PDF is delivered.

## Load First

- `references/handoff-guide.md`: section catalog, task pattern, writing rules, secrets policy, versioning, layout, verification commands.
- `scripts/handoff_template.py`: runnable reportlab template with the page theme, helpers, and a placeholder story for every catalog section.
- `scripts/pil-logo.png`: the title-block logo the template loads from its own folder.

For other PDF work (merge, extract, forms), use `pdf-document`. Change the topology diagram only with `excalidraw-diagram`, and only when the user asks.

## Setup

- `uv`. The template declares `reportlab==4.5.1` as PEP 723 inline metadata, so `uv run --script` installs it in an isolated environment. Do not install reportlab into system Python.
- Poppler for `pdfinfo`, `pdftotext`, and `pdftoppm`. Install with `bash scripts/install_deps.sh office-system` from the architect-library root, or the system package `poppler-utils`.
- Optional fonts: Liberation Sans and DejaVu Sans Mono under `/usr/share/fonts`. Without them the template uses Helvetica and Courier.

`<skill-root>` is `skills/iac-handoff-pdf` in this repo, and `~/.cursor/skills/iac-handoff-pdf`, `~/.copilot/skills/iac-handoff-pdf`, `~/.claude/skills/iac-handoff-pdf`, `~/.agents/skills/iac-handoff-pdf`, or `~/.gemini/config/skills/iac-handoff-pdf` when installed.

## Artifact locations

Default to `scripts/build_<env>_handoff.py`, `scripts/pil-logo.png`, and `docs/<project>-<env>-<audience>-handoff.pdf` in the IaC repository. An explicit user-supplied PDF path overrides the default within authorized write scope. Keep the generator and logo in the repository when those writes are authorized. Otherwise place both in an authorized temporary directory and report their paths. Keep the logo beside the generator. Use the selected paths in the build and verification commands.

## Workflow

1. **Scope.** Confirm the environment, the reader, the sender, and the version. If the repo already has a handoff PDF and generator for that environment, this is an update: read both, and ask whether the current version has gone to the reader. If it has, add the next version at the top of `HISTORY`. If it has not, the change goes into that version and adds no entry.
2. **Gather facts from applied state.** Read the environment roots, their outputs, the apply guide, and the design document. Query live values that the repo does not record (read-only `terraform output`, `terraform state show`, `az ... show`). Do not run `plan` or `apply` for the handoff. List each value you will state with its source. Before you call anything pending or not confirmed, query it when it already exists, including shared platform infrastructure, or ask the user for its current state. Designed but unapplied items the sender delivers go to "What is not ready yet". A task another team owns goes to "Tasks outside <sender> scope".
3. **Pick sections.** Walk the catalog in `references/handoff-guide.md`. Keep a section only when the environment has something for it. Order tasks the way the reader performs them.
4. **Write the generator.** Copy `<skill-root>/scripts/handoff_template.py` to `scripts/build_<env>_handoff.py` and `<skill-root>/scripts/pil-logo.png` to `scripts/pil-logo.png` in the IaC repo, or use the locations selected above. Edit the existing generator when applicable. Set `PROJECT_ENV`, `SCOPE`, `REGION`, `SENDER`, `RECIPIENT`, `AUDIENCE`, and `HISTORY`. Replace every placeholder section with real content, following the task pattern. Delete the `section()` calls you did not keep, and the first-page line that links to a deleted section: numbers and `[[key]]` references follow. An existing generator without `HISTORY` and `section(key, title, ...)` predates this template: move its text into a fresh copy, and fill the `HISTORY` entries of the versions the reader received from its git log.
5. **Build.** `uv run --script scripts/build_<env>_handoff.py docs/<project>-<env>-<audience>-handoff.pdf`, adding `--diagram design-docs/<topology>.png` when the repo has a topology PNG. Check that PNG against the appendix rule in the guide first. Keep an existing PDF file name unless the user specifies another output path.
6. **Verify.** Run the commands under "Verification commands" in the guide: metadata, secret scan, placeholder scan, render each page, view each PNG. Fix and rebuild until all pass.
7. **Deliver.** Report the PDF path, the version, the page count, and the items in "What is not ready yet" and "Tasks outside <sender> scope". Commit only after the user confirms. When all three artifacts are in the repository, commit the generator, logo, and PDF together. Use `git add -n` to verify the selected artifacts and `git add -f` for ignored artifacts when authorized. When any artifact is outside the repository, report its location and omit it from the commit. The commit message lists the content changes.

## Rules that are easy to skip

| Shortcut | Do instead |
|----------|------------|
| Copy a value from the design document | Confirm it is applied: environment outputs, apply guide status, or a live query |
| Paste a connection string to show the format | Name the secret and where it lives; show the format with `<placeholder>` |
| Write "the database" or a short name | Use the exact resource name each time |
| Leave a template placeholder such as `<team>` | Replace it, or delete the sentence |
| Describe a task without a check | Add the check command and the expected result |
| Treat a built PDF as delivered | View every rendered page |
| Edit the PDF directly | Edit the generator and rebuild |
| Add a questions section | Send open questions in a separate message; the handoff states what exists |
| Type a section number in the text | Write `[[key]]`; the template prints the number as a link and fails the build on a key that matches no section |
| Leave a missing item or another team's task for the last pages | Repeat it in the "Not ready yet" or "Outside <sender> scope" line on the first page |
| List another team's task as not ready, or write that the sender sets it up | Put it under "Tasks outside <sender> scope", name the owning team, and tell the reader to request it there |
| Describe another team's request form, process or rules | Name the owning team and what to request from it, and stop there |
| Carry "pending" or "not confirmed" over from the design or an earlier draft | Query the live object, or ask the user for the current state |
| Name another application's namespace or resources, or test access to them | Target the reader's own resources and the shared objects the reader must use |
| Name a request to the sender by its type alone, such as "submit a service request" | Give the request's exact catalog name; ask the user when you do not have it |
| Attach a diagram with `{env}` placeholders or several environments | Ask the user whether to redraw it for the handed-over environment |
| Add a version for an edit made before the first send | Stay on version 1.0 until the reader has received it |
| Bold a request the reader must make to another team, or an action they lack permission for | One `note_box` at the top of that section, with the rule as its heading. Steps, checks and plain facts stay in body text |

## Delivery Checklist

1. Generator, logo, and PDF at the selected authorized locations, with the logo beside the generator. Report any artifact outside the IaC repository.
2. `pdfinfo` Title and Subject show the new version.
3. Secret scan prints nothing.
4. Placeholder scan shows only values the reader chooses.
5. Every rendered page viewed: logo and title block; on page 1, the "Not ready yet" line, the "Outside <sender> scope" line and the "Before you start" box, each when the handoff keeps it; header and footer, tables, code blocks, no orphan heading or lead-in line, appendix readable and showing the handed-over environment.
6. Every name, address, and port in the Environment, Provisioned resources, and host name tables traced to applied IaC or a live query.
