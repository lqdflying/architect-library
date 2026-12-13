---
name: azure-iac-diagram
description: Draw or restyle an Azure IaC or landing-zone architecture, environment or infrastructure diagram. Show one environment end to end, including shared and externally owned dependencies. Use the requested style, the project reference or the house layout, in that order. Verify paths and style in the rendered PNG with excalidraw-diagram.
---

# Azure IaC Diagram

Show how the selected environment works across ownership boundaries. The vendor handoff limits what the sender delivers. That limit does not narrow the topology.

**REQUIRED BASE SKILL:** `excalidraw-diagram`. It owns the Excalidraw JSON, the official Azure and vendor icons, bindings, the collision pass, and the render and validation loop. Follow it for all of those. This skill adds the design the base skill leaves open.

## Load First

1. Inspect the project’s existing environment diagrams, including the rendered reference and its editable source when available. Follow the user’s chosen style first. Otherwise match the established project style, using the closest sibling environment as a reference. Use `references/layout-and-style.md` when the user requests the house style or when neither the user nor the project supplies a style.
2. From `excalidraw-diagram`: `references/azure-icons.md`, `references/vendor-icons.md`, `references/json-schema.md`, `references/element-templates.md`, `references/render-validate.md`, and `references/edit-existing.md` when the file already exists.

Do not load `visual-patterns.md` or `layered-server-architecture.md` from the base skill. The table below describes the house layout. When matching a project reference, retain its visual conventions instead.

## What This Skill Overrides In The Base Skill

| Base skill rule | Rule for this diagram |
|---|---|
| Pick a visual pattern per concept; avoid uniform rows | Use the zone layout in `references/layout-and-style.md`. Endpoint and service rows are uniform on purpose |
| Technical diagrams carry evidence artifacts | No callout boxes or summary strips, and one dark panel only: the call details in the Central AI service box. Elsewhere the names, CIDRs, ports, and settings in the captions are the evidence |
| Architecture route colors (blue ingress, green data access) | Use the route key in `references/layout-and-style.md`. Its legend goes on every drawing |
| Rounded rectangles | Boundaries and boxes have sharp corners. Only the user actor is an ellipse |

Everything else in the base skill still applies: official icons for every Azure service and every private endpoint, cached vendor icons, 16px minimum text, orthogonal routes, bound arrows, the collision pass, and the render loop.

## Rules

- **One environment per drawing.** Use the selected environment’s names, subnets and addresses. Keep the real names of shared services even when they contain another environment token. Label them as shared. Never copy a sibling’s allocations, access grants or deployment status. For a multi-environment design without a selected target, draw the first environment to be built.
- **Use verified inputs.** Take names, addresses, ports, SKUs and settings from the design, IaC, published address plan or live reads. Distinguish designed paths from working paths. A reference drawing supplies style only.
- **Pending is amber.** An undecided setting, an unallocated address or subnet, or a proposal that waits for approval is amber text, and an amber dashed arrow when a whole path is conditional. Write what is pending and who owns it. Do not draw a pending item as settled.
- **Show the whole path.** Follow each workload from its caller through ingress, compute, private services and egress. Include the shared and external components it uses even when another team provisions them. Keep them outside project ownership boundaries. For a project workload inside a shared cluster, label the cluster as shared and show the workload in its namespace.
- **Show shared AI calls.** When the design uses the central AI service, connect the callers to the gateway private endpoint, API Management and shared Foundry account. Group them separately and show the verified host and caller header when known. Use the Central AI service box and call panel in the house layout. Never show a key value.
- **Place each private endpoint in its subnet.** Connect it to its target service outside the subnet. Keep inbound endpoints distinct from outbound VNet integration.
- **Draw each App Service or Functions app once.** Show both network sides when used. Keep the plan in the app caption. In the house layout, use the dedicated app block with the inbound and integration subnets.
- **Leave out what the design does not have.** Drop an empty zone or band and close the gap. Do not keep an empty box for symmetry.
- **No second story.** No timeline, phase list, apply order, or role-assignment table on this drawing. Those belong in the design document or in a separate drawing.

## Workflow

1. **Inventory paths.** List compute resources, subnets, endpoints and services from the design and IaC. Trace ingress (for example, F5 to the AKS Gateway and workload), outbound traffic through the actual firewall (such as Palo Alto), private endpoints and their services, deployment, DNS, identity, telemetry and shared APIs where used. Record ownership, status and environment-specific values for each path. Include only dependencies supported by the design or deployment.
2. **Apply the selected style.** When matching a reference, preserve its orientation, grouping, icons, typography, colors, route meanings and legend. Reflow for differences in the target environment. With the house layout, place endpoint rows first to size the PaaS box and external band.
3. **Write the JSON** as the base skill requires, one section at a time, with stable descriptive IDs. Group each icon with its caption.
4. **Embed icons** with the base skill's helpers. Every depicted endpoint gets its own Private Endpoints icon.
5. **Validate and render** with the base skill: binding and orthogonality checks, collision pass, render, view the PNG, crop and view the dense regions, fix, and repeat.
6. **Check against this skill**: the checklist below.
7. **Link the drawing** from the design document, PNG first and the `.excalidraw` source beside it.

Save both files beside the design: `design-docs/<project>-<env>-architecture.excalidraw` and `.png`. A drawing that serves a multi-environment design may be named `<project>-architecture`.

## Delivery Checklist

- [ ] One environment; no placeholder tokens in any label
- [ ] Compare the PNG with the inventory and trace each path from caller to destination. Restore any missing hop, including shared ingress, firewall, gateway and platform services. Ownership is clear throughout.
- [ ] Check the rendered diagram against the selected style. When matching a reference, compare both images side by side at the same scale. When using the house layout, check its zones, rows, style tokens, title templates and route key. The legend explains only the routes drawn.
- [ ] Each name, subnet and address matches the target or a verified shared dependency. Every pending item is amber and identifies the owner.
- [ ] Each private endpoint connects to its target. App and AI paths show the network sides and services the design uses.
- [ ] Base skill validation passed: bindings reciprocal, routes orthogonal, no collisions, every icon visible in the viewed PNG
- [ ] The design document links the PNG and the source

Report in the reply any service that has no cached icon and was drawn as a labeled box.
