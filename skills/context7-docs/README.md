# context7-docs

Fetch current library, framework, SDK, API, and CLI documentation via the Context7 MCP server. Replaces training-data guesswork with live documentation lookups.

## Install

Installed as part of the Architect Library:

```bash
bash scripts/install_library.sh all cursor    # Cursor
bash scripts/install_library.sh all copilot   # VS Code Copilot
bash scripts/install_library.sh all codex     # Codex
bash scripts/install_library.sh all agy       # Antigravity (agy)
```

This is an **editor-variant skill** — the install script selects the correct `SKILL.md` variant for your editor (Cursor uses `user-context7` server name; Copilot uses `context7`; Codex discovers the available tool names; Antigravity uses eager `mcp_<server>_*` or lazy `call_mcp_tool` on `context7`).

## Prerequisites

The Context7 MCP server must be enabled in your editor:

- **Cursor**: Context7 is available as a built-in plugin (`context7-plugin`). Enable it in Settings > MCP.
- **VS Code Copilot**: Add the Context7 server to `.vscode/mcp.json` or VS Code user settings. See [Context7 documentation](https://context7.com) for setup.

- **Codex**: Enable the corresponding MCP server or plugin. Configuration lives in the active Codex home’s `config.toml` or trusted project `.codex/config.toml`. The skill does not configure servers or credentials.
- **Antigravity (`agy`)**: Enable the Context7 MCP server in `~/.gemini/config/mcp_config.json` or `.agents/mcp_config.json` (or via `/mcp` / `agy mcp add`). The skill does not configure servers or credentials.

No additional runtime dependencies are required.

## When to use

- Library or framework API questions
- Setup and configuration guidance
- Version migration help
- Library-specific debugging
- CLI tool usage
- Terraform provider documentation lookups

## Provenance

Refined from the Cursor-bundled `context7-mcp` plugin skill. Adds editor-variant MCP naming, rate-limit awareness, query decomposition guidance, fallback strategy, and cross-editor compatibility.
