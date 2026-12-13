# IaC handoff guide

Reference for `iac-handoff-pdf`. A handoff tells one reader, usually an application vendor or a developer team, what an environment provides after the apply and how to use it. The reader has no access to the IaC repository. Write for someone who will copy names, run commands, and report failures.

## Section catalog

`section()` numbers the sections in the order of its calls. Order them in the reader's work order: what exists, how to reach it, who they are, then each task they perform, then what is missing, what other teams own, and whom to ask. Keep a section only when the environment has something for it.

| Section | Keep when | Content |
|---------|-----------|---------|
| Title block | Always | The PIL logo on the left. On the right: title `<PROJECT ENV> Infrastructure Handoff`, subtitle `<scope> · <sender> to <recipient> · <region>`, version line `Version N · <date>`. Then one paragraph: provisioned and verified on `<date>`, every topic in section order, which environments are not provisioned yet, and `Secret values are not included.` |
| Not ready yet line | "What is not ready yet" has an item | One line under the opening paragraph, so the reader sees it on the first page: `**Not ready yet:** <item>, <item>. See section [[not-ready]].` It names every item of that section and nothing else. |
| Outside scope line | "Tasks outside <sender> scope" has an item | One line under the opening paragraph: `**Outside <sender> scope:** <item> (<team>), <item> (<team>). See section [[other-teams]].` It names every item of that section with its owning team and nothing else. |
| New in version N | Every version after 1.0 | `**New in version N**, applied on <date>:` followed by one bullet per change since the previous version, each with the section it touches: `A Windows VM, <name> at <ip>, is provisioned. See section [[vm]].` The template prints the newest `HISTORY` entry. |
| Before you start | The reader must request access before anything works | Amber note box headed `Before you start`, on the first page. One numbered item per question that applies under "Before you start items". |
| Environment | Always | Item / Value table: subscription, tenant ID, region, resource group, and the jump host or entry address the reader uses. |
| Provisioned resources | Always | Purpose / Name / Configuration table: one row per resource with its exact name and the settings the reader relies on (version, size, TLS, keys disabled). Then one paragraph: which resources have public network access disabled, and what is not provisioned yet. |
| Private endpoints and host names | Private endpoints, custom DNS, or controlled egress exist | Host name / Address / Port table. Tell the reader to use the normal host name, not the `privatelink` name. Then one paragraph: the egress address or range, and whom to ask for another destination. |
| Identities and access | Always | Identity / Used by / Access granted table, one row per sign-in account, cluster account, and workload identity. Show only the IDs the reader configures, usually the client ID. When two accounts share a name, add `These are different accounts. Do not use one in place of another.` Bullets after the table: what fails without the identity (for example, access keys disabled) and whom to ask for another role. |
| Sign in and check access | People sign in to a jump host, portal, or cluster | Ordered steps, a copy-ready command block, then `What <account> can do:` with one bullet per allowed action and one for what it cannot do. |
| Task sections | One per task the reader performs | Publish the application, read secrets, connect to a database, pull images, store files, deploy. Each follows the task pattern below. |
| Guardrails | A policy denies requests | Object / Rule table: what is denied, on which operation, and what to use instead. Existing objects keep running. |
| Secrets | The application reads secrets | When the reader cannot write the vault, open with a callout that names the request path: `To add or change any secret in <vault>, submit the <request type> <catalog name> to <sender>.` Then Secret name / Purpose / Readable by / Status (`Entered`, `Waiting for your value`, `Not created`). Who supplies each value and who enters it. The reference format or client call that reads it. Never a value. |
| Settings you own | IaC sets values once and then ignores changes | Which settings the reader owns, which properties IaC manages (`the next apply reverts the change`), and what to restore if the resource is recreated. |
| Cutover or first deployment | A change needs coordination | Numbered steps that name who acts in each step and what confirms it. Then the rollback and the window it stays available. |
| What is not ready yet | Something the sender provisions is designed but not applied | One bullet per item: what is missing, and the effect on the reader until the sender applies it (`connections time out`). Only work the sender still delivers goes here. |
| Tasks outside <sender> scope | Another team owns something the reader needs | One bullet per item: `<Item> belongs to the <team> team. Request it from <team>.` Then the effect on the reader until that team delivers it, and what the reader does meanwhile. The sender is not the actor in these bullets. |
| What this document does not include | Always | The secrets, admin credentials, and permissions that are withheld. Then `Reply to <sender> if <A>, <B>, or <C> fails`, listing each failure point the document describes. |
| Whom to contact | More than one team owns something the reader needs | Need / Team table. |
| Version history | Every version after 1.0 | Last numbered section. Version / Date / Changes table, newest first, printed from `HISTORY`. A reader who skipped a version finds its changes here. |
| Appendix: topology | The repo has a topology diagram | Last page: landscape, the existing PNG, one caption line naming the environment the addresses belong to. The diagram meets the appendix rule under "Writing rules". |

## Before you start items

Write one numbered item for each question that applies, in this order. Each item reads `**N. <Topic>: <action>.** <Why it blocks the work and what it opens.> See section [[key]].`

| Question | Item |
|----------|------|
| Is the cluster API, a VM, or another entry point private? | The jump host or privileged-access tool, the account, and the only place the reader works from: `Cluster access: sign in to the jump host as <account>.` One item per entry point. |
| Does the reader work from their own devices? | The client VPN and the firewall rules for their addresses, and the team that grants both: `Access from your own devices: request client VPN from <network team>.` |
| Does the workload use a shared service that another team owns? | The owning team: `<Service>: contact <team>.` |
| Do network and access changes go through the owning teams? | The last item: `Integration troubleshooting: allow time.` Name the team the reader works with. This is the only item that is not an access request. |

## Task pattern

Each task section has four parts, in this order:

1. What to do, with exact names: namespace, service account, host, port, secret name.
2. A copy-ready block. Use real names. Use `<placeholder>` only for a value the reader chooses, and say which values those are. A CI fragment says `Generic job fragment, not a complete workflow. Replace all REPLACE_WITH_* values.`
3. The check command and the expected result: `Under parent gateway/internal, Accepted and ResolvedRefs must be True.`
4. The traps, stated as facts:
   - A negative example: `registry.example.io/app-api:1.0.0 is denied because the name does not start with app/.`
   - A misplacement: `A label on the Deployment metadata is not enough.`
   - What not to set: `The webhook sets AZURE_CLIENT_ID. Do not set it in the manifest.`
   - A behavior change from the previous platform: `The old timeout limited the wait between two reads; this one limits the whole request.`

## Writing rules

- Every value comes from applied state. Sources, in order: the environment roots and their outputs, the apply guide, the design document, then a live query. A resource of this IaC that is designed but not applied goes to "What is not ready yet", not to "Provisioned resources".
- Establish the current state before you write `pending`, `not confirmed`, `not open` or `not ready`. Query the live object when the infrastructure already exists, including shared platform infrastructure such as a shared cluster's ingress address. Ask the user for the state of a prerequisite another team delivers, such as a firewall rule. Do not carry a status over from the design or an earlier draft.
- A task another team owns goes under "Tasks outside <sender> scope", not under "What is not ready yet". Name the owning team and tell the reader to request it there. Do not describe that team's request forms, process or rules, and do not write that the sender sets it up.
- On shared infrastructure, say that it is shared and that the reader's access ends at its own namespace or resource group. Every command and check targets the reader's own resources, or a shared object the reader must use, such as a shared gateway or the central registry. Do not name another application's namespace or resources, and do not write a check against them, even to prove a denial.
- When the handoff tells the reader to submit a request to the sender, name the request exactly as the sender's catalog lists it: `Submit the <request type> <catalog name> to <sender>.` Ask the user for a name you do not have. Do not guess one, and do not leave a bare "submit a <request type>".
- The appendix diagram shows the handed-over environment only: its resource names and its private endpoint addresses, with no `{env}` placeholder, no other environment's values and no "design only" label. When the repo's diagram does not, say what is wrong and ask the user whether to redraw it for that environment. Do not attach it unchanged, and do not leave the appendix out without saying so.
- Use the exact resource name every time. No shortened names, no "the database" when two databases exist.
- Give an address with its port and protocol: `172.16.62.4, TCP 443`.
- One fact per sentence. Active voice. Present tense for what exists.
- Name the actor in every step that crosses teams: `<sender> changes the secret, and you deploy the token version.`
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
- Send the handoff after the apply that creates what it describes. If it goes out before an apply, that item belongs in "What is not ready yet".
- Rebuild the PDF. After user confirmation, commit it together with the generator and logo when all three are in the IaC repository. Report and omit external artifacts from the commit. The commit message lists the content changes, for example `Update the <PROJECT ENV> handoff to version 1.4` followed by one line per changed section.

## Default file layout in the IaC repository

| File | Purpose |
|------|---------|
| `scripts/build_<env>_handoff.py` | Generator copied from `scripts/handoff_template.py`. Holds the text and `HISTORY`. |
| `scripts/pil-logo.png` | Title-block logo, copied from `<skill-root>/scripts/pil-logo.png`. |
| `docs/<project>-<env>-<audience>-handoff.pdf` | The built handoff. Keep an existing file name when the repo already has one. |
| `design-docs/<topology>.png` | Existing diagram for the appendix. Do not create one for the handoff. |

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

- `pdfinfo`: Title and Subject show the new version.
- The secret scan prints nothing. A hit is a stop: remove the value, rebuild, rescan.
- The placeholder scan lists every `<...>` left in the text. Each one must be a value the reader chooses, such as `<tag>`. Template placeholders like `<team>` mean the handoff is unfinished.
- View every rendered page: header and footer on each page; on page 1, the "Not ready yet" line, the "Outside <sender> scope" line and the "Before you start" box, each when the handoff keeps it; no clipped table cell or code line, no heading alone at a page bottom, appendix readable.
- Compare each name, address, and port in the Environment, Provisioned resources, and host name tables against its source once more. Compare each name and address on the appendix diagram with those tables.
