# Notion MCP Failure Modes and Workflows

Load this reference when an update misses, content looks wrong after a write, or you need multi-step editing patterns.

## Anchor string selection for `update_content`

Choosing the right `old_str` is the difference between a successful update and a miss.

### Best anchors (most reliable)

1. **Section headings** — `## 3.2 Attention Mechanism` is almost always unique.
2. **Multi-line code comment blocks** — unique and unlikely to repeat.
3. **Heading + first line combination** — `## Section Title\n\nFirst paragraph text`

### Acceptable anchors

4. **Unique phrases** within the content — but verify uniqueness via the fetched content.
5. **Table header rows** — usually unique enough if the table structure is distinct.

### Dangerous anchors (avoid)

6. **Single bullet points** — `- **Bold item**` may match multiple locations.
7. **Short generic phrases** — `The model` or `## Summary` might repeat.
8. **Content you wrote from memory** — always copy from the fetched content.
9. **A citation token, generated link, or whole table** — match the sentence or cell text around it. A pipe table may come back as `<table>`.

Keep escapes that are part of the page, such as `\>` inside a callout. Do not add a second backslash because the fetch response serialized the first one. If a match misses, fetch once and try the other spelling. Do not keep alternating.

### Insertion patterns

Insert **before** an existing heading:

```json
{
  "old_str": "last line of previous section\n## Next Section Heading",
  "new_str": "last line of previous section\n\n## NEW SECTION\n\nNew content here.\n\n---\n\n## Next Section Heading"
}
```

Append **after** an existing section:

```json
{
  "old_str": "last line of the section where you want to append",
  "new_str": "last line of the section where you want to append\n\n### New Subsection\n\nNew content here."
}
```

## Common failure modes and fixes

### Update matched nothing

**Symptom**: The page did not change. The tool result lists the miss in `warnings`, or the call fails because no content-changing operation matched.

**Cause**: `old_str` does not exactly match the current page.

**Fix**: Re-fetch once, copy a unique sentence from that fetch, and retry once. If the second attempt misses, stop and tell the user. Common mismatches:

- Extra or missing whitespace or newlines
- A page escape such as `\>` copied with an extra backslash, or a page escape omitted
- Content already changed by an earlier update in the same session (stale fetch)
- `allow_async`, `page_size`, `replace_all_matches`, or `allow_deleting_content` sent as a string (`"false"`, `"10"`) instead of a JSON boolean or number

Do not re-fetch only to confirm a content update that returned no warnings. Re-fetch when a warning is set, the edit changes structure or an image, or the next edit needs the saved Markdown.

### Multiple matches

**Symptom**: Update applies to the wrong location, or does not apply at all.

**Cause**: `old_str` appears in multiple places (default: operation fails).

**Fix**: Extend `old_str` with more surrounding context until unique, or set `replace_all_matches: true` when every occurrence should change.

### Quote block absorbs subsequent content

**Symptom**: After updating, content after a `>` line is missing, duplicated, or rendered inside a quote block.

**Cause**: Used `>` blockquote syntax.

**Fix**: Replace with `<callout>` tag syntax. If the page is badly broken, use `replace_content` to rewrite the entire page.

### Code block inside callout breaks

**Symptom**: A fenced code block inside a `>` quote renders incorrectly or disappears.

**Cause**: Notion quote blocks do not support embedded fenced code blocks.

**Fix**: Move the code block outside the callout, or use `<callout>` tag syntax.

### Created page appears as child page instead of database entry

**Symptom**: New page is nested under another page instead of appearing as a sibling in the database.

**Cause**: Used `page_id` parent instead of `data_source_id`.

**Fix**: Create again with the correct parent. Trash the wrong page with `notion-delete-pages` only after the user confirms that exact page.

### Page creation succeeds but title is blank

**Symptom**: Page is created but has no title.

**Cause**: Used wrong property key for the title (e.g. `Name` instead of the schema's title property).

**Fix**: Fetch the data-source schema first. Use `update_properties` with the correct title property name from the schema.

### Wrong database placement

**Symptom**: Page created in wrong database or as workspace private page.

**Cause**: Omitted parent or used database URL as `page_id` instead of `data_source_id`.

**Fix**: Always `notion-fetch` the database URL first to get data-source IDs (`collection://...`).

## Multi-step editing workflows

### Section insertion with renumbering

When inserting a new section between existing ones, batch all renumbering in one `update_content` call:

```json
{
  "content_updates": [
    {"old_str": "## 3 — Old Section Three", "new_str": "## 4 — Old Section Three"},
    {"old_str": "## 4 — Old Section Four", "new_str": "## 5 — Old Section Four"},
    {"old_str": "see Section 3", "new_str": "see Section 4"},
    {"old_str": "see Section 4", "new_str": "see Section 5"},
    {"old_str": "end of section 2 content\n## 4 — Old Section Three",
     "new_str": "end of section 2 content\n\n## 3 — New Section\n\nNew content.\n\n---\n\n## 4 — Old Section Three"}
  ]
}
```

Put renumbering replacements **before** the insertion replacement to avoid intermediate states where later `old_str` values no longer match.

### Major restructure

For restructures involving more than 3–4 surgical edits:

1. Fetch the full page
2. Reconstruct the entire content with changes applied
3. Use `replace_content` with `new_str` to write the whole page at once
4. Fetch to verify

When using `replace_content`, child pages and databases must be preserved via `<page url="...">` or `<database url="...">` tags from the fetch output. If the tool lists children that would be deleted, show that list and wait. Set `allow_deleting_content` to `true` only after the user confirms. Do not send `properties` on `update_content`, `insert_content`, or `replace_content`. `properties` belongs to `update_properties`.

### Cross-reference updates

When content references another page's structure:

1. Update the source page
2. Search for pages that cross-reference the changed section
3. Update cross-references in those pages

## JSON types

Tool arguments use native JSON types:

- Booleans: `true` and `false`, including `allow_async`, `replace_all_matches`, `allow_deleting_content`, and `user_confirmed`
- Numbers: `10`, including `page_size`
- Arrays and objects in the shape the live schema documents

A string `"false"` or `"10"` fails validation. Read the live schema before calling a tool whose arguments you have not used in this session.

## Search and database queries

`notion-search`:

- `page_size` is an integer from 1 to 50. The default is 10.
- Omit `filters` and `sort` unless the request needs them.
- `filters.title_only`, `filters.last_edited_date_range`, `filters.edited_by_user_ids`, more than one teamspace, and any `sort` other than `relevance` require Business or Enterprise. On other plans the tool drops those options and says so.
- Do not call `notion-get-tool-access` before a routine search. Call it when diagnosing access. If that result shows `ai_search` available and `search` omitted, use `ai_search` for content search.

`notion-query-data-sources` takes one top-level `data` object. Put `mode`, `data_source_urls`, `data_source_url`, `query`, `params`, filters, and view arguments inside `data`.

```json
{
  "data": {
    "mode": "sql",
    "data_source_urls": ["collection://<data-source-id>"],
    "query": "SELECT * FROM [collection://<data-source-id>] LIMIT 10"
  }
}
```

`data_source_urls` is an array of `collection://` strings from fetch, inside `data`. Use rows mode when the result must keep mentions and rich text. SQL can omit them. If a SQL correction fails, the next call is `notion-fetch`, not another guessed query.

## File upload failures

- HTTP 401 on the upload POST: retry once with a new `notion-create-file-upload`. Then stop.
- `notion-create-attachment` with `source_file_id` rejects `filename`. Omit `filename` and `content_type`.
- Do not replace an image from memory. Fetch the current `notion-file-block://` source and replace that source.
- Do not print upload headers, upload URLs, or signed download URLs.
- Leave the current image in place until the new upload status is `uploaded`.
