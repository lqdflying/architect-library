# Architect Library

A **skill library**, **custom agent library**, and **user instructions** for Cursor, VS Code Copilot, Claude Code, Codex, and Antigravity (`agy`). Install once globally; use in any project.

**Skills** handle artifacts (Excalidraw, Word, PowerPoint, spreadsheets, PDFs) and architecture workflows (API design, deprecation/migration). **Custom agents** handle focused readonly tasks such as [code review](docs/CODE-REVIEW-AGENT.md) and [security audit](docs/SECURITY-AUDITOR-AGENT.md). **Cursor user-global rules** install to `~/.cursor/rules/` and apply in every Cursor project: response style, edit scope, branch strategy, docs lookup, temporary validators, ITSM TK templates, and a short trigger that loads the on-demand `review-handoff` skill. VS Code Copilot concatenates the matching fragments from [`user-rules/copilot/`](user-rules/copilot/) (generated from the Cursor sources) into `~/.copilot/copilot-instructions.md`. Codex transforms the same rules into [`user-rules/codex/`](user-rules/codex/) and installs them in a managed global `AGENTS.md` block. Claude Code transforms them into [`user-rules/claude/`](user-rules/claude/) and installs one file per rule in `~/.claude/rules/`. Antigravity (`agy`) transforms them into [`user-rules/agy/`](user-rules/agy/) with `trigger: always_on` frontmatter and installs them in `~/.gemini/config/rules/`. Host files are install copies.

Compatible with [Cursor](https://cursor.com), [VS Code + GitHub Copilot](https://code.visualstudio.com/docs/copilot/customization/agent-skills), [Claude Code](https://docs.anthropic.com/en/docs/claude-code), OpenCode, [Codex](https://learn.chatgpt.com/docs/build-skills), and [Google Antigravity](https://antigravity.google).

**For coding agents:**

- Working **in this repo**: [`.cursor/rules/`](.cursor/rules/) (maintainer rules, not installed globally) and [docs/MAINTAINING-SKILLS.md](docs/MAINTAINING-SKILLS.md).
- **Installing** the full ready-to-use library: [docs/AGENT-SKILL-INSTALL.md](docs/AGENT-SKILL-INSTALL.md) — runtime dependencies, then `bash scripts/install_library.sh all cursor` and `bash scripts/install_library.sh all copilot`. Cursor copies [`user-rules/cursor/`](user-rules/cursor/) to `~/.cursor/rules/`. A global Copilot install concatenates [`user-rules/copilot/`](user-rules/copilot/) fragments into `~/.copilot/copilot-instructions.md`. Use `all codex` for Codex, `all claude` for Claude Code (rules from [`user-rules/claude/`](user-rules/claude/) and [`user-rules/claude-only/`](user-rules/claude-only/) go to `~/.claude/rules/`, and the managed settings keys are merged into `~/.claude/settings.json`), or `all agy` for Antigravity (skills, agents, and [`user-rules/agy/`](user-rules/agy/) go to `~/.gemini/config/`); all three are opt-in.

**Full install means instructions + runtimes:** When an agent handles **install library**, it should install the runtime dependencies first, then copy skills, agents, Cursor user-global rules, and the Copilot always-on instruction for Cursor and VS Code Copilot. Manual installs should follow the same order below.

## First-time preparation (one-time per machine)

Run these steps **once** on each computer (or CI image) where you want rendering, Office XML tools, or offline Excalidraw. You do not repeat them for every project—only copy the skill folders per project or globally ([Installation](#installation)).

### Prerequisites

| Requirement | Needed for |
|-------------|------------|
| Python 3.11+ | Excalidraw renderer, Office toolkit (`uv` installs dependencies including XlsxWriter for new spreadsheets with comments) |
| [uv](https://docs.astral.sh/uv/) | Installed automatically by `install_deps.sh` if missing |
| Node.js + npm | `bash scripts/install_deps.sh node` (or included in `install_deps.sh` `all`); offline Excalidraw vendor uses same npm bootstrap pattern |
| python-docx | Included in `bash scripts/install_deps.sh office` — Word fallback when npm/`docx` unavailable |
| sudo (Linux only) | Optional OS libraries for headless Chromium (`install_deps.sh`) and LibreOffice/Poppler (`office-system`) |
| LibreOffice Writer + Impress + Calc + Poppler | **Optional** for document generation / XML tooling; **required for previews and spreadsheet recalc**. Writer supports DOCX conversion and `accept`; Impress supports mandatory PPTX layout preview; Calc supports `office_tools.py recalc`. Install once: `bash scripts/install_deps.sh office-system` |
| Claude Code v2.1.315+ | Managed settings merged by `all claude` / `rules claude` (`CLAUDE_CODE_SUBAGENT_EFFORT`) |

**Artifact capability without npm:** Word new DOCX → python-docx; PowerPoint new deck → **not supported** (template/XML edit only). Run `bash scripts/runtime_readiness.sh` after install to see status.

### All-in-one (recommended)

From the repository root (after `git clone`):

```bash
cd architect-library   # or your clone path
bash scripts/install_deps.sh              # Excalidraw + Office + PDF + Node/npm (docx, pptxgenjs)
bash scripts/install_deps.sh office-system   # Writer + Impress + Calc + Poppler, then required DOCX/PPTX checks
bash scripts/install_library.sh all cursor
bash scripts/install_library.sh all copilot
```

**Is LibreOffice mandatory?** Not for creating `.docx` or building `.pptx` source (Node/python). **Yes for completing PowerPoint skill work and spreadsheet formula recalc**—every deck must go through layout preview (`thumbnail`), which needs LibreOffice Impress + Poppler, and `office_tools.py recalc` needs LibreOffice Calc. Word-only tasks can skip `office-system`. Install: `bash scripts/install_deps.sh office-system`.

Before claiming DOCX/PPTX readiness, run `bash scripts/runtime_readiness.sh --require-office`. It verifies offline schema compilation, generated DOCX validation, and real DOCX/PPTX conversion to readable PDF/PNG outputs. It returns nonzero on failure; library instructions can still be installed separately. Calc and spreadsheet recalculation are not covered by this gate.

Install only one runtime:

```bash
bash scripts/install_deps.sh excalidraw
bash scripts/install_deps.sh office
bash scripts/install_deps.sh office-system
bash scripts/install_deps.sh pdf              # pypdf, pdfplumber, reportlab (pdf-document skill)
```

### Excalidraw renderer (first-time)

Playwright + Chromium let the agent render `.excalidraw` files to PNG for visual QA. Included in `bash scripts/install_deps.sh`; to run alone:

```bash
cd skills/excalidraw-diagram/references
bash install_deps.sh
```

Manual equivalent:

```bash
cd skills/excalidraw-diagram/references
uv sync
uv run python -m playwright install chromium
```

**Online (default):** each render can load Excalidraw from `esm.sh` (network required).

**Offline / firewalled (first-time, requires Node.js):** build a local bundle once:

```bash
bash scripts/vendor_excalidraw.sh
```

Details: [`skills/excalidraw-diagram/README.md`](skills/excalidraw-diagram/README.md) → **Offline rendering**.

### Node.js (new DOCX / new PPTX decks)

Included in `bash scripts/install_deps.sh` (target `all` or `node`). Installs global `docx` and `pptxgenjs` under `$HOME/.npm-global` when Node is available.

```bash
bash scripts/install_deps.sh node   # re-run Node step only
bash scripts/runtime_readiness.sh   # package status, schemas, validation, DOCX/PPTX previews
source scripts/architect_env.sh     # manual agent shell: PATH + NODE_PATH for docx/pptxgenjs
```

`install_node.sh` writes `~/.config/architect-library/env.sh` and adds a hook to `~/.bashrc` so new login shells pick up `~/.npm-global/bin` and `NODE_PATH` automatically.

**Without npm:** Word → `bash scripts/install_deps.sh office` (python-docx). PowerPoint → edit/populate templates only; no greenfield deck.

Optional for PPTX icon workflows (see [`skills/powerpoint-presentation/README.md`](skills/powerpoint-presentation/README.md)):

```bash
npm install -g react-icons react react-dom sharp
```

### PDF tools (first-time)

For the `pdf-document` skill (included in `bash scripts/install_deps.sh all`):

```bash
bash scripts/install_deps.sh pdf
```

### Office tools (first-time)

Shared by Word, PowerPoint, and spreadsheet skills. Included in `bash scripts/install_deps.sh`; to run alone:

```bash
cd skills/_shared/office-tools
bash install_deps.sh
bash install_deps.sh --with-system   # LibreOffice + Poppler when needed
```

Verify:

```bash
cd skills/_shared/office-tools
uv run python3 office_tools.py --help
```

---

## Quick start (every project)

After [first-time preparation](#first-time-preparation-one-time-per-machine) (skip if you only need agent instructions with no PNG/Office tooling):

1. **Clone** (if you have not already)

   ```bash
   git clone https://github.com/lqdflying/architect-library.git
   cd architect-library
   ```

2. **Install library globally** — skills, custom agents, Cursor user-global rules, and the Copilot always-on instruction:

   ```bash
   bash scripts/install_library.sh all cursor
   bash scripts/install_library.sh all copilot
   ```

   AI agents working in this repo: see [`AGENTS.md`](AGENTS.md). Full procedure: [`docs/AGENT-SKILL-INSTALL.md`](docs/AGENT-SKILL-INSTALL.md).

3. **Ask your agent** (skills load from their descriptions—no slash command required):

   > Create an Excalidraw diagram of our payment authorization flow.

See [Installation](#installation) for Copilot / Claude Code / Codex / Antigravity paths, or [docs/AGENT-SKILL-INSTALL.md](docs/AGENT-SKILL-INSTALL.md) for the full agent install procedure.

## Skills

| Skill | Use when |
|-------|----------|
| `excalidraw-diagram` | Create Excalidraw architecture diagrams, workflows, system maps, and concept visuals. |
| `word-document` | Create or edit DOCX architecture documents, HLDs, LLDs, ADRs, design docs, requirements, comments, and tracked changes. |
| `powerpoint-presentation` | Create or edit PPTX decks; **every delivery requires layout preview** (slide images via LibreOffice + Poppler). |
| `spreadsheet-document` | Create or edit `.xlsx`. For formulas, run `office_tools.py recalc` to `status: success` and check the cached results. After the last save, `office_tools.py share-strings` must exit 0 with `inline_strings` 0. Preserve all values, formulas, and required comments during rebuild or blank-viewer recovery. Check the final sheets, headers and data rows in the intended viewer or its importer, or report that check as unverified. |
| `pdf-document` | Read, create, merge, split, and fill PDFs. |
| `iac-handoff-pdf` | Write or update the environment handoff PDF that tells a vendor or developer team what an IaC repo provisioned and how to use it. Every rendered page is viewed before delivery. |
| `verification-before-completion` | Fresh verification evidence before any completion or delivery claim. |
| `review-handoff` | Review and fix ledger at `/tmp/<topic>-handoff.md` with FIX / DEFER / KEEP / DO NOT APPLY / FIXED / RECONCILED. Closed rounds move to `/tmp/<topic>-handoff-archive.md`. Loaded on demand; Cursor, Copilot, Codex, Claude Code, and Antigravity (`agy`). |
| `api-and-interface-design` | Design stable APIs and module boundaries — contract-first, error semantics, pagination, Hyrum's Law. |
| `github-markdown` | Write correct GitHub Flavored Markdown for READMEs, issues, PRs, discussions, wikis, and repo docs. |
| `deprecation-and-migration` | Deprecate and migrate systems safely — strangler pattern, migration guides, zero-usage removal. |
| `security-audit` | Deep multi-phase codebase security audit — 6-phase workflow with parallel sub-agent hunting, adversarial validation, structured `findings.json` output. Full offensive audit, not a quick review. |
| `mcp-tool-rules` | Scan MCP servers, discover tool schemas, generate rule/instruction files with correct tool arguments. Editor-specific variants: `.mdc` rules for Cursor, `.instructions.md` for Copilot, `.agents/mcp-tools/` for Codex, `.agents/rules/mcp-*.md` for Antigravity (`agy`). |
| `context7-docs` | Fetch current library/framework documentation via Context7 MCP instead of training data. Editor variants use correct MCP server name (`user-context7` in Cursor, `context7` in Copilot and Antigravity, session discovery in Codex). |
| `notion-mcp-ops` | Notion MCP operations — fetch-before-write, CRUD, Notion-flavored Markdown, file attachments, failure avoidance. Editor variants: `plugin-notion-workspace-notion` in Cursor, `notion` in Copilot, the live `mcp__<server>__notion-*` name in Claude Code, `call_mcp_tool` / eager `mcp_<server>_*` in Antigravity (`agy`). Diagrams are drawn with `excalidraw-diagram` or `azure-iac-diagram`, then attached. |
| `wiz-code-scan` | Wiz IaC code-scan findings and four fix levels. Editor variants: `user-wiz` in Cursor, `wiz-discover` / `wiz-execute` in Copilot, `mcp__wiz__discover` / `mcp__wiz__execute` in Claude Code, `mcp__wiz` in Codex, `call_mcp_tool` (`wiz`) or eager `mcp_<server>_*` in Antigravity (`agy`). |
| `box-images` | Only when the user asks to run a test in a disposable container or pod: `lqdflying/osbox` (general network troubleshooting) or `lqdflying/azurebox` (Azure service integration, AKS workload identity). |
| `azure-iac-diagram` | Draw an Azure IaC environment end to end, including shared and external services. Use the requested style, the project reference or the house layout, in that order. Builds on `excalidraw-diagram`. |
| `_shared` | Shared principles and Office tooling for Word, PowerPoint, and spreadsheet skills. **Must** be a sibling of those skills. |

## Custom agents

| Agent | Use when |
|-------|----------|
| `code-review` | Read-only review of PRs, diffs, or modules; five-axis review; MCP and web verification. Cursor: `/code-review`. Copilot: agents dropdown. Codex: request the agent by name. Antigravity: `/agents`, `agy --agent code-review`, or subagent. |
| `security-auditor` | Read-only security review — STRIDE, OWASP, LLM security, CVE checks. Cursor: `/security-auditor`. Copilot: agents dropdown. Codex: request the agent by name. Antigravity: `/agents`, `agy --agent security-auditor`, or subagent. |

Catalog: [`docs/AGENTS.md`](docs/AGENTS.md). Deep dive: [`docs/CODE-REVIEW-AGENT.md`](docs/CODE-REVIEW-AGENT.md), [`docs/SECURITY-AUDITOR-AGENT.md`](docs/SECURITY-AUDITOR-AGENT.md).

## Review handoff (Cursor, Copilot, Codex, Claude Code, and Antigravity)

One ledger protocol in an on-demand skill, plus a short always-on trigger per editor. Only the trigger (about 1 KB) loads on every chat. The protocol loads only when the user explicitly asks for a code review, or points at a handoff and asks to fix it. Other tasks do not get a ledger. Distinct from this repo’s maintainer [`.cursor/rules/`](.cursor/rules/).

| Part | Source | Installed file |
|------|--------|----------------|
| Protocol (skill) | [`skills/review-handoff/SKILL.md`](skills/review-handoff/SKILL.md) | `~/.cursor/skills/review-handoff/`, `~/.copilot/skills/review-handoff/`, `~/.agents/skills/review-handoff/`, `~/.claude/skills/review-handoff/`, and `~/.gemini/config/skills/review-handoff/` |
| Cursor trigger | [`user-rules/cursor/review-handoff-reconciliation.mdc`](user-rules/cursor/review-handoff-reconciliation.mdc) | `~/.cursor/rules/review-handoff-reconciliation.mdc` (`alwaysApply: true`; not Cursor Settings → Customize → Rules) |
| Copilot trigger | [`user-rules/copilot/review-handoff.md`](user-rules/copilot/review-handoff.md) (generated) | Concatenated into `~/.copilot/copilot-instructions.md` (personal always-on file for Copilot Agent Host chats) |
| Codex trigger | [`user-rules/codex/review-handoff.md`](user-rules/codex/review-handoff.md) (generated) | Managed block in `${CODEX_HOME:-$HOME/.codex}/AGENTS.md` |
| Claude Code trigger | [`user-rules/claude/review-handoff.md`](user-rules/claude/review-handoff.md) (generated) | `~/.claude/rules/review-handoff.md` |
| Antigravity trigger | [`user-rules/agy/review-handoff.md`](user-rules/agy/review-handoff.md) (generated) | `~/.gemini/config/rules/review-handoff.md` (`trigger: always_on`) |

`/tmp/<topic>-handoff.md` is the active ledger, with FIX / DEFER / KEEP / DO NOT APPLY / FIXED / RECONCILED. Append the round, then `scripts/purge_handoff.py` moves older rounds verbatim to `/tmp/<topic>-handoff-archive.md`. The active file keeps the header, open items, and the two newest rounds. Edit `skills/review-handoff/SKILL.md` and reinstall with `all cursor` and `all copilot`; use `all codex` for Codex, `all claude` for Claude Code, and `all agy` for Antigravity. Do not keep a second protocol in the home file.

## Response style (Cursor, Copilot, Codex, Claude Code, and Antigravity)

Short replies. Lead with the answer. No AI filler.

| Editor | Source | Installed file |
|--------|--------|----------------|
| Cursor | [`user-rules/cursor/response-style.mdc`](user-rules/cursor/response-style.mdc) | `~/.cursor/rules/response-style.mdc` (`alwaysApply: true`) |
| Copilot | [`user-rules/copilot/response-style.md`](user-rules/copilot/response-style.md) | Concatenated into `~/.copilot/copilot-instructions.md` |
| Codex | [`user-rules/codex/response-style.md`](user-rules/codex/response-style.md) (generated) | Managed block in `${CODEX_HOME:-$HOME/.codex}/AGENTS.md` |
| Claude Code | [`user-rules/claude/response-style.md`](user-rules/claude/response-style.md) (generated) | `~/.claude/rules/response-style.md` |
| Antigravity (`agy`) | [`user-rules/agy/response-style.md`](user-rules/agy/response-style.md) (generated) | `~/.gemini/config/rules/response-style.md` (`trigger: always_on`) |

The first sentence is the result. A vague objective stops the work. A clear goal with a worse approach gets the shorter path named, then used. Questions about complexity get an explanation. A request to simplify authorizes removing unnecessary work within scope. A documented product requirement (`must`) wins over the shorter path, a simpler means and complexity removal: the concrete failure and reversibility belong in the choice, and a deviation is an approved exception only if the user was told what it accepts. Turns that changed files add Changes, Verify, and Open Items only when those sections have content. One conclusion, no step-by-step narration, no pasted logs or reprinted code.

## Edit scope (Cursor, Copilot, Codex, Claude Code, and Antigravity)

Writes stay in the open repository. Auto-read is allowed everywhere, including other repositories.

| Editor | Source | Installed file |
|--------|--------|----------------|
| Cursor | [`user-rules/cursor/edit-scope.mdc`](user-rules/cursor/edit-scope.mdc) | `~/.cursor/rules/edit-scope.mdc` (`alwaysApply: true`) |
| Copilot | [`user-rules/copilot/edit-scope.md`](user-rules/copilot/edit-scope.md) | Concatenated into `~/.copilot/copilot-instructions.md` |
| Codex | [`user-rules/codex/edit-scope.md`](user-rules/codex/edit-scope.md) (generated) | Managed block in `${CODEX_HOME:-$HOME/.codex}/AGENTS.md` |
| Claude Code | [`user-rules/claude/edit-scope.md`](user-rules/claude/edit-scope.md) (generated) | `~/.claude/rules/edit-scope.md` |
| Antigravity (`agy`) | [`user-rules/agy/edit-scope.md`](user-rules/agy/edit-scope.md) (generated) | `~/.gemini/config/rules/edit-scope.md` (`trigger: always_on`) |

For Codex the corresponding allowed paths are `/tmp`, `~/.agents/`, and the active Codex home; for Claude Code, `/tmp` and `~/.claude/`; for Antigravity, `/tmp` and `~/.gemini/`. For Cursor and Copilot, `/tmp`, `~/.cursor/`, and `~/.copilot/` may be written when the current request or an installed protocol requires that write. Intermediate status and validator scripts are one of those `/tmp` writes. Inside a file, the diff is the minimum that meets the request: no speculative features, no drive-by cleanup, nothing that repeats what a simpler means already settles. Orphans the edit created are removed. Pre-existing dead code stays.

## Branch strategy (Cursor, Copilot, Codex, Claude Code, and Antigravity)

One working branch at a time. The branch already checked out is that branch.

| Editor | Source | Installed file |
|--------|--------|----------------|
| Cursor | [`user-rules/cursor/branch-strategy.mdc`](user-rules/cursor/branch-strategy.mdc) | `~/.cursor/rules/branch-strategy.mdc` (`alwaysApply: true`) |
| Copilot | [`user-rules/copilot/branch-strategy.md`](user-rules/copilot/branch-strategy.md) | Concatenated into `~/.copilot/copilot-instructions.md` |
| Codex | [`user-rules/codex/branch-strategy.md`](user-rules/codex/branch-strategy.md) (generated) | Managed block in `${CODEX_HOME:-$HOME/.codex}/AGENTS.md` |
| Claude Code | [`user-rules/claude/branch-strategy.md`](user-rules/claude/branch-strategy.md) (generated) | `~/.claude/rules/branch-strategy.md` |
| Antigravity (`agy`) | [`user-rules/agy/branch-strategy.md`](user-rules/agy/branch-strategy.md) (generated) | `~/.gemini/config/rules/branch-strategy.md` (`trigger: always_on`) |

`main` may be checked out for reading. Before the first write, `git status --short --branch --untracked-files=normal` decides the branch. A session note that the directory is not a git repo does not replace that command. Edits, commits, and pushes stay off `main`. If `main` has uncommitted changes, the agent leaves the checkout untouched and asks how to proceed. Stay on the working branch across tasks unless you delete it. If you keep a clean branch after merging it into `main`, fast-forward it to `origin/main` before the next edit. A new branch is created from `main` only when no working branch exists, or when you ask for one, and it is named from branch names already used in the repository without asking you for the name. Checking `main` out while a working branch exists is not a reason to create another branch. Mixed topics on one branch are expected. Never delete `main`. You may delete other local or remote branches without confirmation after verifying each is fully merged into `main`. This includes pushes that only delete those branches. All commits and other pushes require confirmation.

## Docs lookup (Cursor, Copilot, Codex, Claude Code, and Antigravity)

Code documentation is looked up with a documentation MCP first. Microsoft Learn covers Microsoft and Azure. Context7 covers libraries, frameworks, SDKs, and other code docs. Native web search and fetch run only when no documentation MCP applies, the call fails, or the result has nothing usable. A fact is checked before it is stated: provider behavior against the pinned version's docs, live values against the live object, value ownership against the repo rule.

| Editor | Source | Installed file |
|--------|--------|----------------|
| Cursor | [`user-rules/cursor/docs-lookup.mdc`](user-rules/cursor/docs-lookup.mdc) | `~/.cursor/rules/docs-lookup.mdc` (`alwaysApply: true`) |
| Copilot | [`user-rules/copilot/docs-lookup.md`](user-rules/copilot/docs-lookup.md) | Concatenated into `~/.copilot/copilot-instructions.md` |
| Codex | [`user-rules/codex/docs-lookup.md`](user-rules/codex/docs-lookup.md) (generated) | Managed block in `${CODEX_HOME:-$HOME/.codex}/AGENTS.md` |
| Claude Code | [`user-rules/claude/docs-lookup.md`](user-rules/claude/docs-lookup.md) (generated) | `~/.claude/rules/docs-lookup.md` |
| Antigravity (`agy`) | [`user-rules/agy/docs-lookup.md`](user-rules/agy/docs-lookup.md) (generated) | `~/.gemini/config/rules/docs-lookup.md` (`trigger: always_on`) |

## Temporary validators (Cursor, Copilot, Codex, Claude Code, and Antigravity)

Intermediate status and validator scripts go under `/tmp`. They are not added to the current code repository.

| Editor | Source | Installed file |
|--------|--------|----------------|
| Cursor | [`user-rules/cursor/temp-validators.mdc`](user-rules/cursor/temp-validators.mdc) | `~/.cursor/rules/temp-validators.mdc` (`alwaysApply: true`) |
| Copilot | [`user-rules/copilot/temp-validators.md`](user-rules/copilot/temp-validators.md) | Concatenated into `~/.copilot/copilot-instructions.md` |
| Codex | [`user-rules/codex/temp-validators.md`](user-rules/codex/temp-validators.md) (generated) | Managed block in `${CODEX_HOME:-$HOME/.codex}/AGENTS.md` |
| Claude Code | [`user-rules/claude/temp-validators.md`](user-rules/claude/temp-validators.md) (generated) | `~/.claude/rules/temp-validators.md` |
| Antigravity (`agy`) | [`user-rules/agy/temp-validators.md`](user-rules/agy/temp-validators.md) (generated) | `~/.gemini/config/rules/temp-validators.md` (`trigger: always_on`) |

## ITSM TK (Cursor, Copilot, Codex, Claude Code, and Antigravity)

Formats ITSM ticket drafts by ticket type. Currently defines the NetOps static IP request format: a title, one request line, and one entry per address with three fields only (`Hostname`, `Subnet` with CIDR, and `Purpose`).

| Editor | Source | Installed file |
|--------|--------|----------------|
| Cursor | [`user-rules/cursor/itsm-tk.mdc`](user-rules/cursor/itsm-tk.mdc) | `~/.cursor/rules/itsm-tk.mdc` (`alwaysApply: true`) |
| Copilot | [`user-rules/copilot/itsm-tk.md`](user-rules/copilot/itsm-tk.md) | Concatenated into `~/.copilot/copilot-instructions.md` |
| Codex | [`user-rules/codex/itsm-tk.md`](user-rules/codex/itsm-tk.md) (generated) | Managed block in `${CODEX_HOME:-$HOME/.codex}/AGENTS.md` |
| Claude Code | [`user-rules/claude/itsm-tk.md`](user-rules/claude/itsm-tk.md) (generated) | `~/.claude/rules/itsm-tk.md` |
| Antigravity (`agy`) | [`user-rules/agy/itsm-tk.md`](user-rules/agy/itsm-tk.md) (generated) | `~/.gemini/config/rules/itsm-tk.md` (`trigger: always_on`) |

## Subagent delegation (Claude Code only)

The main session chairs the work and subagents do the subtasks. The main session delegates when a task has two or more independent subtasks or a subtask that spans several files, then reads the diff and runs the check before it accepts a subagent's report. A question, a one-file edit, and a review turn stay in the main session. A subagent executes its brief and does not delegate again.

| Part | Source | Installed file |
|------|--------|----------------|
| Rule | [`user-rules/claude-only/subagent-delegation.md`](user-rules/claude-only/subagent-delegation.md) (hand-written) | `~/.claude/rules/subagent-delegation.md` |
| Settings | [`user-rules/claude-only/settings.json`](user-rules/claude-only/settings.json) | Merged into `~/.claude/settings.json` |

The settings file leaves the main session's model unchanged. It sets `CLAUDE_CODE_SUBAGENT_MODEL` to `inherit` and forces subagents to use that model at `xhigh` effort through `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` and `CLAUDE_CODE_SUBAGENT_EFFORT` under `env`. The built-in Explore agent follows the parent conversation's model. When the parent runs Fable, the provider determines its model: a Claude subscription, Anthropic Console, or `ANTHROPIC_BASE_URL` gateway uses the `opus` alias; on Bedrock, Google Cloud's Agent Platform, Microsoft Foundry, Claude Platform on AWS, or a Claude apps gateway, it stays on Fable. A fork keeps the main session's model and effort. Install overwrites those keys and keeps every other key in `~/.claude/settings.json`. Edit the source file and reinstall with `all claude` to change a value.

## Security and review tools — when to use which

| You want to... | Use | Type | Output |
|----------------|-----|------|--------|
| General code quality review of a PR or diff | `code-review` agent | Readonly agent | Chat report with merge verdict |
| Security-focused review of a PR, diff, or files | `security-auditor` agent | Readonly agent | Chat report with release verdict |
| Deep offensive audit of an entire codebase | `security-audit` skill | Active skill | File artifacts (`REPORT.md`, `findings.json`) |

- **`code-review`** answers: "Is this code good enough to merge?" — 5-axis review (correctness, design, maintainability, performance, security as one axis).
- **`security-auditor`** answers: "Is this code safe to release?" — STRIDE threat modeling, OWASP checklist, trust boundaries, CVE cross-checks. Scoped to targeted changes.
- **`security-audit`** answers: "What exploitable vulnerabilities exist in this codebase?" — 6-phase methodology (Recon, Hunt with parallel sub-agents, adversarial Validate, Report, structured JSON, independent Verify). Extended duration; produces file deliverables.

## Documentation map

| Read this | When you need |
|-----------|----------------|
| [`AGENTS.md`](AGENTS.md) | **Agent (Cursor + Copilot):** install library contract, editor scope, anti-patterns |
| [`.cursor/`](.cursor/) | **Agent:** Cursor project rules and config (tracked in git) |
| [`docs/MAINTAINING-SKILLS.md`](docs/MAINTAINING-SKILLS.md) | **Maintainer/agent:** checklist when adding skills, agents, user-global rules, steps, or dependencies, including when a skill stays one `SKILL.md` or splits per editor |
| [`user-rules/cursor/`](user-rules/cursor/) | **Cursor user-global rules source** — installed to `~/.cursor/rules/` (not this repo’s `.cursor/rules/`) |
| [`user-rules/copilot/`](user-rules/copilot/) | **Copilot always-on fragments** — concatenated to `~/.copilot/copilot-instructions.md` |
| [`tmp/README.md`](tmp/README.md) | **Maintainer:** staging area for external ref skills/agents before absorption |
| [`.cursor/skills/absorb-reference-materials/SKILL.md`](.cursor/skills/absorb-reference-materials/SKILL.md) | **Maintainer:** triage `tmp/` ref material — ship, harden, or ignore (not in global install) |
| [`.cursor/skills/absorb-reference-materials/references/readme-after-absorb.md`](.cursor/skills/absorb-reference-materials/references/readme-after-absorb.md) | **Maintainer:** README audit checklist after each absorb session |
| [`docs/AGENT-SKILL-INSTALL.md`](docs/AGENT-SKILL-INSTALL.md) | **Agent:** install or refresh skills + custom agents + Cursor user-global rules (global) |
| [`docs/AGENTS.md`](docs/AGENTS.md) | Custom agent catalog |
| [`docs/CODE-REVIEW-AGENT.md`](docs/CODE-REVIEW-AGENT.md) | code-review agent usage |
| [`docs/SECURITY-AUDITOR-AGENT.md`](docs/SECURITY-AUDITOR-AGENT.md) | security-auditor agent usage |
| [`skills/api-and-interface-design/SKILL.md`](skills/api-and-interface-design/SKILL.md) | API and interface design workflow |
| [`skills/github-markdown/SKILL.md`](skills/github-markdown/SKILL.md) | GitHub Flavored Markdown writing workflow |
| [`skills/deprecation-and-migration/SKILL.md`](skills/deprecation-and-migration/SKILL.md) | Deprecation and migration workflow |
| [`skills/security-audit/SKILL.md`](skills/security-audit/SKILL.md) | Deep codebase security audit (6-phase, multi-agent, structured output) |
| [`skills/review-handoff/SKILL.md`](skills/review-handoff/SKILL.md) | Review and fix ledger protocol (on demand; Cursor and Copilot) |
| [`skills/mcp-tool-rules/SKILL.cursor.md`](skills/mcp-tool-rules/SKILL.cursor.md) | MCP tool calling rules generation (Cursor) |
| [`skills/mcp-tool-rules/SKILL.copilot.md`](skills/mcp-tool-rules/SKILL.copilot.md) | MCP tool calling instructions generation (VS Code Copilot) |
| [`skills/mcp-tool-rules/SKILL.agy.md`](skills/mcp-tool-rules/SKILL.agy.md) | MCP tool calling rules generation (Antigravity `agy`) |
| [`skills/context7-docs/SKILL.cursor.md`](skills/context7-docs/SKILL.cursor.md) | Context7 library docs lookup (Cursor) |
| [`skills/context7-docs/SKILL.copilot.md`](skills/context7-docs/SKILL.copilot.md) | Context7 library docs lookup (VS Code Copilot) |
| [`skills/context7-docs/SKILL.agy.md`](skills/context7-docs/SKILL.agy.md) | Context7 library docs lookup (Antigravity `agy`) |
| [`skills/notion-mcp-ops/SKILL.cursor.md`](skills/notion-mcp-ops/SKILL.cursor.md) | Notion MCP operations (Cursor) |
| [`skills/notion-mcp-ops/SKILL.copilot.md`](skills/notion-mcp-ops/SKILL.copilot.md) | Notion MCP operations (VS Code Copilot) |
| [`skills/notion-mcp-ops/SKILL.claude.md`](skills/notion-mcp-ops/SKILL.claude.md) | Notion MCP operations (Claude Code) |
| [`skills/notion-mcp-ops/SKILL.agy.md`](skills/notion-mcp-ops/SKILL.agy.md) | Notion MCP operations (Antigravity `agy`) |
| [`skills/wiz-code-scan/README.md`](skills/wiz-code-scan/README.md) | Wiz IaC code-scan findings; one skill file per editor |
| [`skills/box-images/SKILL.md`](skills/box-images/SKILL.md) | Toolbox test images: pick `osbox` or `azurebox`, launch, limits |
| [`skills/box-images/references/azurebox.md`](skills/box-images/references/azurebox.md) | azurebox AKS workload identity manifest, token scopes, troubleshooting |
| [`skills/azure-iac-diagram/SKILL.md`](skills/azure-iac-diagram/SKILL.md) | Azure IaC diagram rules, what it overrides in `excalidraw-diagram`, workflow, checklist |
| [`skills/azure-iac-diagram/references/layout-and-style.md`](skills/azure-iac-diagram/references/layout-and-style.md) | Zone coordinates, row rhythm, style tokens, route key, text templates |
| This README → [How to use](#how-to-use) | Using installed skills in Cursor, Copilot, or Claude Code chat |
| [`skills/excalidraw-diagram/SKILL.md`](skills/excalidraw-diagram/SKILL.md) | Diagram design rules and agent workflow |
| [`skills/excalidraw-diagram/README.md`](skills/excalidraw-diagram/README.md) | Render setup, offline bundle, PNG validation |
| [`skills/excalidraw-diagram/references/edit-existing.md`](skills/excalidraw-diagram/references/edit-existing.md) | Collision pass when editing an existing diagram |
| [`skills/word-document/SKILL.md`](skills/word-document/SKILL.md) | DOCX agent workflow (new vs edit, comments, redlines) |
| [`skills/word-document/README.md`](skills/word-document/README.md) | Word skill setup and pointers |
| [`skills/word-document/references/docx-guide.md`](skills/word-document/references/docx-guide.md) | docx-js and XML editing patterns (explicit table theming) |
| [`skills/word-document/references/production-lessons.md`](skills/word-document/references/production-lessons.md) | Real-delivery lessons: one table style path, parallel tables, TOC, Word verify |
| [`skills/word-document/references/python-docx-patterns.md`](skills/word-document/references/python-docx-patterns.md) | python-docx: built-in `Medium Shading 1 Accent 1` + tblHeader, or explicit fills |
| [`skills/powerpoint-presentation/SKILL.md`](skills/powerpoint-presentation/SKILL.md) | PPTX agent workflow |
| [`skills/powerpoint-presentation/README.md`](skills/powerpoint-presentation/README.md) | PPT setup (including optional icon packages) |
| [`skills/powerpoint-presentation/references/pptx-guide.md`](skills/powerpoint-presentation/references/pptx-guide.md) | pptxgenjs and template editing |
| [`skills/powerpoint-presentation/references/layout-preview.md`](skills/powerpoint-presentation/references/layout-preview.md) | PPTX layout preview images (grid + per-slide JPEGs) |
| [`skills/spreadsheet-document/SKILL.md`](skills/spreadsheet-document/SKILL.md) | XLSX workflow, LibreOffice-safe formulas, recalc, and shared-string delivery |
| [`skills/pdf-document/SKILL.md`](skills/pdf-document/SKILL.md) | PDF workflows and form fill |
| [`skills/iac-handoff-pdf/SKILL.md`](skills/iac-handoff-pdf/SKILL.md) | IaC environment handoff PDF workflow |
| [`skills/iac-handoff-pdf/references/handoff-guide.md`](skills/iac-handoff-pdf/references/handoff-guide.md) | Handoff section catalog, writing rules, layout, verification commands |
| [`skills/_shared/architecture-document-principles.md`](skills/_shared/architecture-document-principles.md) | Shared structure for architecture docs and decks |
| [`skills/_shared/office-tools/README.md`](skills/_shared/office-tools/README.md) | Full `office_tools.py` command reference and validation checks |

## Repository layout

```text
architect-library/
  README.md
  AGENTS.md                   # cross-editor agent guide (install library, scope law)
  tmp/                        # maintainer staging — external ref before absorption (see tmp/README.md)
  .cursor/
    rules/                    # maintainer rules (not installed globally)
    skills/
      absorb-reference-materials/   # maintainer skill — triage tmp/ ref (not in SKILL_BUNDLE)
  user-rules/
    cursor/                   # Cursor user-global rules source → ~/.cursor/rules/
      review-handoff-reconciliation.mdc
      response-style.mdc
      edit-scope.mdc
      branch-strategy.mdc
      docs-lookup.mdc
      temp-validators.mdc
      itsm-tk.mdc
    claude/                   # generated by scripts/sync_claude_rules.sh → ~/.claude/rules/
    claude-only/              # hand-written, Claude Code only
      subagent-delegation.md  # → ~/.claude/rules/
      settings.json           # managed keys merged into ~/.claude/settings.json
    codex/                    # generated by scripts/sync_codex_rules.sh → managed ~/.codex/AGENTS.md block
    agy/                      # generated by scripts/sync_agy_rules.sh → ~/.gemini/config/rules/ (trigger: always_on)
    copilot/                  # generated by scripts/sync_copilot_rules.sh → concatenated ~/.copilot/copilot-instructions.md
      response-style.md
      edit-scope.md
      branch-strategy.md
      review-handoff.md
      docs-lookup.md
      temp-validators.md
      itsm-tk.md
  agents/                     # custom agent library (source)
    code-review/
    security-auditor/
  docs/
    AGENT-SKILL-INSTALL.md
    AGENTS.md
  scripts/
    install_library.sh        # skills + agents + user rules for Cursor, Copilot, Claude, Codex, Antigravity
    sync_copilot_rules.sh     # regenerate user-rules/copilot/ from user-rules/cursor/ (--check for drift)
    sync_codex_rules.sh       # regenerate user-rules/codex/ from user-rules/cursor/ (--check for drift)
    sync_claude_rules.sh      # regenerate user-rules/claude/ from user-rules/cursor/ (--check for drift)
    sync_agy_rules.sh         # regenerate user-rules/agy/ from user-rules/cursor/ (--check for drift)
    install_deps.sh           # all | excalidraw | office | office-system | pdf
    vendor_excalidraw.sh
    vendor_excalidraw/
  skills/                     # skill library (source)
    excalidraw-diagram/
      SKILL.md
      README.md
      references/
        install_deps.sh
        render_excalidraw.py
        render_template.html
        vendor/                 # generated: excalidraw.bundle.mjs (gitignored, ~19MB)
    word-document/
      SKILL.md
      README.md
      references/docx-guide.md
    powerpoint-presentation/
      SKILL.md
      README.md
      references/pptx-guide.md
    spreadsheet-document/
      SKILL.md
      references/xlsx-guide.md
    pdf-document/
      SKILL.md
      references/pdf-guide.md
      scripts/
    iac-handoff-pdf/
      SKILL.md
      README.md
      references/handoff-guide.md
      scripts/handoff_template.py
      scripts/pil-logo.png
    verification-before-completion/
      SKILL.md
      README.md
    api-and-interface-design/
      SKILL.md
      README.md
    github-markdown/
      SKILL.md
      README.md
      references/
    deprecation-and-migration/
      SKILL.md
      README.md
    security-audit/
      SKILL.md
      references/
        RECONNAISSANCE.md
        HUNTING.md
        ATTACK-CLASSES.md
        VALIDATION-AND-REPORTING.md
        report-schema.json
        validate-findings.cjs
    review-handoff/
      SKILL.md
      README.md
      scripts/
        purge_handoff.py
    mcp-tool-rules/
      SKILL.cursor.md
      SKILL.copilot.md
      SKILL.codex.md
      SKILL.agy.md
      README.md
    context7-docs/
      SKILL.cursor.md
      SKILL.copilot.md
      SKILL.codex.md
      SKILL.agy.md
      README.md
    notion-mcp-ops/
      SKILL.cursor.md
      SKILL.copilot.md
      SKILL.claude.md
      SKILL.codex.md
      SKILL.agy.md
      README.md
      references/
    wiz-code-scan/
      SKILL.cursor.md
      SKILL.copilot.md
      SKILL.claude.md
      SKILL.codex.md
      SKILL.agy.md
      README.md
      scripts/
    box-images/
      SKILL.md
      README.md
      references/
        osbox.md
        azurebox.md
    azure-iac-diagram/
      SKILL.md
      README.md
      references/
        layout-and-style.md
    _shared/
      architecture-document-principles.md
      office-tools/
        office_tools.py
        README.md
        install_deps.sh
```

## Installation

Clone the repository:

```bash
git clone git@github.com:lqdflying/architect-library.git
```

If you prefer HTTPS:

```bash
git clone https://github.com/lqdflying/architect-library.git
```

### Install library (recommended)

From the repo root — installs **runtime dependencies, skills, custom agents**, Cursor **user-global rules**, and the Copilot always-on instruction:

```bash
cd /path/to/architect-library
bash scripts/install_deps.sh
bash scripts/install_deps.sh office-system
bash scripts/install_library.sh all cursor
bash scripts/install_library.sh all copilot
```

Claude Code, only when you want it:

```bash
bash scripts/install_library.sh all claude
```

Codex (explicit selection):

```bash
bash scripts/install_library.sh all codex
```

Antigravity (`agy`, explicit selection):

```bash
bash scripts/install_library.sh all agy
```

All five editors:

```bash
bash scripts/install_library.sh all all
```

The legacy `both` selector and bare command still mean Cursor + Copilot + Claude. Generic “install library” requests use explicit Cursor and Copilot commands.

Partial installs (still editor-scoped):

```bash
bash scripts/install_library.sh skills cursor    # skills only, Cursor
bash scripts/install_library.sh agents copilot   # agents only, Copilot
bash scripts/install_library.sh rules cursor     # Cursor user-global rules only
bash scripts/install_library.sh rules copilot    # Copilot always-on instruction only
bash scripts/install_library.sh all cursor project   # per-project copy
bash scripts/install_library.sh rules codex      # Codex user instructions; skills must already be installed
bash scripts/install_library.sh all codex project    # project skills and agents only
bash scripts/install_library.sh rules agy        # Antigravity user rules; skills must already be installed
bash scripts/install_library.sh all agy project      # project skills and agents only
```

**Global targets:**

| Library | Cursor | Copilot | Claude Code | Codex | Antigravity (`agy`) |
|---------|--------|---------|-------------|-------|---------------------|
| Skills | `~/.cursor/skills/<name>/` | `~/.copilot/skills/<name>/` | `~/.claude/skills/<name>/` | `~/.agents/skills/<name>/` | `~/.gemini/config/skills/<name>/` |
| Agents | `~/.cursor/agents/<name>.md` | `~/.copilot/agents/<name>.agent.md` | `~/.claude/agents/<name>.md` | `~/.codex/agents/<name>.toml` | `~/.gemini/config/agents/<name>.md` |
| User-global rules | `~/.cursor/rules/<name>.mdc` | `~/.copilot/copilot-instructions.md` | `~/.claude/rules/<name>.md`, managed keys in `~/.claude/settings.json` | `~/.codex/AGENTS.md` (managed block) | `~/.gemini/config/rules/<name>.md` |

Codex respects `CODEX_HOME` for agents and `AGENTS.md`; user skills stay under `~/.agents/skills/`. Codex installation needs Python 3, with no extra Python packages. Its seven instruction fragments in `user-rules/codex/` are generated from the existing Cursor rules by `bash scripts/sync_codex_rules.sh`. The installer preserves personal instructions outside the managed block and checks conflicts before writing. Project installs use `.agents/skills/` and `.codex/agents/`, leaving project `AGENTS.md` untouched. Cursor, VS Code Copilot, and Antigravity also read `.agents/skills/`; the Codex variant skills are marked Codex only so other editors use their own copy.

Claude Code rules in `user-rules/claude/` are generated from the same Cursor rules by `bash scripts/sync_claude_rules.sh`. A global install copies them to `~/.claude/rules/<name>.md`, which Claude Code loads in every project. The hand-written Claude Code-only rule in `user-rules/claude-only/` is copied with them, and the keys in `user-rules/claude-only/settings.json` are merged into `~/.claude/settings.json` (Python 3 required). The installer does not touch `~/.claude/CLAUDE.md`, other files in `~/.claude/rules/`, or other settings keys. Project installs do not write `.claude/rules/` or `.claude/settings.json`.

Antigravity (`agy`) rules in `user-rules/agy/` are generated from the same Cursor rules by `bash scripts/sync_agy_rules.sh` with `trigger: always_on` YAML frontmatter. A global install copies skills, custom agents, and rules to `~/.gemini/config/` (shared by Antigravity CLI, App, and IDE/extensions), removes legacy `review-handoff-reconciliation.md`, and preserves personal skills, agents, rules, and `AGENTS.md`/`GEMINI.md`. Project installs write `.agents/skills/` and `.agents/agents/` only and do not write `.agents/rules/`. Because Codex and Antigravity share `.agents/skills/` in project scope, install one of `codex` or `agy` per project when you want a specific editor's variant skills there.

Reload Cursor, VS Code, or Claude Code after installation (in Antigravity, run `/skills reload` or start a new conversation). Skills appear as slash commands (`/word-document`, etc.). Custom agents appear in the agent picker (`code-review`, `security-auditor`, `/code-review` on Cursor, `/agents` in Antigravity). Cursor user-global rules apply in new agent chats. The Copilot always-on file applies in new Copilot Agent Host chats.

See [`docs/AGENT-SKILL-INSTALL.md`](docs/AGENT-SKILL-INSTALL.md) for verification steps and common mistakes.

## Office workflows (manual)

Render a diagram to PNG (after first-time Excalidraw setup):

```bash
cd skills/excalidraw-diagram/references
uv run python render_excalidraw.py path/to/diagram.excalidraw
```

The script keeps the PNG at or below 29,000 vision patches. A larger image is rejected by vision APIs at 30,000 patches (`ceil(width / 32) × ceil(height / 32)`).

From `skills/_shared/office-tools` (or use paths from an installed skill folder—see each `SKILL.md`):

```bash
# Edit existing DOCX
uv run python3 office_tools.py unpack input.docx unpacked/
# … edit XML under unpacked/word/ …
uv run python3 office_tools.py pack unpacked/ output.docx --original input.docx

# Validate only
uv run python3 office_tools.py validate output.docx --auto-repair

# PPTX template QA
uv run python3 office_tools.py analyze template.pptx
uv run python3 office_tools.py thumbnail deck.pptx /tmp/preview --cols 4
uv run python3 office_tools.py thumbnail deck.pptx /tmp/preview --per-slide /tmp/slides --dpi 150 --no-grid
```

Full command list: [`skills/_shared/office-tools/README.md`](skills/_shared/office-tools/README.md).

## How to use

Skills are **instructions for the coding agent**, not apps you launch yourself. This section assumes skills are [already installed](#installation). Not installed yet? See [Quick start](#quick-start-every-project) or [`docs/AGENT-SKILL-INSTALL.md`](docs/AGENT-SKILL-INSTALL.md).

| Skill folder | You get |
|--------------|---------|
| `excalidraw-diagram` | `.excalidraw` JSON + optional PNG visual check |
| `word-document` | `.docx` architecture documents (new or edited) |
| `powerpoint-presentation` | `.pptx` decks (new or edited) |
| `_shared` | Not invoked directly — support files for Word/PPT tooling |

Runtime setup ([first-time preparation](#first-time-preparation-one-time-per-machine)) is optional until you need PNG rendering, Office XML tools, or Node-based **new** DOCX/PPTX generation.

### Cursor

1. **Reload Cursor** — **Developer: Reload Window**, or quit and reopen Cursor, so it picks up any skill changes.
2. **New Agent chat** — start a fresh chat in **Agent** mode (do not continue an old thread opened before install).
3. **Run a slash command** — in the chat input, type `/` and pick the skill (clearest way to select which skill runs):

   | Slash command | Skill | Typical use |
   |---------------|-------|-------------|
   | `/excalidraw-diagram` | Excalidraw | Diagrams, workflows, system maps |
   | `/word-document` | Word | HLD, LLD, ADR, DOCX edit/validate |
   | `/powerpoint-presentation` | PowerPoint | Executive decks, migration/roadmap slides |

   `_shared` has no slash command — it is loaded automatically when Word or PowerPoint skills need Office tools.

4. **Add your request on the same line or next message** — for example:

   ```text
   /excalidraw-diagram Create a diagram of the payment authorization flow.
   ```

   ```text
   /word-document Create an HLD with risks, assumptions, and decision records.
   ```

5. **Attach files when needed** — for existing `.docx` / `.pptx`, @-mention or attach the file, then use the matching slash command:

   ```text
   /word-document Add review comments on the risks section in the attached DOCX.
   ```

   You can also skip the slash command and ask in plain language; Cursor may still auto-select a skill from the `description` in each `SKILL.md`, but slash commands are more explicit.

```text
Reload Cursor → new Agent chat → /skill-name + your task
       ↓
Agent follows that skill’s SKILL.md + references/
       ↓
Deliverable: .excalidraw / .docx / .pptx
```

### VS Code GitHub Copilot

Requires [GitHub Copilot](https://github.com/features/copilot) and [Agent Skills](https://code.visualstudio.com/docs/copilot/customization/agent-skills) support in VS Code. Skills must already be under `~/.copilot/skills/` (global) or `.github/skills/` (workspace)—see [Installation → VS Code GitHub Copilot](#vs-code-github-copilot).

1. **Reload VS Code** — Command Palette (`Ctrl+Shift+P` / `Cmd+Shift+P`) → **Developer: Reload Window** (do this after every skill install or update).

2. **Open Copilot Chat** — open the **Chat** view (Copilot icon in the Activity Bar, or **GitHub Copilot: Open Chat** from the Command Palette). Use **Agent** mode when your VS Code build offers it (skills apply to agent-style requests).

3. **Slash command usage** — in the chat input, type `/`. VS Code shows available commands, including skills from installed `SKILL.md` files:

   | Slash command | Skill | Typical use |
   |---------------|-------|-------------|
   | `/excalidraw-diagram` | Excalidraw | Diagrams, workflows, system maps |
   | `/word-document` | Word | HLD, LLD, ADR, DOCX edit/validate |
   | `/powerpoint-presentation` | PowerPoint | Executive decks, migration/roadmap slides |

   Pick one command, then add your task on the **same message** (recommended):

   ```text
   /excalidraw-diagram Create a diagram of the payment authorization flow.
   ```

   ```text
   /word-document Create an HLD with risks, assumptions, and decision records.
   ```

   ```text
   /powerpoint-presentation Create a 10-slide executive deck for the migration plan.
   ```

   **Tips**

   - If `/excalidraw-diagram` (or others) does not appear, confirm skills are in `~/.copilot/skills/` or `.github/skills/`, reload VS Code, and start a **new** chat.
   - `_shared` has no slash command; Word and PowerPoint skills use it automatically for Office tooling.
   - You can send the slash command first, then your detailed request in a follow-up message—one combined line is usually clearer.

4. **Attach workspace files** — drag a `.docx` or `.pptx` into chat, use **Add context** / **#** file references (wording depends on VS Code version), then run the matching slash command:

   ```text
   /word-document Validate the attached DOCX and list any structural issues.
   ```

   ```text
   /powerpoint-presentation Analyze placeholder layout on the attached PPTX.
   ```

5. **Fallback** — describe the task without `/` if you prefer; Copilot may still match a skill by `description` in `SKILL.md`. Slash commands are the clearest way to force the right skill.

```text
Reload VS Code → Copilot Chat (Agent) → /skill-name + your task
       ↓
Copilot follows that skill’s SKILL.md + references/
       ↓
Deliverable: .excalidraw / .docx / .pptx
```

### Codex

Start a fresh Codex session after installing. Invoke skills with `$skill-name`,
for example `$word-document Create an HLD`. Other skills can be selected from their descriptions.
Ask Codex to use the `code-review` or `security-auditor` custom agent by name.
Those agents return ledger entries to the parent, which records them under `/tmp`.

The seven user rules keep the Cursor policies: response style, edit scope, branch
strategy, review handoff, documentation lookup, temporary validators, and ITSM TK. Edit
`user-rules/cursor/`, then run all four rule sync scripts. Do not
edit generated fragments or the managed global instruction block directly.

### Antigravity (`agy`)

Antigravity reads `~/.gemini/config/` across the CLI (`agy`), App, and IDE/extensions. Rules in `~/.gemini/config/rules/` apply automatically on the next turn. Run `/skills reload` in the CLI (or start a new conversation) to refresh slash commands such as `/word-document` and `/wiz-code-scan`. Select custom agents from `/agents`, launch directly with `agy --agent code-review` or `agy --agent security-auditor`, or let the main agent delegate to them via `invoke_subagent`.

### Claude Code / OpenCode

1. **Start a new session** in the project where `.claude/skills/` is populated (or restart the CLI).
2. **Describe the task** — the agent loads skills from `SKILL.md` descriptions in that folder.

### Example prompts (with slash commands)

Use the same lines in **Cursor** or **VS Code Copilot Chat**:

**Excalidraw**

```text
/excalidraw-diagram Create a diagram showing the target-state payment authorization flow.
```

**Word**

```text
/word-document Create a Word HLD for this event-driven architecture with risks, assumptions, and decision records.
```

```text
/word-document Review the attached DOCX and add comments on the risks section.
```

**PowerPoint**

```text
/powerpoint-presentation Create an executive architecture review deck for the migration plan.
```

```text
/powerpoint-presentation Analyze the attached template’s placeholders and suggest a slide outline.
```

Attach `.docx` or `.pptx` files in chat when the task starts from an existing document.

Deeper workflows live in each skill’s `SKILL.md` (see [Documentation map](#documentation-map)).

## Customization

- Diagram colors: [`skills/excalidraw-diagram/references/color-palette.md`](skills/excalidraw-diagram/references/color-palette.md)
- Architecture writing principles: [`skills/_shared/architecture-document-principles.md`](skills/_shared/architecture-document-principles.md)
- DOCX patterns: [`skills/word-document/references/docx-guide.md`](skills/word-document/references/docx-guide.md)
- PPTX patterns: [`skills/powerpoint-presentation/references/pptx-guide.md`](skills/powerpoint-presentation/references/pptx-guide.md)

## Validation

Installer regression tests use temporary homes and projects (Python 3.11+):

```bash
python3 -m unittest discover -s scripts -p 'test_install_library.py'
bash scripts/sync_copilot_rules.sh --check
bash scripts/sync_codex_rules.sh --check
bash scripts/sync_claude_rules.sh --check
bash scripts/sync_agy_rules.sh --check
```

Smoke checks after [first-time preparation](#first-time-preparation-one-time-per-machine):

```bash
cd skills/_shared/office-tools
uv run python3 office_tools.py --help
uv run python3 office_tools.py validate --help
uv run python3 office_tools.py analyze --help

cd ../../excalidraw-diagram/references
uv run python render_excalidraw.py --help
```

## Troubleshooting

| Problem | What to try |
|---------|-------------|
| `playwright: command not found` during `install_deps.sh` | Use `uv run python -m playwright install chromium` (already what `install_deps.sh` runs after setup). |
| Excalidraw render times out / “Could not load library” | Online: allow `esm.sh`. Offline: run `bash scripts/vendor_excalidraw.sh`, then retry. |
| `process is not defined` after vendoring | Rebuild the bundle: `bash scripts/vendor_excalidraw.sh` (includes browser shims). |
| Office commands fail with import errors | Run from `skills/_shared/office-tools` with `uv run python3 office_tools.py …` after `bash install_deps.sh`. |
| `accept` or `thumbnail` fails | Install system deps: `bash scripts/install_deps.sh office-system`. Required before finishing any PowerPoint task. |
| Agent delivered PPTX without layout review | Reload `powerpoint-presentation` skill; agent must run `thumbnail` and view images per `layout-preview.md`. |
| Word/PPT skill can’t find tools | Ensure `_shared` is copied next to `word-document` and `powerpoint-presentation` in your skills folder. |
| Pack skipped redline checks | Pass `--original input.docx` to `pack`; without it, only structural validation runs (a warning is printed). |
