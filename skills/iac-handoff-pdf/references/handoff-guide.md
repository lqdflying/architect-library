# IaC handoff guide

Reference for `iac-handoff-pdf`. A handoff tells one reader, usually an application vendor or a developer team, what an environment provides after the apply and how to use it. The reader has no access to the IaC repository. Write for someone who will copy names, run commands, and report failures.

## Section catalog

`section()` numbers the sections in the order of its calls. Start with what the sender delivered, then show how the reader can reach and use it. Keep the same scope when updating a previous handoff or adapting a sibling environment.

| Section | Keep when | Content |
|---------|-----------|---------|
| Title block | Always | PIL logo, `<PROJECT ENV> Infrastructure Handoff`, scope, sender, recipient, region, version and date. State what the sender provisioned and what was verified, with the date. End with `Secret values are not included.` |
| New in version N | Every version after 1.0 | `**New in version N**, applied on <date>:` followed by one bullet per change since the previous version, each with the section it touches: `A Windows VM, <name> at <ip>, is provisioned. See section [[vm]].` The template prints the newest `HISTORY` entry. |
| Before you start | Any question below applies | One amber box on page one. Include each applicable item once, in order. |
| Environment | Always | Item / Value table with subscription, tenant, region, resource group and entry point. Identify shared infrastructure and confirmed operational context here, including the reader’s namespace and service account where applicable. |
| Provisioned resources | Always | Purpose / Name / Configuration table. Include only resources the sender provisioned. Give the exact names, access settings and limits the reader relies on. |
| Private endpoints and host names | Private endpoints, custom DNS, or controlled egress exist | Host name / Address / Port table. Tell the reader to use the normal host name, not the `privatelink` name. Then one paragraph: the egress address or range, and whom to ask for another destination. |
| Identities and access | Always | Identity / Used by / Access granted table, one row per sign-in account, cluster account, and workload identity. Show only the IDs the reader configures, usually the client ID. When two accounts share a name, add `These are different accounts. Do not use one in place of another.` Bullets after the table: what fails without the identity (for example, access keys disabled) and whom to ask for another role. |
| Sign in and check access | The reader has verified sign-in access | Give the entry point, authorized account, a scoped access check and the expected result. A workload grant does not grant the reader personal access. |
| Task sections | The reader can use or check a delivered resource | Follow the task pattern below. Exclude application build instructions, deployment workflows and other teams’ configuration procedures. |
| Guardrails | A policy denies requests | Object / Rule table: what is denied, on which operation, and what to use instead. Existing objects keep running. |
| Secrets | A delivered workload has secret access | Give secret names, purposes, verified status, readers and the supported reference format. The vendor or developer team submits `CSR 0705-Application Secret Onboarding` to the sender to add or change secrets. A grant alone does not confirm a value exists. Never include values. |
| Settings and ownership | IaC supplies initial settings | List the initial values, who maintains them and which properties IaC controls. Omit the vendor’s application configuration procedure. |
| What is not ready yet | Only when the user explicitly requests a status section | Limit it to confirmed outstanding commitments by the sender and their effect on use. Omit the section and its summary by default. |
| What this document does not include | Always | The secrets, admin credentials, and permissions that are withheld. Then `Reply to <sender> if <A>, <B>, or <C> fails`, listing each failure point the document describes. |
| Whom to contact | The reader needs reminders beyond the opening box | Need / Team table. State what to request and from whom. Avoid duplicating reminders already given. |
| Version history | Every version after 1.0 | Last numbered section. Version / Date / Changes table, newest first, printed from `HISTORY`. A reader who skipped a version finds its changes here. |
| Appendix: topology | The repo has a topology diagram | Last page: landscape, the existing PNG, one caption line naming the environment the addresses belong to. The diagram meets the appendix rule under "Writing rules". |

## Before you start items

Evaluate each question separately. Keep one numbered item per applicable prerequisite, in this order. Renumber after trimming. Omit the box only if none apply. Keep procedures, rollout steps and general advice out of the box.

| Question | Item |
|----------|------|
| Does the reader need private access to a cluster, VM or other entry point? | Name the verified access path and account. If the reader must request access, name the owner and request only. |
| Does the reader need VPN or network access from their device? | Name the required access and responsible team. |
| Does the reader depend on a shared service or need an access request before use? | Name each applicable service and whom to contact for what. If secret onboarding is a prerequisite, link to the Secrets section for `CSR 0705-Application Secret Onboarding`. |
| Do network or access changes involve coordination between teams? | End with “Allow time for integration troubleshooting.” Identify the team to work with. Avoid promising a turnaround time. |

## Task pattern

For each permitted use of a delivered resource, give the exact target, a copy-ready example or check within the reader’s access, the expected result and any relevant restriction. Identify any `<placeholder>` the reader must supply.

For example, a granted identity may read a private container. Show the container name, identity and an authorized read check. If DevOps owns the release workflow, give the deployment target and a reminder to contact DevOps for access. Leave out pipeline code, chart edits and release steps.

## Writing rules

- Verify the sender’s resources and grants against applied outputs, recorded apply results or live queries. Use the design to identify expected paths and owners. Label user-confirmed operational facts accurately and distinguish them from runtime tests.
- Establish the current state before you write `pending`, `not confirmed`, `not open` or `not ready`. Query the live object when the infrastructure already exists, including shared platform infrastructure such as a shared cluster's ingress address. Ask the user for the state of a prerequisite another team delivers, such as a firewall rule. Do not carry a status over from the design or an earlier draft.
- For work another team owns, give only the dependency, owning team and request. Avoid forms, rules, configuration steps, workarounds, deadlines and promises on their behalf. For a sender service available on request, explain how to request it without implying a request already exists.
- On shared infrastructure, say that it is shared and that the reader's access ends at its own namespace or resource group. Every command and check targets the reader's own resources, or a shared object the reader must use, such as a shared gateway or the central registry. Do not name another application's namespace or resources, and do not write a check against them, even to prove a denial.
- Use the fixed catalog entry `CSR 0705-Application Secret Onboarding` for secret onboarding. Name it in the Secrets section without asking the user for it. For other requests to the sender, use the exact catalog name. Ask the user if it is unknown.
- The appendix shows the complete topology for the selected environment. Trace the actual ingress, workload, egress, private service and shared dependency paths, including externally managed hops. A shared cluster or gateway may retain another tier’s name. Verify it serves this environment. Reject placeholders, unrelated environment values and unmarked proposed paths. If the drawing is unsuitable, explain the gap and request permission to redraw it unless already authorized.
- Use the exact resource name every time. No shortened names, no "the database" when two databases exist.
- Give an address with its port and protocol: `172.16.62.4, TCP 443`.
- One fact per sentence. Active voice. Present tense for what exists.
- State current limitations next to the affected resource. For example, an unset messaging endpoint can be requested when needed. Do not assign future work to the sender based on that setting.
- Cross-reference by section key, never by a typed number: `See section [[secrets]].` The template prints the current number as a link. Removing or moving a `section()` call renumbers every reference.
- Name teams, not people, unless the project assigned named contacts for that support path.
- Do not explain IaC internals the reader cannot act on (module names, state layout, apply phases).
- A handoff states what exists and how to use it. It asks the reader nothing: send open questions in a separate message, not in the PDF.

## Secrets policy

- Never put a secret value in the handoff, the generator, a commit message, or the chat: passwords, keys, connection strings, tokens, kubeconfig contents, SAS URLs.
- Client IDs, tenant IDs, subscription IDs, object IDs, and private addresses are identifiers, not secrets. Include one only when the reader configures or checks it.
- Name the secret and where it lives. The opening paragraph ends `Secret values are not included.`

## Versioning

- The version counts what the reader has received. Version 1.0 is the first handoff the reader receives, and each later send is the next version (1.1, 1.2, and so on). An edit to a version that has not gone to the reader stays in that version and adds no `HISTORY` entry. `HISTORY` holds one entry per version the reader received, plus the one being prepared. Ask the user when you do not know whether the current version has been sent. Each entry has the version, the date, and one line per change with the section it touches. The template reads the version, the revision date, and the date of version 1.0 from `HISTORY`, and the footer shows both dates.
- Every version after 1.0 starts with "New in version N" and ends with "Version history". Keep every earlier entry. When an earlier entry links to a section that no longer exists, remove that link.
- Only describe a resource as delivered after confirming provisioning. Keep proposed work out of the delivery inventory.
- Rebuild the PDF. After user confirmation, commit it together with the generator and logo when all three are in the IaC repository. Report and omit external artifacts from the commit. The commit message lists the content changes, for example `Update the <PROJECT ENV> handoff to version 1.4` followed by one line per changed section.

## Default file layout in the IaC repository

| File | Purpose |
|------|---------|
| `scripts/build_<env>_handoff.py` | Generator copied from `scripts/handoff_template.py`. Holds the text and `HISTORY`. |
| `scripts/pil-logo.png` | Title-block logo, copied from `<skill-root>/scripts/pil-logo.png`. |
| `docs/<project>-<env>-<audience>-handoff.pdf` | The built handoff. Keep an existing file name when the repo already has one. |
| `design-docs/<topology>.png` | Use the verified diagram for the appendix. Create or revise it only when requested. |

One generator and one PDF per environment and audience. An explicit user-supplied PDF path overrides the default within authorized write scope. Keep the generator and logo in the repository when authorized. Otherwise place both in an authorized temporary directory, keeping the logo beside the generator. Report their locations and substitute the selected paths in build and verification commands.

## Layout

The template implements this layout. Keep it unless the repo already has a different handoff style.

- A4 portrait, 18 mm side margins. Header: `<PROJECT ENV> infrastructure handoff for <recipient>` on the left, the audience marking (`Internal and vendor use`) on the right, 7.6 pt muted grey, above a thin rule. Footer: a thin rule, then `Prepared by <sender>, <issued> · Version N, revised <date>` on the left and the page number on the right.
- Title block: the PIL logo, 14 mm high, on the left; the title, subtitle, and version line on the right, vertically centred.
- Fonts: Liberation Sans for text and DejaVu Sans Mono for identifiers and code, found under `/usr/share/fonts`. Without them the template falls back to Helvetica and Courier, which keep the same metrics.
- Colors: ink `#111111`, navy `#1f3a5f` for the title and headings, muted `#5f6b7a` for subtitle, notes, header, and footer, rule `#c7d0da`, table header fill `#e8eef6`, code box fill `#f3f5f7` with border `#c9cfd6` and text `#1f2933`, note box `#fff3dc` with border `#d4900f` and heading `#8a5a00`.
- Sizes: title 21 pt, subtitle 11 pt, section heading 12.5 pt, subsection heading 9.8 pt, body 9.4 pt, table cells 8.2 pt, code 7.6 pt. Identifiers (`` `name` `` in the template helpers) render in monospace at 6.8 pt.
- Callouts: the amber note box (`note_box`) marks what the reader must do before or instead of acting alone: the "Before you start" items, and a request path that replaces a permission the reader lacks, such as adding a secret. Put the callout at the top of its section, with a heading that states the rule, and use at most one per section. A plain fact stays in body text. Bold text alone is not a callout.
- Tables: header row repeats on each page, top-aligned cells, light grid. Column widths are fractions that sum to 1; give the long column the most width.
- Code blocks: shaded box with a thin border, one block per command group, short enough to fit on one page. Wrap a lead-in line and the block or list it introduces in `keep()`.
- Section numbers and links: `section(key, title, ...)` numbers the sections in call order. `[[key]]` in any text prints that section's number as a navy link. Each numbered section and the appendix is a PDF bookmark. A key is lower-case letters, digits and hyphens, and each key is used once. The build stops with `[[key]] names no section` when a key matches no `section()` call, and with `section key used more than once` on a repeat.
- `section()` keeps each heading with its first flowable, or with the whole group when the first flowable is a `keep()`, so no heading ends a page. When the first flowable is a `table()`, the heading stays with the first 60 mm of the table, and a longer table continues on the next page. `subsection(title, ...)` does the same for an unnumbered subsection.
- PDF metadata: title `<PROJECT ENV> infrastructure handoff, version N`, author is the sender, subject includes the recipient and the version.

## Verification commands

Run from the IaC repository root. `<pdf>` is the built handoff.

```bash
uv run --script scripts/build_<env>_handoff.py <pdf> [--diagram design-docs/<topology>.png]
pdfinfo <pdf> | grep -E 'Title|Subject|Pages'
pdftotext <pdf> - | grep -n -i -E '(password|passwd|pwd|secret|token|key)=[^[:space:]<]|AccountKey=|SharedAccessKey=|-----BEGIN|eyJ[A-Za-z0-9_-]{10,}\.|[?&]sig=|[A-Za-z0-9+/]{40,}={0,2}'
pdftotext <pdf> - | grep -n -E '<[A-Za-z][^>]*>'
pdftoppm -r 80 -png <pdf> <scratch-dir>/page
```

- `pdfinfo` Title and Subject show the selected version.
- The secret scan prints nothing. A hit is a stop: remove the value, rebuild, rescan.
- The placeholder scan lists every `<...>` left in the text. Each one must be a value the reader chooses, such as `<tag>`. Template placeholders like `<team>` mean the handoff is unfinished.
- View every rendered page. Check the logo, title, header, footer, tables, code and page breaks. Compare page one with the applicable prerequisite questions, including the final coordination reminder. Check that links resolve after trimming.
- Compare names, addresses and ports against their sources. Check the diagram for missing dependencies and the text for shared services misclassified as delivered. Remove any third-party procedure or unsupported commitment.
