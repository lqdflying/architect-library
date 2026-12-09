# Notion MCP Content Formatting

Load this reference when formatting page content for `notion-create-pages`, `notion-update-page`, or `notion-fetch` output interpretation.

For the full Notion-flavored Markdown specification, fetch `notion://docs/notion-flavored-markdown-spec` via `notion-fetch`. Do not guess syntax.

## Callout blocks

**This is the single most error-prone formatting element.**

Correct syntax:

````markdown
<callout icon="📌" color="gray_bg">
Content line 1 here.
Content line 2 here.
**Bold text** and `inline code` work inside callouts.
</callout>
````

Rules:

- Body lines are plain Markdown. Do not indent them, and do not put a blank line against the opening or closing tag.
- The `>` character inside a callout **must be escaped as `\>`**. Example: `shape changes from [2, 768] \> [2, 3072]`
- Available colors: `gray_bg`, `yellow_bg`, `blue_bg`, `red_bg`, `green_bg`, `purple_bg`, `pink_bg`, `orange_bg`, `brown_bg`
- Use `<quote>` for a real quote. A line that starts with `>` is not the tag form.

**NEVER use `>` blockquote syntax for callouts.**

| Syntax | Notion renders as | Problem |
| :--- | :--- | :--- |
| `> text` | Quote block | Absorbs all subsequent content until a blank line; does NOT support embedded code blocks |
| `<callout icon="..." color="...">` | Callout block | Independent block, supports icon + background color, does not absorb subsequent content |

The `>` quote block absorption bug: when you write `> some text` followed by a code block or more paragraphs, Notion's quote block **swallows everything after it** into the quote. This causes content duplication, missing sections, and broken code blocks. The only fix is to not use `>` for callouts.

## Tables

The spec has two table forms. Do not mix them in one table.

Plain table (no color, width, or header-column styling):

```markdown
| Column 1 | Column 2 |
| --- | --- |
| `cell` | [docs](https://example.com) |
```

Styled table:

````markdown
<table header-row="true">
<tr>
<td>Column 1</td>
<td>Column 2</td>
</tr>
<tr>
<td>Row 1</td>
<td>Row 1</td>
</tr>
</table>
````

- Use `<table>` when a cell or the table needs `color`, a column width, or `header-column`.
- `header-row="true"` makes the first row a header row.
- Optional `<colgroup>` with `<col width="...">` sets column widths.
- Cells are inline only. Use backticks for inline code, not a `<code>` tag. Use `<br />` for a line break inside a cell.
- A pipe table can come back from `notion-fetch` as `<table>`. Edit that fetched form. Match the cell text. Do not rewrite the table wrapper unless the table structure is changing.

## Toggles

`<details>` and `<summary>` are stored as literal text. Use `<toggle>`.

The title is the first line inside the tag. Children follow one blank line. Do not put a blank line against the opening or closing tag.

````markdown
<toggle heading="h2">
Implementation Details

Fenced code stays a normal fence. Do not indent the fence.

```javascript
const x = 42;
```
</toggle>
````

`heading` is `h1`, `h2`, `h3`, or `h4`. Fetch after writing and confirm the toggle is a real block.

## Links and citations

Numbered footnote definitions do not round-trip. This form is invalid:

```markdown
Statement.[^1]

[^1]: [Source](https://example.com)
```

The spec's citation form is `[^URL]`, for example `[^https://docs.oracle.com/example]`. A normal external link is `[label](https://example.com)`.

For a long page, a final list of normal links is easier to edit later:

```markdown
## Source library

- [Oracle - Native Ingress Controller configuration](https://docs.oracle.com/example)
```

Do not use a fetched citation token or a generated link as `old_str`. Match the sentence around it.

## Images and files

Draw a diagram with `excalidraw-diagram`. For an Azure IaC project diagram, use `azure-iac-diagram`. This skill only attaches the finished file.

### Upload a local file

1. Call `notion-create-file-upload` with `filename`. Omit `content_type` unless it matches the extension.
2. POST the file once as multipart form field `file` to the returned `upload_url`, and send every returned `upload_headers` value.
3. Do not print, log, or commit `upload_headers`, the upload URL, bearer tokens, or signed download URLs.
4. Confirm the upload status is `uploaded`. Insert the returned `suggested_markdown` unchanged.
5. On HTTP 401, confirm the upload id belongs to that URL and the upload has not expired. Retry once with a new `notion-create-file-upload`. If it fails again, stop. Do not repeat the same authorization.

### Other sources

`notion-create-attachment` takes exactly one source:

| Source | When | Filename |
| :--- | :--- | :--- |
| `content` | UTF-8 text up to 200 KiB | Required |
| `source_url` | Direct public HTTPS URL, no cookies, auth headers, or redirects | Required |
| `source_file_id` | Upload this integration already finished | Omit `filename` and `content_type` |

HTML attachments render through `<embed source="file-upload://..." />`. Do not put HTML in a code block. Use the markdown the tool returns.

### Page markup

The spec's image form is `<image source="...">caption</image>` or `![caption](url)`. Uploaded non-HTML files use `<file source="file-upload://..." />`. Do not add an `alt` attribute. Put each image in its own block with a blank line around it.

To replace an image or file:

1. `notion-fetch` the page.
2. Copy the current `notion-file-block://...` source exactly.
3. Replace that source with the new upload reference. On a `<file>` block, keep the caption and any existing `url` attribute.
4. Fetch again and confirm the filename, the new reference, and the surrounding blocks.

`notion-get-file-download-urls` resolves up to 25 `notion-file-block://` references. Keep the stable reference in page edits. Do not print the signed URL.

## Empty paragraphs and literal tags

An empty paragraph is `<p />`. Tags the spec does not list, including `<aside>`, `<details>`, and `<div>`, are stored as literal text.

## Code blocks

Standard fenced code blocks work:

````markdown
```javascript
// All code block content must be English only
const result = model.predict(input);
```
````

Rules:

- A language tag (`javascript`, `python`, `yaml`) is supported.
- Fence the block. Do not indent the fence to make it a code block.
- **All human-readable text inside code blocks must be English** — comments, strings, log output, error messages, variable names.

## Headings

- Use `##` (H2) as the starting heading level in page content. H1 (`#`) conflicts with the page title.
- For sub-sections: `###` (H3), `####` (H4).
- Square brackets in headings must be escaped: `### Shape \\[2, 768\\]`
- Do not put the page title in content. Set it via `properties` on create or `update_properties`.

## Inline formatting

- **Bold**: `**text**`
- *Italic*: `*text*`
- `Inline code`: backtick-wrapped
- ~~Strikethrough~~: `~~text~~`
- Links: `[display text](url)`
- Gray annotation text: `<span color="gray">*annotation text*</span>`

## Math / LaTeX

- Inline: `$formula$`
- Display math: bare `$$` lines around the equation. Do not use same-line `$$formula$$`.
- Notion's LaTeX support is limited. Test complex formulas after writing.
