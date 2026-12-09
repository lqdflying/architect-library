---
name: mcp-tool-rules
description: "Scan all enabled MCP servers, discover tool schemas, and generate Antigravity .agents/rules/ files that document the correct MCP tool arguments. Use when: setting up MCP tools, adding new MCP servers, or MCP calls fail with wrong or missing arguments."
---

# Generate MCP Tool Rules (Antigravity)

## Context

MCP tool calls can fail or produce unexpected results when arguments, types, or required fields are guessed. Antigravity caches lazy-loaded tool schemas on disk and registers eager tools as `mcp_<server>_<tool>`. This skill reads those schemas and generates concise workspace rule files in `.agents/rules/` so sessions have an accurate, on-demand parameter reference.

## Execution

### Phase 1: Discover MCP servers

Inspect enabled servers in this order:
1. `<mcp_servers>` listed in the current session
2. `.agents/mcp_config.json` (workspace-level)
3. `~/.gemini/config/mcp_config.json` (global-level)
4. Enabled plugin `mcp_config.json` files under `.agents/plugins/` or `~/.gemini/config/plugins/` (runtime names are `<plugin>_<server>`)

Skip entries with `"disabled": true` unless the user asks to include them. Do not print credential values or tokens from `env` or `headers`, and do not modify `mcp_config.json`.

Extract every server entry. Present a summary table to the user:

| Server Name | Transport | Loading | Status |
|-------------|-----------|---------|--------|
| ...         | stdio / Streamable HTTP | lazy / eager | ... |

Wait for user confirmation when the intended server selection is unclear.

### Phase 2: Discover tools per server

Check the server transport from `mcp_config.json`: `command` indicates a local `stdio` server; `serverUrl` or `url` indicates a remote Streamable HTTP server.

For each server, try these methods in order until one succeeds:

1. **Antigravity MCP schema cache** (preferred): Read JSON tool schemas from `<appDataDir>/mcp/<serverName>/*.json` (`~/.gemini/antigravity-cli/mcp/<serverName>/` in CLI, `~/.gemini/antigravity/mcp/<serverName>/` in App/IDE), plus `instructions.md` when present. Each JSON file holds the tool's `name`, `description`, and `parameters` JSON Schema. For eagerly loaded tools, inspect the live `mcp_<server>_<tool>` declarations in the session.
2. **Source code inspection** (stdio servers only): Read the server's local tool definitions (`tool()` decorators, `inputSchema`, Zod schemas, or Pydantic models). Skip for remote HTTP servers.
3. **Documentation**: Check the server repo's README or official docs for tool specs.
4. **User input**: Ask the user to inspect `/mcp` (CLI) or **Customizations > Installed > MCP Servers** (App) and provide the tool list.

For each tool, capture:
- Tool name
- Description
- Every input field: name, type, required/optional, default, allowed values
- Whether the tool is exposed lazy (`call_mcp_tool`) or eager (`mcp_<server>_<tool>`)
- Skip tools with zero arguments (they need no parameter reference)

### Phase 3: Generate rule files

Generated rules go into the workspace's `.agents/rules/` directory.

**Existing files:** If a target `.md` file already exists, back it up with a `.md.bak` suffix (not `.md`, so Antigravity does not load the backup as a rule) before overwriting. Report both the backup path and the new file path in the Phase 4 summary.

**Decision: single file or split**
- Total tools across all servers <= 20: single file `.agents/rules/mcp-tools.md`
- Total tools > 20: split into `.agents/rules/mcp-<server-name>.md` per server (use filename-safe slugs and check that distinct servers do not collide)

**File template (single file):**

```markdown
---
trigger: model_decision
description: "MCP tool arguments reference — consult before calling any configured MCP tool"
---

# MCP Tool Calling Rules

Always include all required arguments when calling MCP tools. Do not guess parameter names or types — check the cached schema at `<appDataDir>/mcp/<server>/<tool>.json` if it differs from this reference.

Invocation:
- Lazy tools (default): `call_mcp_tool({ ServerName: "<server>", ToolName: "<tool>", Arguments: { <params> } })`
- Eager tools: `mcp_<server>_<tool>({ <params> })`

---

## Server: "<server-name-1>"

### tool_name_a
One-line description.

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| ...   | ...  | ...      | ...     | ...         |

Example:
```json
{ "field1": "value1", "field2": 42 }
```

### tool_name_b
...

## Server: "<server-name-2>"
...
```

**File template (split, per server):**

```markdown
---
trigger: model_decision
description: "MCP tool arguments for <server-name> — consult before calling any <server-name> tool"
---

# MCP Tools: <server-name>

Always include all required arguments when calling `<server-name>` tools. For lazy tools use `call_mcp_tool({ ServerName: "<server-name>", ToolName: "<tool>", Arguments: { ... } })`; for eager tools use `mcp_<server-name>_<tool>({ ... })`.

### tool_name_a
...
```

### Phase 4: Validate

After generating, perform these checks:
1. Read back every generated `.md` file
2. Verify every server name matches the session `<mcp_servers>` / `mcp_config.json` name verbatim (case-sensitive)
3. Verify every tool has both a parameter table and a schema-valid example (do not invoke mutating tools to test examples)
4. Verify YAML frontmatter is valid with a recognized Antigravity `trigger` (`model_decision` by default, or `always_on` if requested) and `description`
5. Verify each generated file is under 24,000 bytes (Antigravity's per-file rule cap) and under 300 lines
6. Report results to the user:
   - Files generated and any `.md.bak` backups (paths)
   - Total servers / tools documented
   - Any tools skipped (zero-arg) or servers that failed discovery

## Rules

- Server names MUST exactly match the configured / session names — copy verbatim, do not rename
- One schema-valid example per tool minimum, covering the most common use case; keep credentials out of examples
- For enum fields, list all allowed values in the Description column
- Do NOT fabricate parameter names — if discovery fails and the user cannot provide info, skip that tool and note it in the report
- Do NOT include tools that require zero arguments
- Keep each generated file under 300 lines and strictly under 24,000 bytes
- Generated files are workspace-scoped (`.agents/rules/`), not global (`~/.gemini/config/rules/`)
