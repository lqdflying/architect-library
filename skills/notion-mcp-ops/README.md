# notion-mcp-ops

Operational reference for Notion MCP — fetch-before-write, CRUD patterns, formatting rules, and failure-mode avoidance.

## Install

Installed as part of the Architect Library:

```bash
bash scripts/install_library.sh all cursor    # Cursor
bash scripts/install_library.sh all copilot   # VS Code Copilot
bash scripts/install_library.sh all claude    # Claude Code
bash scripts/install_library.sh all codex     # Codex
bash scripts/install_library.sh all agy       # Antigravity (agy)
```

This is an **editor-variant skill** in `SKILL_BUNDLE`. The install script selects the correct `SKILL.md` for the editor. Cursor uses server `plugin-notion-workspace-notion`. Copilot uses `notion`. Claude Code calls the `notion-fetch` tool name this session lists (`mcp__<server>__notion-fetch`). Codex discovers the available tool names. Antigravity uses lazy `call_mcp_tool` (or eager `mcp_<server>_*`) on the session's Notion server (typically `notion`).

## Prerequisites

The Notion MCP server must be enabled:

- **Cursor**: Enable the Notion workspace plugin in Settings → MCP.
- **VS Code Copilot**: Enable the Notion plugin; server is typically `notion` in `.vscode/mcp.json`.

- **Claude Code**: Connect Notion with `/mcp`. ToolSearch for `notion-fetch` and use the returned `mcp__<server>__notion-fetch` name.
- **Codex**: Enable the corresponding MCP server or plugin. Configuration lives in the active Codex home’s `config.toml` or trusted project `.codex/config.toml`. The skill does not configure servers or credentials.
- **Antigravity (`agy`)**: Enable and authenticate the Notion MCP server via `/mcp` (CLI) or **Customizations > Installed > MCP Servers** (App). Configuration lives in `~/.gemini/config/mcp_config.json` or `.agents/mcp_config.json`.

No additional runtime dependencies.

## Relationship to Notion plugin skills

The Notion plugin ships task-specific skills (`create-page`, `search`, `tasks-build`, etc.). This skill is the **operational layer** — when to fetch before write, how to format callouts and tables, and how to recover when `update_content` misses. Use both: plugin skills for workflows, this skill for reliable MCP operations.

## When to use

- Any Notion page create/read/update via MCP
- Formatting callouts, tables, toggles, citations, and code blocks in Notion content
- Attaching a file or image. Draw the diagram with `excalidraw-diagram`, or with `azure-iac-diagram` for an Azure IaC project, then attach the PNG
- Debugging an update that missed, or content that came back in a different Markdown form
- Multi-step edits (section renumbering, restructures, cross-references)

## Provenance

Adapted from `tmp/notion-mcp-ops.skill` with API corrections for current Notion MCP (`new_str` on `replace_content`, `insert_content`, schema-driven property names, editor-variant MCP invocation).

Attachment, citation, table, and toggle rules follow the live Notion MCP schema and `notion://docs/notion-flavored-markdown-spec`. Diagrams are drawn with `excalidraw-diagram` or `azure-iac-diagram`.
