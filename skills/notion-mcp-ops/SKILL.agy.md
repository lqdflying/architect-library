---
name: notion-mcp-ops
description: >-
  Authoritative reference for operating Notion via the Notion MCP — CRUD operations,
  content formatting (callouts, tables, toggles, code blocks), file attachments, and
  failure-avoidance patterns. Use whenever you need to create, read, update Notion pages;
  format content with callouts, tables, toggles, or code blocks; attach a file or image;
  troubleshoot update misses or content round-trip bugs; or design multi-step Notion
  editing workflows. Trigger when the user mentions Notion, update my notes, add to the
  page, create a new page, callout, notion table, or references any Notion page ID.
---

# Notion MCP Operations (Antigravity)

Use the **Notion MCP** tools for all Notion workspace operations. Training-data assumptions about Notion APIs are unreliable — follow this skill and live tool schemas.

> **MCP server name**: Check the `<mcp_servers>` list in this session for the Notion server name (typically `notion`, or `<plugin>_notion` if provided by a plugin). By default Antigravity lazy-loads Notion tools: read the schema file `<appDataDir>/mcp/<server>/<toolName>.json` (`~/.gemini/antigravity-cli/mcp/<server>/` in CLI, `~/.gemini/antigravity/mcp/<server>/` in App/IDE) before calling, then invoke via `call_mcp_tool`. If a tool is listed under `Eager`, call `mcp_<server>_<toolName>` directly. If no Notion server is connected, ask the user to run `/mcp` (CLI) or open **Customizations > Installed > MCP Servers** (App) and connect Notion.

## Load first

| Reference | When |
|-----------|------|
| [references/formatting.md](references/formatting.md) | Callouts, tables, toggles, citations, images, diagrams |
| [references/failure-modes.md](references/failure-modes.md) | Missed updates, anchors, JSON types, attachments, query shape |
| `notion://docs/notion-flavored-markdown-spec` | Before writing unfamiliar Markdown — fetch via `notion-fetch` or `read_resource` |

## When to use

- Create, read, update Notion pages or database entries
- Search workspace or query databases
- Format Notion content (callouts, tables, toggles)
- Attach a file or image. Draw a diagram with `excalidraw-diagram`; for an Azure IaC project diagram, use `azure-iac-diagram`, then attach the PNG
- Troubleshoot an update that missed or came back in a different Markdown form
- Multi-step page edits (renumbering, restructuring, cross-references)

## When NOT to use

- General markdown or documentation outside Notion (use `github-markdown`)
- Code review or security audit (use custom agents)
- Notion operations when the MCP server is not connected — ask the user to run `/mcp` (CLI) or open **Customizations > Installed > MCP Servers** (App) and connect Notion

## Tool catalog

### Primary (CRUD)

| Tool | Purpose |
|------|---------|
| `notion-fetch` | Read page, database, or data-source schema; fetch docs via `notion://docs/*` URIs |
| `notion-create-pages` | Create one or more pages under a parent or as workspace private pages |
| `notion-update-page` | Update properties, content (`update_content`, `insert_content`, `replace_content`), templates, verification |
| `notion-search` | Keyword search. Pass `page_size` as a number. Omit filters and sort unless the request needs them. |
| `notion-query-data-sources` | Query rows, SQL, or a view. Put the arguments inside `data`. |

### Secondary

| Tool | Purpose |
|------|---------|
| `notion-move-pages` | Move pages to a new parent |
| `notion-duplicate-page` | Duplicate a page |
| `notion-create-comment` | Add comments on pages or specific content |
| `notion-get-comments` | Read discussion threads |
| `notion-create-file-upload` | Prepare one short-lived upload for a local file. POST the file once, then insert the returned Markdown. |
| `notion-create-attachment` | Attach a finished upload (`source_file_id`), a small text file (`content`), or a direct public HTTPS URL (`source_url`) |
| `notion-get-file-download-urls` | Resolve `notion-file-block://` references. Do not print the signed URLs. |
| `notion-delete-pages` | Trash pages the user explicitly named, and only after confirmation |
| `notion-delete-databases` | Trash databases the user explicitly named, and only after confirmation |
| `notion-get-async-task` | Poll async create/update tasks |
| `notion-get-tool-access` | Diagnose access. Not a precheck for a routine search. |

## Golden rule: fetch before you write

**Every update workflow starts with a fetch.** This is not optional.

`update_content` matches `old_str` exactly. Copy it from the fetch you just made. A replacement that matches nothing is returned in `warnings`. The call fails when no content-changing operation matches. Pass booleans and numbers as JSON booleans and numbers (`false`, `10`), not strings.

```
WORKFLOW (every time):
1. notion-fetch          (current content)
2. Copy exact anchors from that fetch
3. notion-update-page    (apply changes)
4. Read warnings. Re-fetch when a warning is set, the edit changes structure or an image, or the next edit needs the saved Markdown.
```

One retry. If the update errors or warns that nothing matched, fetch again and retry once with the current text. A second miss: stop and tell the user.

## MCP invocation pattern

Read `<appDataDir>/mcp/<server>/<toolName>.json` before the first call to each lazy tool in the session (and `instructions.md` when present), then call:

```json
{
  "ServerName": "<server>",
  "ToolName": "notion-fetch",
  "Arguments": { "id": "<page-id-or-url>" }
}
```

Pass the JSON argument objects below as `Arguments` in `call_mcp_tool` (or directly to `mcp_<server>_<toolName>` when eager). For `notion://docs/*` URIs, pass them to `notion-fetch` or call `read_resource` with `ServerName: "<server>"` and `Uri`.

## Create — `notion-create-pages`

### Database entry (default for database rows)

Always fetch the database URL first to get data-source IDs and property schema.

```json
{
  "parent": {
    "type": "data_source_id",
    "data_source_id": "<from collection://... in fetch output>"
  },
  "pages": [{
    "icon": "📌",
    "properties": {
      "Task Name": "Page title here",
      "Status": "In Progress"
    },
    "content": "## Section\n\nBody content..."
  }]
}
```

Call `call_mcp_tool` with `ServerName: "<server>"`, `ToolName: "notion-create-pages"`, and that object as `Arguments`.

### Critical create rules

- **Title property name comes from the fetched schema** — may be `title`, `Task Name`, etc. — not assumed `Title` or `Name`.
- **Parent type `data_source_id`** for database entries. `page_id` creates a nested child page.
- **Do not put the page title in `content`** — only in `properties`.
- **Property formats** vary by type (dates, checkboxes `__YES__`/`__NO__`, relations as ID arrays) — read schema from fetch.
- **Tags/select**: use plain strings matching schema options; verify format via fetch on the collection.

### Child page (intentional nesting only)

```json
{
  "parent": { "type": "page_id", "page_id": "<parent-page-id>" },
  "pages": [{ "properties": { "title": "Child page" }, "content": "..." }]
}
```

### Verify placement

After create, fetch the new page:

- Database entry: parent shows `collection://<data-source-id>`
- Child page: parent shows `page://<page-id>`

## Read — `notion-fetch`

```json
{ "id": "<page-id-or-url>" }
```

Also useful:

```json
{ "id": "collection://<data-source-id>" }
{ "id": "self" }
{ "id": "notion://docs/notion-flavored-markdown-spec" }
```

Fetched content may differ from what you wrote. Notion stores some characters escaped, such as `\>` inside a callout. Copy those page escapes. Do not add a second escape layer from the fetch serialization, and do not match a citation token, a generated link, or a whole table. **Never use memory as `old_str`.**

## Update — `notion-update-page`

Commands: `update_properties`, `update_content`, `insert_content`, `replace_content`, `apply_template`, `update_verification`.

### `update_content` — surgical patch (most common)

```json
{
  "page_id": "<page-id>",
  "command": "update_content",
  "content_updates": [{
    "old_str": "exact string from fetched content",
    "new_str": "replacement string"
  }]
}
```

Call `call_mcp_tool` with `ServerName: "<server>"`, `ToolName: "notion-update-page"`, and that object as `Arguments`.

Rules:

- `old_str` must match exactly one location by default. Zero matches are reported in `warnings` unless every operation misses, which fails the call. Multiple matches fail that operation unless `replace_all_matches` is true.
- Use `replace_all_matches: true` only when every occurrence should change.
- Batch related edits in one call via multiple `content_updates` entries.
- Re-fetch before the next content edit on the same page. A successful update makes the previous fetch stale.
- Do not send `properties` on a content command. `properties` belongs to `update_properties`.

### `insert_content` — prepend or append

```json
{
  "page_id": "<page-id>",
  "command": "insert_content",
  "content": "## Latest update\n\nStatus here.",
  "position": { "type": "start" }
}
```

Omit `position` or use `{ "type": "end" }` to append. To place new blocks beside an existing block, set `position` to `{ "type": "after_content", "anchor": "..." }` or `{ "type": "before_content", "anchor": "..." }`. Copy `anchor` from the start of the fetched line, including its list or heading syntax.

### `replace_content` — full rewrite

```json
{
  "page_id": "<page-id>",
  "command": "replace_content",
  "new_str": "## Section 1\n\nEntire new body..."
}
```

Use when structural reorganization or many overlapping edits make `update_content` unreliable. Include all content you want to keep. Preserve child pages and databases with `<page url="...">` / `<database url="...">` from the fetch. If the tool lists children that would be deleted, show that list and wait. Set `allow_deleting_content` to `true` only after the user confirms.

Prefer `update_content` or `insert_content` for small edits. Full replace is slower and hits async limits more often.

### `update_properties`

```json
{
  "page_id": "<page-id>",
  "command": "update_properties",
  "properties": { "title": "New Page Title", "Status": "Done" },
  "icon": "🎯"
}
```

Use property names from the fetched database schema.

## Delete

Trash a page only when the user explicitly asks to delete that page. Call `notion-delete-pages` with `page_ids`. Without `user_confirmed: true` the tool deletes nothing and returns what would be trashed. Show that list and retry only after the user confirms. Trash a database with `notion-delete-databases` and `database_ids` under the same rule. Removing content inside a page is `notion-update-page`, not delete. `notion-move-pages` changes the parent and does not trash the page.

## Pre-flight checklist

Before any Notion operation:

- [ ] Fetched current page content? (mandatory for updates)
- [ ] `old_str` copied from that fetch, a unique sentence, not a citation token or a whole table?
- [ ] Using `<callout>` tags, not `>` blockquotes? (see [formatting.md](references/formatting.md))
- [ ] Plain table as a pipe table, styled table as `<table>`, and an existing table edited in the form fetch returned?
- [ ] Toggle written as `<toggle>`, not `<details>`?
- [ ] Booleans and numbers passed as JSON booleans and numbers?
- [ ] For create: `data_source_id` parent for database rows?
- [ ] For create: title property name from fetched schema?
- [ ] Headings start at H2 (`##`), not H1?
- [ ] Escaped `>` as `\>` inside callouts?
- [ ] File insert uses the markdown returned by the upload, with no `alt` attribute?
- [ ] `allow_deleting_content` and trash left unset unless the user confirmed?
