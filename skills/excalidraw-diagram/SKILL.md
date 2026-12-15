---
name: excalidraw-diagram
description: Create or refine Excalidraw diagrams when requested or selected for an architecture, workflow, or concept diagram without another requested format. Use azure-iac-diagram for its Azure IaC layout. Done when bindings, icon coverage, collisions, and rendered layout have been checked and the PNG inspected. Rendering requires the Excalidraw runtime. Use official cached Azure icons or report a labeled-box fallback when unavailable.
---

# Excalidraw Diagram Creator

Generate `.excalidraw` JSON files that **argue visually**, not just display information.

**Setup:** If the user asks you to set up this skill (renderer, dependencies, etc.), see `README.md` for instructions.

## Load First

- `references/color-palette.md` — all colors and brand styles (read before every diagram)
- `references/layered-server-architecture.md` — **MCP/server architecture layout** (read before any backend, MCP, or multi-client system diagram)
- `references/visual-patterns.md` — fan-out, convergence, timeline, tree, and other patterns
- `references/shape-and-layout.md` — shape meaning, color, layout, text rules
- `references/azure-icons.md` — **required for Azure diagrams, Microsoft Entra ID and Microsoft Graph**. Look up and embed the cached artwork at its original proportions.
- `references/vendor-icons.md` — **required when a node is F5, Palo Alto Networks, NGINX, Datadog, GitHub, or GitHub Actions**: offline SVG lookup and embedding, with the brand fill applied only at embed
- `references/edit-existing.md` — **editing an existing file**: geometric collision pass before the first PNG (load this when changing a diagram, not only when creating one)
- `references/element-templates.md` — copy-paste JSON templates per element type
- `references/json-schema.md` — Excalidraw JSON structure details
- `references/render-validate.md` — mandatory render-view-fix loop and visual QA checklist

## Customization

**Diagram colors and brand-specific styles live in one file:** `references/color-palette.md`. Read it before generating any diagram and use it for shape fills, strokes, text colors and evidence backgrounds. Official service icons, and the cached F5, Palo Alto Networks, NGINX, Datadog, GitHub, and GitHub Actions marks, are the exception: preserve their native artwork and colors.

To make this skill produce diagrams in your own brand style, edit `color-palette.md`. Everything else in this file is universal design methodology and Excalidraw best practices.

---

## Core Philosophy

**Diagrams should ARGUE, not DISPLAY.**

A diagram isn't formatted text. It's a visual argument that shows relationships, causality, and flow that words alone can't express. The shape should BE the meaning.

**The Isomorphism Test**: If you removed all text, would the structure alone communicate the concept? If not, redesign.

**The Education Test**: Could someone learn something concrete from this diagram, or does it just label boxes? A good diagram teaches—it shows actual formats, real event names, concrete examples.

---

## Depth Assessment (Do This First)

Before designing, determine what level of detail this diagram needs:

### Simple/Conceptual Diagrams
Use abstract shapes when:
- Explaining a mental model or philosophy
- The audience doesn't need technical specifics
- The concept IS the abstraction (e.g., "separation of concerns")

### Comprehensive/Technical Diagrams
Use concrete examples when:
- Diagramming a real system, protocol, or architecture
- The diagram will be used to teach or explain (e.g., YouTube video)
- The audience needs to understand what things actually look like
- You're showing how multiple technologies integrate

**For technical diagrams, you MUST include evidence artifacts** (see below).

### Layered Server Architecture
Use the layout in `references/layered-server-architecture.md` when:
- Diagramming an MCP server, API gateway, or multi-client backend
- The system has external actors (AI, tools, browser), a central server, route/tool layers, and persistence
- Auth and admin are cross-cutting sidebars, not part of the main request spine

Read `layered-server-architecture.md` before generating JSON. Build section-by-section per that guide.

---

## Research Mandate (For Technical Diagrams)

**Before drawing anything technical, research the actual specifications.**

If you're diagramming a protocol, API, or framework:
1. Look up the actual JSON/data formats
2. Find the real event names, method names, or API endpoints
3. Understand how the pieces actually connect
4. Use real terminology, not generic placeholders

Bad: "Protocol" → "Frontend"
Good: "AG-UI streams events (RUN_STARTED, STATE_DELTA, A2UI_UPDATE)" → "CopilotKit renders via createA2UIMessageRenderer()"

**Research makes diagrams accurate AND educational.**

---

## Evidence Artifacts

Evidence artifacts are concrete examples that prove your diagram is accurate and help viewers learn. Include them in technical diagrams.

**Types of evidence artifacts** (choose what's relevant to your diagram):

| Artifact Type | When to Use | How to Render |
|---------------|-------------|---------------|
| **Code snippets** | APIs, integrations, implementation details | Dark rectangle + syntax-colored text (see color palette for evidence artifact colors) |
| **Data/JSON examples** | Data formats, schemas, payloads | Dark rectangle + colored text (see color palette) |
| **Event/step sequences** | Protocols, workflows, lifecycles | Timeline pattern (line + dots + labels) |
| **UI mockups** | Showing actual output/results | Nested rectangles mimicking real UI |
| **Real input content** | Showing what goes IN to a system | Rectangle with sample content visible |
| **API/method names** | Real function calls, endpoints | Use actual names from docs, not placeholders |

The key principle: **show what things actually look like**, not just what they're called.

---

## Multi-Zoom Architecture

Comprehensive diagrams operate at multiple zoom levels simultaneously. Think of it like a map that shows both the country borders AND the street names.

### Level 1: Summary Flow
A simplified overview showing the full pipeline or process at a glance. Often placed at the top or bottom of the diagram.

### Level 2: Section Boundaries
Labeled regions that group related components. These create visual "rooms" that help viewers understand what belongs together.

### Level 3: Detail Inside Sections
Evidence artifacts, code snippets, and concrete examples within each section. This is where the educational value lives.

**For comprehensive diagrams, aim to include all three levels.** The summary gives context, the sections organize, and the details teach.

---

## Container vs. Free-Floating Text

**Not every piece of text needs a shape around it.** Default to free-floating text. Add containers only when they serve a purpose.

| Use a Container When... | Use Free-Floating Text When... |
|------------------------|-------------------------------|
| It's the focal point of a section | It's a label or description |
| It needs visual grouping with other elements | It's supporting detail or metadata |
| Arrows need to connect to it | It describes something nearby |
| The shape itself carries meaning (decision diamond, etc.) | Typography alone creates sufficient hierarchy |
| It represents a distinct "thing" in the system | It's a section title, subtitle, or annotation |

**Typography as hierarchy**: Use font size, weight, and color to create visual hierarchy without boxes. A 28px title doesn't need a rectangle around it.

**The container test**: For each boxed element, ask "Would this work as free-floating text?" If yes, remove the container.

---

## Design Process (Do This BEFORE Generating JSON)

### Step 0: Assess Depth Required
Before anything else, determine if this needs to be:
- **Simple/Conceptual**: Abstract shapes, labels, relationships (mental models, philosophies)
- **Comprehensive/Technical**: Concrete examples, code snippets, real data (systems, architectures, tutorials)

**If comprehensive**: Do research first. Look up actual specs, formats, event names, APIs.

### Step 1: Understand Deeply
Read the content. For each concept, ask:
- What does this concept **DO**? (not what IS it)
- What relationships exist between concepts?
- What's the core transformation or flow?
- **What would someone need to SEE to understand this?** (not just read about)

### Step 2: Map Concepts to Patterns
- **Server/MCP/backend architecture** → `references/layered-server-architecture.md` (vertical spine + auth/admin sidebars)
- **Everything else** → `references/visual-patterns.md` (fan-out, convergence, tree, timeline, spiral, cloud, assembly line, side-by-side, gap/break)

### Step 3: Ensure Variety
For multi-concept diagrams: **each major concept must use a different visual pattern**. No uniform cards or grids.

### Step 4: Sketch the Flow
Before JSON, mentally trace how the eye moves through the diagram. There should be a clear visual story.

Choose one primary visual argument. Do not add a delivery timeline, summary strip, or footer that only restates that argument. Keep the labels the drawing needs so it can be read on its own. A timeline or sequence stays when it is part of the question.

Arrange regions around the main relationships, keeping unrelated boundaries out of their paths. Prefer folded orthogonal routes for architecture diagrams, with separate lanes for offset nodes and fan-out paths; keep aligned horizontal or vertical links straight. Plan attachment sides and caption placement together. Use clean right-angle bends without zigzags or long detours, and distinguish major route families with the colors in `references/color-palette.md`.

When reviewing a manually edited diagram, compare its relationships and current design facts separately from its layout changes. Preserve user-approved routing, colors and placement unless the request or a verified defect requires a change. Judge routes together at overview size; a collision-free diagonal is not automatically clearer than a folded lane. Do not keep a route that collides or states the wrong relationship.

Apply the font scale and repeated-row alignment rules in `references/shape-and-layout.md` before fitting containers. When refining a diagram, rewrite unclear labels without changing the design's meaning. Check every depicted private endpoint against `references/azure-icons.md`; a service icon does not cover its endpoint nodes.

### Step 5: Generate JSON
Only now create the Excalidraw elements. Read `references/shape-and-layout.md` for shape, color, layout, and text rules. See `references/element-templates.md` for copy-paste templates. **See below for how to handle large diagrams.**

### Step 5b: Collision pass (when editing an existing file)
If the task changes an existing `.excalidraw`, read `references/edit-existing.md` and run the geometric collision pass **before** the first PNG. Shift the occupied band, not only IDs that share a prefix. A small `shift_region.py` helper is allowed for that pass.

### Step 6: Render & Validate (MANDATORY)
After generating or editing the JSON, you MUST run the render-view-fix loop until the diagram looks right. This is not optional — see `references/render-validate.md` for the full process. The renderer caps the PNG under the 30,000-patch vision limit. Read that PNG. Crop and Read the grown region from it; a full-page summary misses local overlap.

---

## Large / Comprehensive Diagram Strategy

**For comprehensive or technical diagrams, you MUST build the JSON one section at a time.** Do NOT attempt to generate the entire file in a single pass. This is a hard constraint — output limits and quality both favor section-by-section builds.

### The Section-by-Section Workflow

**Phase 1: Build each section**

1. **Create the base file** with the JSON wrapper (`type`, `version`, `appState`, `files`) and the first section of elements.
2. **Add one section per edit.** Each section gets its own dedicated pass — take your time with it.
3. **Use descriptive string IDs** (e.g., `"trigger_rect"`, `"arrow_fan_left"`) so cross-section references are readable.
4. **Namespace seeds by section** (e.g., section 1 uses 100xxx, section 2 uses 200xxx) to avoid collisions.
5. **Update cross-section bindings** as you go.

**Phase 2: Review the whole** — cross-section arrows, spacing, IDs, and bindings. A relationship is attached only when both endpoint bindings name real elements and each of those elements lists the arrow in `boundElements`. See `references/render-validate.md`.

**Phase 3: Render & validate** — run the loop in `references/render-validate.md`.

### What NOT to Do

- **Don't generate the entire diagram in one response.**
- **Don't use a coding agent** to generate the JSON from scratch.
- **Don't write a Python generator** that synthesizes a whole poster.

**Allowed:** a short collision/shift script when **editing** an existing file (AABB, band shift, rewrite with `ensure_ascii=False`). That is layout QA — see `references/edit-existing.md` and `references/shift_region.py`.

---

## JSON Structure

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "https://excalidraw.com",
  "elements": [...],
  "appState": {
    "viewBackgroundColor": "#ffffff",
    "gridSize": 20
  },
  "files": {}
}
```

See `references/json-schema.md` for additional schema details.

---

## Icon and route requirements

Use cached Simple Icons SVGs for F5, Palo Alto Networks, NGINX, Datadog, GitHub, and GitHub Actions nodes. Use readable text, aligned icon rows, folded orthogonal routes, and meaningful route colors. Keep aligned horizontal or vertical links straight. When editing an existing `.excalidraw`, run the geometric collision pass before the first PNG.

## Validation requirements

Use a labeled box and report the fallback when an Azure service or depicted private endpoint has no official icon. Validate bindings, icon coverage, and rendered layout separately from the geometric collision pass. Keep the rendered PNG under the 30,000-patch vision limit and inspect it.

## Quality Checklist

### Depth & Evidence (Check First for Technical Diagrams)
1. **Research done**: Did you look up actual specs, formats, event names?
2. **Evidence artifacts**: Are there code snippets, JSON examples, or real data?
3. **Multi-zoom**: Does it have summary flow + section boundaries + detail?
4. **Concrete over abstract**: Real content shown, not just labeled boxes?
5. **Educational value**: Could someone learn something concrete from this?

### Conceptual
6. **Isomorphism**: Does each visual structure mirror its concept's behavior?
7. **Argument**: Does the diagram SHOW something text alone couldn't?
8. **Variety**: Does each major concept use a different visual pattern?
9. **No uniform containers**: Avoided card grids and equal boxes?

### Container Discipline
10. **Minimal containers**: Could any boxed element work as free-floating text instead?
11. **Lines as structure**: Are tree/timeline patterns using lines + text rather than boxes?
12. **Typography hierarchy**: Are font size and color creating visual hierarchy (reducing need for boxes)?

### Structural
13. **Connections**: Every relationship the diagram claims has a traceable connector. Node-to-node arrows bind both ends, and both endpoint elements list the arrow
14. **Flow**: Clear visual path without avoidable crossings or zigzags; architecture diagrams use folded orthogonal lanes, aligned straight links and consistent route colors
15. **Hierarchy**: Important elements are larger/more isolated

### Technical
16. **Text clean**: Clear wording and the default 16px architecture minimum; readable at the intended viewing size
17. **Font**: `fontFamily: 3`
18. **Roughness**: `roughness: 0` for clean/modern (unless hand-drawn style requested)
19. **Opacity**: `opacity: 100` for all elements (no transparency)
20. **Container ratio**: <30% of text elements should be inside containers

### Layered Server Architecture (when applicable)
28. **Vertical spine**: Request flow readable top-to-bottom through server → routes → safety → store → DB
29. **Three-tier labels**: Route/tool boxes have nearby gray detail captions with real names; placement keeps connectors clear
30. **Actor ellipses**: External clients at top are ellipses, color-coded (purple AI, orange tool, blue browser)
31. **Dashed boundaries**: Auth (purple) and admin/route (navy) regions grouped by dashed rectangles
32. **Spine arrow labels**: Major layer transitions have bound labels on vertical arrows
33. **Red critical layer**: Safety, merge, or guardrail logic uses the red spine bar with real function names

### Visual Validation (Render Required)
34–43: Complete the visual validation checklist in `references/render-validate.md`.
