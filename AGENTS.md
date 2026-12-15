# AGENTS.md — architect-library

Cross-editor guide for AI agents working **in this repository** (maintainers editing `skills/`, `agents/`, `user-rules/`, scripts, docs).

| Doc | Purpose |
|-----|---------|
| **This file** | Shared install contract, editor scope, anti-patterns |
| [docs/AGENT-SKILL-INSTALL.md](docs/AGENT-SKILL-INSTALL.md) | Full install procedure + verification commands |
| [docs/AGENTS.md](docs/AGENTS.md) | **Shipped custom agents catalog** (`code-review`, `security-auditor`) |
| [docs/MAINTAINING-SKILLS.md](docs/MAINTAINING-SKILLS.md) | Maintainer checklist for new skills/agents/user-global rules |

---

## Install library — follow this exactly

**Trigger phrases:** install library, patch library, refresh library, update library, install skills and agents, sync library, update architect library — or after you change `skills/`, `agents/`, or `user-rules/` in this repo.

### 1. Select editors (Cursor and VS Code Copilot by default)

The default install is **Cursor and VS Code Copilot together**.

| You are in | Install to |
|------------|------------|
| **Cursor** or **VS Code Copilot** | `~/.cursor/skills/`, `~/.cursor/agents/`, `~/.cursor/rules/`, and `~/.copilot/skills/`, `~/.copilot/agents/`, `~/.copilot/copilot-instructions.md` |
| **Claude Code** | `~/.claude/skills/`, `~/.claude/agents/`, `~/.claude/rules/`, and managed keys in `~/.claude/settings.json` |
| **Codex** (explicit request) | `~/.agents/skills/`, `${CODEX_HOME:-$HOME/.codex}/agents/`, `${CODEX_HOME:-$HOME/.codex}/AGENTS.md` |
| **Antigravity (`agy`)** (explicit request) | `~/.gemini/config/skills/`, `~/.gemini/config/agents/`, `~/.gemini/config/rules/` |

Codex, Claude, and Antigravity are opt-in: include them only when the user requests that editor or all editors. When the user names one editor, install only that editor. Generic requests still install Cursor + Copilot.

### 2. Runtimes (from repo root)

```bash
cd /path/to/architect-library
bash scripts/install_deps.sh              # Python, Excalidraw, Office, PDF, Node attempt
bash scripts/install_deps.sh office-system
```

- `install_deps.sh` (target `all`) runs **`install_node.sh`**: finds Node (PATH, Cursor-server bundle, or `sudo dnf`/`apt`), bootstraps npm if needed, installs global `docx` and `pptxgenjs` under `$HOME/.npm-global`.
- **`install_node.sh` writes** `~/.config/architect-library/env.sh` (idempotent PATH/`NODE_PATH`, optional `NODE_BIN`) and a bootstrapped **`npm` shim** at `~/.npm-global/bin/npm` when system npm is missing. Adds a guarded hook to `~/.bashrc` / `~/.profile`. **`install_deps.sh`**, **`install_library.sh`**, and **`runtime_readiness.sh`** source `scripts/architect_env.sh` automatically — no manual `export` needed inside those scripts.
- Before **manual** Node/docx-js/pptxgenjs work in an agent shell (outside install scripts): `source /path/to/architect-library/scripts/architect_env.sh`
- Re-run only Node step: `bash scripts/install_deps.sh node`
- If Node still unavailable after the script tries: **do not** improvisationally install nvm/fnm unless the user asks — report incomplete runtime; still run `install_library.sh` (skills/agents/rules copy without Node).
- If `npm` global install fails: skills/agents can still be installed; say runtime readiness is **incomplete** for Node-based generation. After install, `bash scripts/runtime_readiness.sh` summarizes what artifact work is still possible.
- **Library installed** ≠ **all artifact runtimes ready**. Skills/agents copy without Node; Word may still deliver via python-docx; new PPT decks need pptxgenjs or a user-supplied template.
- **Office verification:** `bash scripts/runtime_readiness.sh --require-office` must pass before claiming DOCX/PPTX readiness. It compiles schemas offline, validates a generated DOCX, and checks generated DOCX/PPTX conversion through PDF and PNG using temporary profiles. `office-system` runs this gate and propagates failure. Writer is required for DOCX conversion; Impress for PPTX; Poppler for previews. Calc and spreadsheet recalculation are not checked by this gate.

### Runtime capability matrix (artifact skills)

| Capability | npm (`docx` / `pptxgenjs`) | Python (`office_tools` + `uv sync`) | Word `python-docx` fallback |
|------------|----------------------------|----------------------------------------|-----------------------------|
| New Word DOCX | docx-js (primary) | — | yes — `bash scripts/install_deps.sh office` |
| New PPT deck from scratch | pptxgenjs only | — | **not in library** |
| Edit template / unpack-pack | + validate | yes | — |
| PPT layout preview (`thumbnail`) | after `.pptx` exists | LibreOffice Impress + Poppler (`office-system`) | same |

**Without npm:** Word → python-docx per `word-document` skill; PowerPoint → template/XML path only (no greenfield deck); layout preview still mandatory when delivering `.pptx`.

### 3. Copy skills, agents, and user instructions — editor-scoped command

| Editor | Command |
|--------|---------|
| **Cursor and VS Code Copilot** (default) | `bash scripts/install_library.sh all cursor` then `bash scripts/install_library.sh all copilot` |
| **Claude Code** | `bash scripts/install_library.sh all claude` |
| **Codex** | `bash scripts/install_library.sh all codex` |
| **Antigravity (`agy`)** | `bash scripts/install_library.sh all agy` |
| All five editors (explicit user ask only) | `bash scripts/install_library.sh all all` |

**Do not** run bare `bash scripts/install_library.sh` by default — it uses the legacy `EDITOR=both` (Cursor + Copilot + Claude, without Codex or Antigravity). Use explicit targets; `EDITOR=all` selects all five.

Partial installs only when the user explicitly asks for a library subset. Still install that subset for Cursor and Copilot unless the user names one editor, for example `bash scripts/install_library.sh skills cursor` and `bash scripts/install_library.sh skills copilot`.

### 4. Tell the user

Reload the editor or open a **new agent chat**. If any runtime step failed, say which command failed — do not claim full readiness. Run `bash scripts/runtime_readiness.sh` when Node/npm failed so the user knows Word (python-docx) vs PPT (template-only) options.

---

## Do not (common agent mistakes)

| Wrong | Right |
|-------|-------|
| `bash scripts/install_library.sh` with no editor arg | `all cursor` and `all copilot`; add `all claude`, `all codex`, or `all agy` only when the user asks |
| Install nvm/fnm because `npm` failed | Run `bash scripts/install_deps.sh node` first; only install nvm if user asks |
| Run bare `npm install -g` before `install_deps.sh node` | Use `bash scripts/install_deps.sh` or `install_deps.sh node` — it handles Cursor-server Node + npm bootstrap |
| Say pptxgenjs works via python-docx | **Wrong** — PPT new decks need pptxgenjs or template/XML; Word only has python-docx fallback |
| Manual Node without sourcing env | `source scripts/architect_env.sh` so `NODE_PATH` finds `docx` / `pptxgenjs` under `~/.npm-global` |
| Copy `skills/` into `repo/.cursor/skills/` | Source is `skills/`; install via `install_library.sh` |
| Copy `user-rules/` into `repo/.cursor/rules/` | Cursor source is `user-rules/cursor/` → `~/.cursor/rules/`. Copilot fragments in `user-rules/copilot/` concatenate to `~/.copilot/copilot-instructions.md` |
| Ask which editor on “install library” | Install Cursor and VS Code Copilot; add Claude, Codex, or Antigravity only when the user asks |

---

## Library layout (source of truth)

- **Skills:** `skills/<name>/` with one `SKILL.md`, bundled in `SKILL_BUNDLE`, copied to Cursor, Copilot, Claude Code, Codex, and Antigravity (`agy`). An editor-variant skill has `SKILL.cursor.md`, `SKILL.copilot.md`, `SKILL.codex.md`, and `SKILL.agy.md` instead. Without a Claude file it is listed in `EDITOR_VARIANT_SKILLS` and installed for Cursor, Copilot, Codex, and Antigravity. With `SKILL.claude.md` it stays in `SKILL_BUNDLE` and is installed for all five editors (`notion-mcp-ops`, `wiz-code-scan`). Split only when one `SKILL.md` would give another editor the wrong MCP server name, call syntax, config path, or output file. Full rule: [docs/MAINTAINING-SKILLS.md](docs/MAINTAINING-SKILLS.md#one-skill-file-or-one-file-per-editor).
- **Custom agents:** `agents/<name>/` → `AGENT_BUNDLE`; assembled from editor headers (`cursor.header.md`, `copilot.header.md`, `claude.header.md`, `agy.header.md`) + `INSTRUCTIONS.md`. Codex uses `codex.json` metadata + the shared body + `agents/codex-review.md` to generate read-only `.toml` agents; the parent records review ledgers.
- **Cursor user-global rules:** `user-rules/cursor/<name>.mdc` → `CURSOR_RULE_BUNDLE` (`review-handoff-reconciliation`, `response-style`, `edit-scope`, `branch-strategy`, `docs-lookup`, `temp-validators`, `itsm-tk`); installed to `~/.cursor/rules/`. Distinct from this repo’s maintainer `.cursor/rules/`.
- **Copilot always-on instructions:** `user-rules/copilot/{response-style,edit-scope,branch-strategy,review-handoff,docs-lookup,temp-validators,itsm-tk}.md` are generated from `user-rules/cursor/` by `bash scripts/sync_copilot_rules.sh` (do not hand-edit) and concatenate to `~/.copilot/copilot-instructions.md` on a global Copilot install. Project scope does not write `.github/copilot-instructions.md`.
- **Codex user instructions:** `user-rules/codex/` contains the same seven fragments, generated from `user-rules/cursor/` by `bash scripts/sync_codex_rules.sh` (do not hand-edit). Global installation updates only the `architect-library` marked block in the active Codex home’s `AGENTS.md`, preserving personal text. Conflicting nonempty `AGENTS.override.md` or malformed markers fail before copying. Project scope installs `.agents/skills/` and `.codex/agents/` but never writes project `AGENTS.md`. Python 3 is required for Codex agent/instruction rendering.
- **Claude Code user rules:** `user-rules/claude/` contains the same seven fragments, generated from `user-rules/cursor/` by `bash scripts/sync_claude_rules.sh` (do not hand-edit). Global installation copies them to `~/.claude/rules/<name>.md` and leaves `~/.claude/CLAUDE.md` and other rule files untouched. Project scope does not write `.claude/rules/`.
- **Claude Code-only rule and settings:** `user-rules/claude-only/` is hand-written and has no Cursor source. `subagent-delegation.md` (`CLAUDE_ONLY_RULE_BUNDLE`) installs to `~/.claude/rules/`: the main session chairs and reviews, subagents do the subtasks. `settings.json` leaves the main session's model unchanged and holds the keys that rule relies on under `env` (`CLAUDE_CODE_SUBAGENT_MODEL`, `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`, and `CLAUDE_CODE_SUBAGENT_EFFORT`). A global install merges those keys into `~/.claude/settings.json` with `scripts/claude_settings.py` and keeps every other key. Invalid JSON or a symlinked settings file fails before copying. Python 3 is required. Claude Code v2.1.315 or later is required; an older CLI fails before copying. Project scope writes neither file.
- **Antigravity (`agy`) user rules:** `user-rules/agy/` contains the same seven rules with `trigger: always_on` YAML frontmatter, generated from `user-rules/cursor/` by `bash scripts/sync_agy_rules.sh` (do not hand-edit). Global installation copies them to `~/.gemini/config/rules/<name>.md`, removes legacy `review-handoff-reconciliation.md`, and leaves personal rules and `AGENTS.md`/`GEMINI.md` untouched. Project scope installs `.agents/skills/` and `.agents/agents/` only and does not write `.agents/rules/`.
- **Review handoff:** the protocol is the on-demand skill `skills/review-handoff/` (all five editors, via `SKILL_BUNDLE`). The `review-handoff` rule and fragment are only its always-on trigger.
- **End-user skills/agents/rules** live in the user’s home directory after install — not in this repo’s `.cursor/skills/` (except maintainer-only `.cursor/skills/absorb-reference-materials/`)

---

## Execution (installed library)

Artifact skills and custom agents have **done-when** rules in [docs/AGENT-SKILL-INSTALL.md](docs/AGENT-SKILL-INSTALL.md). PowerPoint deliveries require layout preview; artifact delivery claims require `verification-before-completion`.
