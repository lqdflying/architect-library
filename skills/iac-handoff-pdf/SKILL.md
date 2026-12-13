---
name: iac-handoff-pdf
description: Write or update an IaC environment handoff PDF for vendors or developers when PDF is requested or selected without a conflicting format. Excludes review-handoff ledgers. Verify provisioned scope, reader access, dependency reminders, applicable first-page prerequisites and a clean secret scan. View every rendered page and report artifact locations. Requires uv and Poppler.
---

# IaC Handoff PDF

Hand over only what the sender has provisioned for this environment. The reader cannot see the IaC repository. Give exact connection details, access limits and checks for using the delivered resources.

- **Delivered resources.** Verify both the resource and the sender’s responsibility. A live lookup proves existence only. Give instructions only for actions the reader can perform with the granted access.
- **Shared context.** Include the confirmed cluster, namespace, identity, endpoint or route the reader needs. Label shared infrastructure and keep the full topology in the appendix.
- **Other teams.** Give a reminder naming the dependency, owner and what to request. Stop there. Omit procedures for implementing, deploying or administering another team’s work, including the vendor’s.
- **On request.** Describe the request path when needed. A design, missing value or possible future request creates no delivery commitment. State any current limitation where it affects use.

**REQUIRED SUB-SKILL:** `verification-before-completion` before you claim the PDF is delivered.

## Load First

- `references/handoff-guide.md`: section catalog, task pattern, writing rules, secrets policy, versioning, layout, verification commands.
- `scripts/handoff_template.py`: runnable reportlab template with the page theme, helpers, and a sample story to trim to the verified scope.
- `scripts/pil-logo.png`: the title-block logo the template loads from its own folder.

For other PDF work (merge, extract, forms), use `pdf-document`. Change the topology only when requested. For Azure, use `azure-iac-diagram` with its `excalidraw-diagram` base. Keep shared and external paths visible regardless of delivery ownership.

## Setup

- `uv`. The template declares `reportlab==4.5.1` as PEP 723 inline metadata, so `uv run --script` installs it in an isolated environment. Do not install reportlab into system Python.
- Poppler for `pdfinfo`, `pdftotext`, and `pdftoppm`. Install with `bash scripts/install_deps.sh office-system` from the architect-library root, or the system package `poppler-utils`.
- Optional fonts: Liberation Sans and DejaVu Sans Mono under `/usr/share/fonts`. Without them the template uses Helvetica and Courier.

`<skill-root>` is `skills/iac-handoff-pdf` in this repo, and `~/.cursor/skills/iac-handoff-pdf`, `~/.copilot/skills/iac-handoff-pdf`, `~/.claude/skills/iac-handoff-pdf`, `~/.agents/skills/iac-handoff-pdf`, or `~/.gemini/config/skills/iac-handoff-pdf` when installed.

## Artifact locations

Default to `scripts/build_<env>_handoff.py`, `scripts/pil-logo.png`, and `docs/<project>-<env>-<audience>-handoff.pdf` in the IaC repository. An explicit user-supplied PDF path overrides the default within authorized write scope. Keep the generator and logo in the repository when those writes are authorized. Otherwise place both in an authorized temporary directory and report their paths. Keep the logo beside the generator. Use the selected paths in the build and verification commands.

## Workflow

1. **Scope.** Confirm the environment, the reader, the sender, and the version. If the repo already has a handoff PDF and generator for that environment, this is an update: read both, and ask whether the current version has gone to the reader. If it has, add the next version at the top of `HISTORY`. If it has not, the change goes into that version and adds no entry.
2. **Gather facts from applied state.** Read the environment roots, their outputs, the apply guide, and the design document. Query live values that the repo does not record (read-only `terraform output`, `terraform state show`, `az ... show`). Do not run `plan` or `apply` for the handoff. List each value you will state with its source. Before you call anything pending or not confirmed, query it when it already exists, including shared platform infrastructure, or ask the user for its current state. Separate delivered resources from shared context, on-request items and external dependencies before writing.
3. **Pick sections.** Walk the catalog and every “Before you start” question in `references/handoff-guide.md`, including on updates. Include the amber box on page one whenever a question applies. End it with the integration troubleshooting reminder when changes require coordination. Keep only applicable sections.
4. **Write the generator.** Copy `<skill-root>/scripts/handoff_template.py` to `scripts/build_<env>_handoff.py` and `<skill-root>/scripts/pil-logo.png` to `scripts/pil-logo.png` in the IaC repo, or use the locations selected above. Edit the existing generator when applicable. Set `PROJECT_ENV`, `SCOPE`, `REGION`, `SENDER`, `RECIPIENT`, `AUDIENCE`, and `HISTORY`. Keep the sample sections that apply and replace their placeholders. Use the task pattern only for permitted resource use. Remove omitted sections and all links to them, including in older generators. An existing generator without `HISTORY` and `section(key, title, ...)` predates this template: move its text into a fresh copy, and fill the `HISTORY` entries of the versions the reader received from its git log.
5. **Build.** `uv run --script scripts/build_<env>_handoff.py docs/<project>-<env>-<audience>-handoff.pdf`, adding `--diagram design-docs/<topology>.png` when the repo has a topology PNG. Check that PNG against the appendix rule in the guide first. Keep an existing PDF file name unless the user specifies another output path.
6. **Verify.** Run the commands under "Verification commands" in the guide: metadata, secret scan, placeholder scan, render each page, view each PNG. Fix and rebuild until all pass.
7. **Deliver.** Report the PDF path, the version, the page count, and any verified limitation that affects the reader. Commit only after the user confirms. When all three artifacts are in the repository, commit the generator, logo, and PDF together. Use `git add -n` to verify the selected artifacts and `git add -f` for ignored artifacts when authorized. When any artifact is outside the repository, report its location and omit it from the commit. The commit message lists the content changes.

## Rules that are easy to skip

| Shortcut | Do instead |
|----------|------------|
| Copy a value from the design document | Confirm it is applied: environment outputs, apply guide status, or a live query |
| Paste a connection string to show the format | Name the secret and where it lives; show the format with `<placeholder>` |
| Write "the database" or a short name | Use the exact resource name each time |
| Leave a template placeholder such as `<team>` | Replace it, or delete the sentence |
| Give steps for work another team performs | Keep only the owner and the request. Give checks for the reader’s use of delivered resources |
| Treat a built PDF as delivered | View every rendered page |
| Edit the PDF directly | Edit the generator and rebuild |
| Add a questions section | Send open questions in a separate message; the handoff states what exists |
| Type a section number in the text | Write `[[key]]`; the template prints the number as a link and fails the build on a key that matches no section |
| Turn a possible request into an outstanding deliverable | State the current setting and how the reader can request a change. Omit future work unless the user explicitly requests it |
| Treat all components in the diagram as delivered | Keep the full path in the appendix and label shared dependencies in the text |
| Carry "pending" or "not confirmed" over from the design or an earlier draft | Query the live object, or ask the user for the current state |
| Name another application's namespace or resources, or test access to them | Target the reader's own resources and the shared objects the reader must use |
| Name a request to the sender by its type alone | For secret onboarding, use `CSR 0705-Application Secret Onboarding`. For any other request, use its exact catalog name and ask the user only if it is unknown |
| Attach a diagram with missing paths, placeholders or unrelated environments | Redraw it for the selected environment when authorized. Otherwise explain the gap and ask before redrawing |
| Add a version for an edit made before the first send | Stay on version 1.0 until the reader has received it |
| Turn “Before you start” into a task list | Keep applicable prerequisites and the coordination reminder. Put detailed usage checks in the relevant resource section |

## Delivery Checklist

1. Generator, logo, and PDF at the selected authorized locations, with the logo beside the generator. Report any artifact outside the IaC repository.
2. `pdfinfo` Title and Subject show the selected version.
3. Secret scan prints nothing.
4. Placeholder scan shows only values the reader chooses.
5. View every rendered page. Check the title block, header, footer, tables, code blocks, links and page breaks. Keep headings and lead-ins with their content. Verify each applicable prerequisite appears in the first-page callout and the troubleshooting reminder comes last when required.
6. Trace delivered items to the sender’s applied resources. Verify every name, address and port against its source, including shared dependencies. Check that the appendix is legible and shows the selected environment’s complete paths across ownership boundaries.
7. Read each instruction as the recipient. Remove other teams’ procedures, unauthorized actions, implied commitments and stale references to deleted sections.
