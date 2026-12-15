# Update Architect Library (VS Code Copilot)

**Read first:** [AGENTS.md](../../AGENTS.md) — cross-editor install contract (editor scope, commands, anti-patterns).

Trigger: user says **install library**, install the library, patch library, refresh library, update library, install skills and agents, sync library, update architect library, update skills, refresh skills, sync skills, update agents, or similar.

**You are in VS Code Copilot.** Follow **AGENTS.md** § Install library with **`all cursor` and `all copilot`**. Claude, Codex, and Antigravity (`agy`) are opt-in; select only the named editor when the user specifies one. Do not install only Copilot unless the user names that editor.

Do **not** ask which editor, scope, library subset, or runtime set to install for trigger phrases above. Do **not** install Node.js/nvm when `npm` is missing — report the error per AGENTS.md.

Use partial installs only when the user explicitly asks:

- Skills only: `bash scripts/install_library.sh skills cursor` and `bash scripts/install_library.sh skills copilot`
- Agents only: `bash scripts/install_library.sh agents cursor` and `bash scripts/install_library.sh agents copilot`
- Codex: `bash scripts/install_library.sh all codex` — **only** when requested
- Claude: `bash scripts/install_library.sh all claude` — **only** when requested
- Antigravity (`agy`): `bash scripts/install_library.sh all agy` — **only** when requested
- All editors: `bash scripts/install_library.sh all all` — **only** when requested

## Procedure

1. **Verify repo layout:**

```bash
REPO=/home/opc/architect-library
test -f "$REPO/skills/excalidraw-diagram/SKILL.md" && \
test -f "$REPO/skills/word-document/SKILL.md" && \
test -f "$REPO/agents/code-review/INSTRUCTIONS.md" && \
test -f "$REPO/user-rules/cursor/review-handoff-reconciliation.mdc" && \
test -f "$REPO/user-rules/cursor/response-style.mdc" && \
test -f "$REPO/user-rules/cursor/edit-scope.mdc" && \
test -f "$REPO/user-rules/cursor/branch-strategy.mdc" && \
test -f "$REPO/user-rules/cursor/docs-lookup.mdc" && \
test -f "$REPO/user-rules/cursor/temp-validators.mdc" && \
test -f "$REPO/user-rules/cursor/itsm-tk.mdc" && \
test -f "$REPO/user-rules/copilot/response-style.md" && \
test -f "$REPO/user-rules/copilot/edit-scope.md" && \
test -f "$REPO/user-rules/copilot/branch-strategy.md" && \
test -f "$REPO/user-rules/copilot/review-handoff.md" && \
test -f "$REPO/user-rules/copilot/docs-lookup.md" && \
test -f "$REPO/user-rules/copilot/temp-validators.md" && \
test -f "$REPO/user-rules/copilot/itsm-tk.md" && \
test -f "$REPO/skills/review-handoff/SKILL.md" && \
bash "$REPO/scripts/sync_copilot_rules.sh" --check && \
test -f "$REPO/scripts/install_library.sh" && \
test -f "$REPO/skills/_shared/office-tools/office_tools.py" && \
echo "OK: repo layout valid"
```

2. **If repo needs updating**, `cd $REPO && git pull` first.

3. **Install runtimes from the repo clone (do not skip):**

```bash
REPO=/home/opc/architect-library
cd "$REPO"
bash scripts/install_deps.sh
bash scripts/install_deps.sh office-system
```

If a runtime command fails because of missing permissions, sudo, network, or npm, report the exact failing command and error. Run `bash scripts/runtime_readiness.sh` — library install can still proceed; Word may work via python-docx; new PPT decks need pptxgenjs or a user template. See [AGENTS.md](../../AGENTS.md) capability matrix.

4. **Install both libraries globally (Cursor and VS Code Copilot):**

```bash
REPO=/home/opc/architect-library
cd "$REPO"
bash scripts/install_library.sh all cursor
bash scripts/install_library.sh all copilot
```

5. **Verify (Copilot):**

```bash
test -f ~/.copilot/skills/_shared/office-tools/office_tools.py && echo "OK: copilot skills"
test -f ~/.copilot/skills/word-document/SKILL.md && echo "OK: copilot skills"
test -f ~/.copilot/skills/verification-before-completion/SKILL.md && echo "OK: verification skill"
test ! -d ~/.copilot/skills/newagentlink && echo "OK: newagentlink skill absent"
test -f ~/.copilot/skills/api-and-interface-design/SKILL.md && echo "OK: api skill"
test -f ~/.copilot/skills/deprecation-and-migration/SKILL.md && echo "OK: deprecation skill"
test -f ~/.copilot/agents/code-review.agent.md && echo "OK: copilot agents"
test -f ~/.copilot/agents/security-auditor.agent.md && echo "OK: security-auditor"
grep -q 'disallowedTools: edit' ~/.copilot/agents/security-auditor.agent.md && echo "OK: security-auditor readonly"
cd /home/opc/architect-library/skills/_shared/office-tools && uv run python3 office_tools.py --help >/dev/null && echo "OK: office tools"
bash /home/opc/architect-library/scripts/runtime_readiness.sh --require-office
source /home/opc/architect-library/scripts/architect_env.sh
command -v npm >/dev/null && echo "OK: npm CLI" || echo "WARN: npm CLI missing"
test -d ~/.npm-global/lib/node_modules/docx && test -d ~/.npm-global/lib/node_modules/pptxgenjs && echo "OK: docx/pptxgenjs on disk"
cd /home/opc/architect-library/skills/_shared/office-tools && uv run python3 -c "import docx" && echo "OK: python-docx"
bash /home/opc/architect-library/scripts/runtime_readiness.sh
```

6. **Tell user:** Report library-copy success separately from artifact readiness. Claim DOCX/PPTX readiness only when `bash scripts/runtime_readiness.sh --require-office` passes. This tests schema compilation, DOCX validation, Writer/Impress conversion, and Poppler rendering; `soffice` presence or exit 0 alone is insufficient. Calc and spreadsheet recalculation remain unverified. If a runtime command failed, say "Library instructions were installed, but artifact runtime readiness is incomplete" and include the failing command and failed capability. Reload VS Code or open a new agent chat.

**PATH / npm globals:** `install_deps.sh` sources `scripts/architect_env.sh` and `install_node.sh` writes `~/.config/architect-library/env.sh` (+ `~/.bashrc` hook). Do **not** tell users pptxgenjs works via python-docx — only **Word** has that fallback; **new PPT decks** need pptxgenjs or a template. For manual Node in a shell: `source "$REPO/scripts/architect_env.sh"`.

## Source of truth

- Repo: `/home/opc/architect-library`
- Install doc: `docs/AGENT-SKILL-INSTALL.md`
- Skills: `skills/` → `~/.copilot/skills/`
- Agents: `agents/` → `~/.copilot/agents/`
- Cursor user-global rules (`user-rules/cursor/`) install to `~/.cursor/rules/`
- Copilot always-on fragments (`user-rules/copilot/{response-style,edit-scope,branch-strategy,review-handoff,docs-lookup,temp-validators,itsm-tk}.md`, generated from `user-rules/cursor/` by `scripts/sync_copilot_rules.sh`) concatenate to `~/.copilot/copilot-instructions.md` on a global Copilot install
- Review handoff protocol is the on-demand `review-handoff` skill (`~/.copilot/skills/review-handoff/`); the fragment is only its trigger

## Codex installation

When Codex is requested, use `bash scripts/install_library.sh all codex` after
the same runtime setup. Skills go to `~/.agents/skills/`; agents and the managed
`AGENTS.md` block go to `${CODEX_HOME:-$HOME/.codex}`. The seven fragments in
`user-rules/codex/` are generated from `user-rules/cursor/` by
`bash scripts/sync_codex_rules.sh`; do not hand-edit them. Run all four sync scripts
with `--check` after user-rule changes. Preserve personal instructions outside
the managed block. Project Codex installs write `.agents/skills/` and
`.codex/agents/` only. See `docs/AGENT-SKILL-INSTALL.md` for conflict handling and
`python3 -m unittest discover -s scripts -p 'test_install_library.py'` for isolated
installer regression checks.

## Claude Code installation

When Claude Code is requested, use `bash scripts/install_library.sh all claude`.
Skills, agents, and rules go to `~/.claude/skills/`, `~/.claude/agents/`, and
`~/.claude/rules/`. The seven rule files in `user-rules/claude/` are generated from
`user-rules/cursor/` by `bash scripts/sync_claude_rules.sh`; do not hand-edit them.
`user-rules/claude-only/` is hand-written: its rule (`CLAUDE_ONLY_RULE_BUNDLE`)
is copied to `~/.claude/rules/`, and the keys in its `settings.json` are merged
into `~/.claude/settings.json` by `scripts/claude_settings.py` (Python 3), which
keeps every other key.
The settings need Claude Code v2.1.315 or later; preflight fails on an older CLI.
The installer never edits `~/.claude/CLAUDE.md`. Project Claude installs do not
write `.claude/rules/` or `.claude/settings.json`.

## Antigravity (`agy`) installation

When Antigravity (`agy`) is requested, use `bash scripts/install_library.sh all agy`.
Skills, agents, and rules go to `~/.gemini/config/skills/`, `~/.gemini/config/agents/`,
and `~/.gemini/config/rules/`. The seven rule files in `user-rules/agy/` are generated
from `user-rules/cursor/` by `bash scripts/sync_agy_rules.sh` with `trigger: always_on`
YAML frontmatter; do not hand-edit them. Global install removes legacy
`review-handoff-reconciliation.md` and leaves personal rules, skills, agents, and
`AGENTS.md`/`GEMINI.md` untouched. Project Antigravity installs write `.agents/skills/`
and `.agents/agents/` only and do not write `.agents/rules/`.
