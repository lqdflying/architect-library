# security-auditor

Read-only security review custom agent for Cursor, Copilot, Claude Code, Codex, and Antigravity (`agy`).

## When to use

- Security-focused review of a PR, diff, file, or system component
- Threat modeling (STRIDE) and trust-boundary analysis
- OWASP Top 10 and LLM Application security checks
- CVE and dependency advisory verification

## Invocation

| Editor | How |
|--------|-----|
| Cursor | Agent picker → **security-auditor**, or `/security-auditor audit auth.ts` |
| Copilot | Agents dropdown → **security-auditor** |
| Codex | Ask Codex to use the `security-auditor` custom agent |
| Antigravity (`agy`) | `/agents` panel, `agy --agent security-auditor`, or subagent delegation via `invoke_subagent` |

Install from the architect-library repo (scope to your editor):

```bash
bash scripts/install_library.sh agents cursor    # Cursor
bash scripts/install_library.sh agents copilot   # VS Code Copilot
bash scripts/install_library.sh all codex        # agents plus review-handoff skill and instructions
bash scripts/install_library.sh agents codex     # refresh agents only
bash scripts/install_library.sh agents agy       # Antigravity (agy)
```

Reports Critical/High/Medium/Low findings with file:line evidence, proof-of-concept notes for serious issues, and a release verdict (Yes / No / With fixes). Optional `BASE_SHA`..`HEAD_SHA` diff scope.

For general code quality review, use **code-review** instead.

## MCP (recommended)

- **user-tavily** / **WebSearch** — CVEs and advisories
- **user-context7** — library security APIs
- **user-microsoftdocs** — Azure / .NET security patterns

Codex and Antigravity discover the actual MCP tool names in the session; the aliases above are examples.

## Enforcement

- Codex: generated TOML requests `sandbox_mode = "read-only"`; no model override. Parent live sandbox and approval overrides take precedence over this default. Instructions prohibit writes and require returning ledger rounds to the parent. In a writable parent session, those instructions provide no sandbox enforcement. See [Codex sandbox controls](https://learn.chatgpt.com/docs/agent-configuration/subagents#approvals-and-sandbox-controls).
- Cursor: `readonly: true` in assembled agent file
- Copilot: `disallowedTools: edit`; `agents: []`
- Claude Code: `permissionMode: plan`; `disallowedTools: Edit, Write, NotebookEdit, MultiEdit`
- Antigravity (`agy`): explicit `tools` allowlist (`read_file`, `run_command`, `manage_task`, `search_web`, `send_message` — no `edit_file` or `write_file`), `commandExecutionPolicy: sandbox`, `inheritMcp: true`

See [docs/SECURITY-AUDITOR-AGENT.md](../../docs/SECURITY-AUDITOR-AGENT.md) for details.
