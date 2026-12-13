# azure-iac-diagram

Draw one Azure IaC environment end to end, including its shared and external dependencies. Follow the user’s chosen style first. Otherwise match the project’s reference diagram or, when none exists, use the house layout in [Layout and style](references/layout-and-style.md).

It builds on [`excalidraw-diagram`](../excalidraw-diagram/README.md). That skill owns the Excalidraw JSON, the official Azure and vendor icons, the validation rules, and the renderer. This skill adds only the design rules and does not copy any of those files.

## Setup

No runtime of its own. Rendering uses the Excalidraw renderer set up for `excalidraw-diagram`:

```bash
bash scripts/install_deps.sh excalidraw
```

Installed with the library for Cursor, VS Code Copilot, Claude Code, Codex, and Antigravity (`agy`):

```bash
bash scripts/install_library.sh all cursor
bash scripts/install_library.sh all copilot
```

## Files

| File | Purpose |
|------|---------|
| `SKILL.md` | When to use, what it overrides in `excalidraw-diagram`, rules, workflow, delivery checklist |
| `references/layout-and-style.md` | Zone map and coordinates, row rhythm, style tokens, route key, routing, text templates |

## Change the house style

Edit `references/layout-and-style.md`. Keep the zone table, the style tokens, and the route key in that one file, and keep `SKILL.md` to rules and workflow. When a change replaces a rule of `excalidraw-diagram`, add it to the override table in `SKILL.md`.
