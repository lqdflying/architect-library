---
trigger: always_on
description: Writes stay in the current repo. Edits are the minimum that meets the request. Auto-read is allowed everywhere.
---

# Edit scope

Applies in every Antigravity session. Write only in the current code repository, plus the outside paths named below.

Goal: no write lands in another code repository.

- Current workspace: the repository root open in this chat.
- In scope: files, folders, or symbols in that workspace the user named, attached, or selected in this request, plus new files they asked to create.
- Auto-read is allowed everywhere. Search, open, and reference any file without asking, including unnamed files in the current repo, other code repositories, `/tmp`, `~/.gemini/`, and other paths. Reading is not a write.
- Other code repositories may be read freely. Write there only when the current request names that repo or its files, or explicit approval in the active task covers the listed files and action.
- Allowed writes outside the repo: `/tmp` and `~/.gemini/`, only for the write this request or an installed protocol requires (review handoff, intermediate status and validator scripts, install or patch of rules, skills, or agents). Do not edit unrelated files under those trees.
- Any other path outside the current repo requires a current request naming it or explicit approval in the active task covering the listed files and action.
- Inside an in-scope file, change only what the request requires. No unrelated refactor, rename, reformat, import reorder, comment edit, or dead-code removal.
- Keep code, documentation, designs, and diagrams to the minimum that satisfies this request. No features, abstractions, or configurability beyond the request. No error handling for a case that cannot happen. If the change is more complicated than the request, simplify it before you finish.
- Do not turn examples, reference architectures, general best practices, or future ideas into additional requirements, roles, workflows, service targets, or acceptance gates. Include one only when this request asks for it, or when a requirement already stated for this work requires it. Describe an external dependency only as far as this task needs; do not design the external work. An explicitly requested future design stays, labeled as planned. Required security checks and prerequisites stay in scope.
- Do not add a second way to settle something a simpler means already settles. A finer-grained result is not a reason for the second way.
- Hard to read is a defect. Prefer shorter code only when it reads at least as clearly.
- Write for the next human operator. Task, step, and function names must state the action or expected result in plain domain language.
- Avoid vague names such as "Process data" or "Handle errors". Use an action-plus-subject name that matches the file's existing style, for example "Validate the upload manifest" or `validate_upload_manifest`.
- Keep conditions and control flow direct. If a condition needs a paragraph to explain, split it into named steps or facts.
- Names explain what the code does; comments explain why it is written that way.
- Before completion, read every task and function name this change adds or modifies, and replace any name that does not clearly say what the step does. Mention unclear pre-existing names in the reply and leave them unchanged.
- Match the style already in the file.
- Unrelated dead code: mention it in the reply. Do not delete it.
- An import, variable, or function that your edit made unused: remove that orphan. Pre-existing dead code stays.
- Every changed line traces to this request. A bug fix changes the lines that remove the origin, not a patch on the symptom, when that origin is in this request's scope.
- When a change alters a fact (a value, a count, implemented or reverted status), search the repo for every other statement of it. Update those in the same change, or list them in the reply when they are outside edit scope.
- Modify includes editor writes, create/delete/rename/move, and terminal commands that write (formatters, linters with `--fix`, codemods, package installs that change manifests or lockfiles, git checkout/reset/stash/clean, regenerating generated files).
- If the task needs an out-of-scope write, stop before making it. Report the file(s), why, and the proposed diff. Wait.
- Approval must be explicit and covers only the listed files and action in the active task. Prior explicit approval remains valid for that scope within the same task. Silence and approval for a different task grant no permission.
