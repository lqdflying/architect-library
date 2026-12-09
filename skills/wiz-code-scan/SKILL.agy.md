---
name: wiz-code-scan
description: Pull Wiz IaC code-scan findings and remediation for a repository through the Wiz MCP server (`wiz`). Use whenever the user mentions code scan, code scanning, iac code scan, IaC scan, IaC code scanning, Wiz code scan, Wiz findings, Cloud Configuration Findings, IaC findings, or a Wiz remediation plan. Done when the unresolved and ignored counts by severity are compared with the Wiz page or the repository analytics, every unresolved finding of medium severity or above is placed in one of four fix levels, every ignored one is listed with its ignore rule, and every recommended change was checked against the cited file.
---

# Wiz code scan

The Cloud Configuration Findings page, filtered by code repository, is the IaC finding set. Deployed cloud configuration findings are a different query. This skill reads Wiz and the repository. It does not edit files or change Wiz state unless the user asks.

## Before calling

1. Look up the Wiz server name in `<mcp_servers>` (typically `wiz`, or `<plugin>_wiz` from a plugin). By default Antigravity lazy-loads `discover` and `execute`: read `<appDataDir>/mcp/<server>/discover.json` and `execute.json` (`~/.gemini/antigravity-cli/mcp/<server>/` in CLI, `~/.gemini/antigravity/mcp/<server>/` in App/IDE), then invoke via `call_mcp_tool` with `ServerName: "<server>"`, `ToolName: "discover"` or `"execute"`, and `Arguments`. If listed under `Eager`, call `mcp_<server>_discover` and `mcp_<server>_execute` directly. When the server is missing or returns an authentication error, ask the user to run `/mcp` (CLI) or open **Customizations > Installed > MCP Servers** (App) and authenticate the `wiz` server.
2. Call `discover` with `domain` `cspm` before the first `execute` in the session, and again when a call fails validation. When Antigravity saves a large `discover` or `execute` response to a file path, inspect only the schemas or fields of the tools you will call instead of printing the whole payload.

Template, for a JSON `discover` result saved to a file: replace `<saved-file>` with the saved path and list the tool names you need.

```bash
python3 -I -c 'import sys,json; raw=json.load(open(sys.argv[1])); d=raw[0] if isinstance(raw,list) else raw; [print(json.dumps(t,indent=1)) for t in d["tools"] if t["name"] in sys.argv[2:]]' <saved-file> list_code_repositories list_iac_findings_grouped list_iac_findings get_iac_finding list_ignore_rules
```

`execute` takes `tool_name` and `parameters`.

## Match the code-scan page

`list_iac_findings` is the code scan. `list_cloud_configurations_findings` is the deployed-resource scan.

1. Resolve the repository with `list_code_repositories` and `search` set to the repo name. `search` is free text, so use only the node whose `name` is exactly `<owner>/<repo>` or whose `url` is the repository URL. When no node or more than one node matches exactly, list the returned names and ask which repository to scan. Pass the matched `id` as a one-item array in `repository_id` on every later call. The schema calls it an external ID; the returned `id` is the value that works.
2. Count with `list_iac_findings_grouped`, `group_by` `["STATUS", "SEVERITY"]`, and `repository_id`. Leave `status`, `cloud_platform` and `iac_platform` unset on this call, and set `first` to at least the number of groups. The call returns one group for each status and severity that has findings. Each group's count is `analytics.totalFindingCount`. The page names the statuses differently: Unresolved on the page is `OPEN` in the API, and Ignored is `REJECTED`.
3. Compare those counts with the page the user is looking at. The severity bars are the finding counts for the page's Status filter: Unresolved matches the `OPEN` groups, and Ignored matches the `REJECTED` groups. Report a group with any other status under its own name. The donut center is not the total, so do not compare against it. Without the page, compare the `OPEN` groups with `analytics.cicdScanFindingAnalytics` on the repository: its critical, high, medium and low counts hold unresolved findings only. Compare per severity, because its `totalCount` can exceed the sum of the severity groups.
4. A `cloud_platform` filter drops findings whose cloud platform is null. Those findings still appear on the page. Add `cloud_platform` only after the unfiltered count matches, and say what the filter removed.
5. Group each status separately, with `status` set, by `RULE` and by `RESOURCE_TYPE`. `order_by_field` `RESOURCE_COUNT` surfaces the largest groups. The page orders rules by severity, so a medium rule with a small count appears above a low rule with a large count. For each status, the `totalFindingCount` values across all `RULE` groups add up to that status's severity total.
6. For each `REJECTED` finding of medium severity or above, look for its ignore rule. Call `list_ignore_rules` with `finding_type` `["CLOUD_CONFIGURATION"]`, `targets` `["CODE"]`, `action` `["IGNORE"]`, and `enabled` true, and raise `first` (default 15) until the `nodes` count equals `totalCount`. Cite a rule only when the finding's rule id equals an `id` in `cloudConfigurationRules`, its `expiredAt` is null or in the future, and its `conditions` match this repository. A rule matches every repository when `conditions` is missing, or when `buildResource` is null or `buildResource.repository` is null and every other field under `conditions.resource` is null. `buildResource` can be an object, such as `{"repository": null}`. A rule whose `buildResource.repository` names repositories matches only those. Read `name`, `createdAt`, `findingIgnoreReason`, and `expiredAt`. When no rule matches, report the finding as ignored without an ignore rule, and do not invent a rule name: `get_iac_finding` does not return who ignored a finding or why.

`list_iac_findings_grouped` uses `first`, requires `group_by`, and returns 10 groups by default. A grouped call is complete only when its `nodes` count equals `totalCount`, the number of groups, so set `first` to at least that number. `list_iac_findings` uses `limit`, rejects `first`, and has no page cursor. Keep `limit` at the default 20, because larger values can return an `INTERNAL` error. A list call is complete only when its `nodes` count equals `totalCount`. Otherwise split the query by `severity`, `rule_id`, or `file_path`, combining those filters, until every call is complete. If a split call still returns fewer nodes than `totalCount`, report that list as truncated and give its `totalCount`.

Default the list to `status` `["OPEN"]` unless the user asks for another status. IaC severities are `INFORMATIONAL`, `LOW`, `MEDIUM`, `HIGH`, and `CRITICAL`.

## Remediation

1. List with `has_code_remediation` true. These are the one-click edits. The list returns only the file path.
2. Call `get_iac_finding` with each of those ids. Read `fileRemediation` (`before`, `after`, `startLine`, `remediationType`), `expectedContent`, `foundContent`, `matchContent`, and `remediationInstructions`.
3. For a written plan, call `get_iac_finding` once per rule. The finding's `remediationInstructions` is a generic Terraform example and can name a different resource type from the finding, such as an `azurerm_linux_virtual_machine` snippet on a Windows VM finding. Take the attribute from it and apply it to the cited resource. `rule.remediationInstructions` is the Azure CLI text and is sometimes empty.
4. Use `list_cloud_configuration_rules` with the rule `id` list, and `first` at least the list length (default 15), when you need CLI text for many rules or the exact check. The payload includes `opaPolicy` (the deployed check), `iacMatchers[].regoCode` (the IaC check for each resource type; the matcher `type` is the IaC platform), and a long `securitySubCategories` list. Extract `name`, `remediationInstructions`, and the `regoCode` lines you need. Do not paste the raw response into the answer.

   Template, for a result saved to a file: replace `<saved-file>` with the saved path. The last argument is the IaC platform of the matchers to print.

   ```bash
   python3 -I -c 'import sys,json; r=json.load(open(sys.argv[1]))["cloudConfigurationRules"]["nodes"]; [print(n["shortId"], n["name"], n["remediationInstructions"], *[m["regoCode"] for m in n["iacMatchers"] or [] if m["type"]==sys.argv[2]], sep="\n") for n in r]' <saved-file> TERRAFORM
   ```

5. `has_remediation_instructions` true means written guidance exists. It does not mean a code patch exists. `hasTriggerableRemediationFindingCount` on a group is the one-click count.

## Advice

Read the cited file at `startLine` and the repository's design notes before recommending a change.

- A one-click edit can contradict a recorded choice. Name that choice and leave the code as recorded.
- Wiz text that says the setting is create-time, or that the resource must be recreated, means a replacement only after the provider docs for the pinned version confirm it, because Wiz rule text can be outdated. Say which it is.
- A patch that sets one attribute can leave the rule failing when `expectedContent` also requires a second attribute. The rule's `regoCode` shows which attributes the check reads.
- Findings are from the scanned branch in `branch.name` on `get_iac_finding`, usually `main`. Check that branch before describing the local working tree as the scanned code.
- `list_cloud_configurations_findings` with `iac_findings_is_set` true is a deployed finding linked back to code. An empty result does not mean the code scan is empty.

## Report

Report findings of `MEDIUM` severity and above. Leave `LOW` and `INFORMATIONAL` findings out unless the user asks, and give their count in one clause.

Lead with one sentence: how many unresolved findings can be fixed (Levels 1 and 2) and how many stay. Then give the repository, the counts by severity as unresolved plus ignored, and whether they match the page.

Scope the report by repository and commit, not by environment: Wiz scans the code on the branch whether or not it is applied. Wiz returns the scan time (`cicdScan.timestamp` from `list_code_repositories`), not the commit. The scanned commit is the head of the branch at that time: `git log origin/<branch> --first-parent -1 --until=<timestamp>`. When the branch moved after the scan, also name the current head that the cited lines refer to, say which code arrived after the scan, and confirm with `git diff <scanned-commit> <head> -- <cited files>` that no later change touches a setting a finding checks. Mention an environment only in the Level 3 and Level 4 Affected environment cells and for a runtime effect of a fix, such as replacing a cluster that several environments share.

Name the sender and the recipient: the team that owns the repository and the team that requires the scan, such as a security or compliance office.

Place each unresolved finding in exactly one level. Report by Wiz rule: one row per Wiz rule per level, named with `rule.name` exactly as Wiz returns it, so the reader can find the rule in Wiz, for example to set an exclusion. When a rule's findings fall in different levels, the same `rule.name` has one row in each of those levels: 3 findings split 2 and 1 give a Level 1 row with 2 and a Level 3 row with 1. Do not merge different rules under a label of your own. The row's count is the number of that rule's findings in that level. The Findings cell holds only the count. Put a note such as one-click, or the resources the findings are on, in the reason, not in the name or the count. Take the names and each rule's total from `list_iac_findings_grouped` with `group_by` `["RULE"]`, `repository_id`, `status` `["OPEN"]`, `severity` `["MEDIUM", "HIGH", "CRITICAL"]` and `first` at least the number of groups: each node carries `rule.name` and `analytics.totalFindingCount`, and a rule's counts across the four levels add up to that total. The File cell lists `path:line` for every finding in the row: `filePath` is on each `list_iac_findings` node, and `startLine` is on `get_iac_finding`.

1. **Level 1: in-place update, low risk.** The pinned provider updates the resource in place, and the contract and design do not contradict the change. A rewrite that only lets Wiz read existing code, such as replacing a `dynamic` block, belongs here. When a change needs a prerequisite outside the repository, such as a subscription feature, name it and count those findings separately.
2. **Level 2: forces a new resource, but recommended.** The fix replaces an applied resource, and the risk it removes justifies the replacement. Name what the replacement disrupts and any in-place path the platform offers outside the pinned provider.
3. **Level 3: not necessary.** The environment or the recorded design does not need the change, such as high availability in nonprod, or the service it configures is unused. Mark each row `Forces new` or `In place`. Name the affected environments as a plain list, such as `DEV, TST`: only those whose code lacks the setting. Leave out an environment that already has the setting, and say so in the reason.
4. **Level 4: not possible or not supported.** The contract forbids the change, the platform does not support it, two rules conflict, or the rule checks an attribute the pinned provider renamed or removed. Mark each row `Forces new` or `In place`, and name the affected environments, as in Level 3.

Write each reason for the team that receives the report. State the protection already in place, or what the change replaces, breaks or costs. A contract or standard that the sending team wrote is not a reason by itself: give the fact behind its rule. A change that is possible but adds little to protection already in place is Level 3, not Level 4.

List ignored findings (`REJECTED`) in their own group after Level 4, titled Ignored in Wiz, one row per Wiz rule. They count in the total and sit in no fix level. The row names the ignore rule with its creation date, ignore reason and expiry date, then says why the finding is ignored. When no ignore rule matches, the Ignore rule cell says the finding is ignored without an ignore rule.

Use one table per level:

- Levels 1 and 2: `| Wiz rule name | Findings | File | Change |`, with `path:line` in File.
- Level 3: `| Wiz rule name | Findings | Affected environment | Change type | Why it is not needed |`.
- Level 4: `| Wiz rule name | Findings | Affected environment | Change type | Reason |`.
- Ignored in Wiz: `| Wiz rule name | Findings | Ignore rule | Reason |`.

End with a summary table of the finding count per level, with a row for the ignored findings and a total row. Below it, give the findings fixed and left if Levels 1 and 2 are done, the same for Level 1 only, and how many Level 3 `In place` findings are harmless and would only lower the Wiz count. Then name the next step. Do not paste every CLI block.

## PDF report

Build a PDF only when the user asks for one. It goes to the team that requires the scan, so it states the findings and their fix levels and carries no apply steps: how and when to apply is the repository owner's decision. `scripts/report_template.py` in this skill holds the layout and the report sections, and `scripts/pil-logo.png` is its title-block logo. `<skill-root>` below is the folder that holds this file.

1. Copy `<skill-root>/scripts/report_template.py` to `scripts/build_wiz_code_scan_report.py` and `<skill-root>/scripts/pil-logo.png` to `scripts/pil-logo.png` in the repository, or edit the generator the repository already has. Before editing an existing generator, compare its code with the template. When it lacks the level lists or the add-up check, move its text onto the template first, so that no count is typed by hand. The only expected difference is the example path in the `out` help text.

   Template: replace `<skill-root>` with the folder that holds this file.

   ```bash
   diff <(sed -n '/^VERSION, REVISED/,$p' <skill-root>/scripts/report_template.py) <(sed -n '/^VERSION, REVISED/,$p' scripts/build_wiz_code_scan_report.py)
   ```

2. Replace every `<placeholder>` and fill the four level lists and `IGNORED` with one row per Wiz rule per list. A list with no finding is `[]`. Every row starts with the exact rule name and the count of that rule's findings in that level. Levels 1 and 2 then take the file and the change, Level 3 the affected environment, the change type, the reason and the harmless in-place flag, Level 4 the affected environment, the change type and the reason, and `IGNORED` the ignore rule and the reason. The build titles a numbered subsection with each rule name (2.1, 2.2), computes the summary, and stops when a row has the wrong number of values or the levels do not add up to the critical, high and medium counts in `SEVERITY`, which holds the unresolved counts, or `IGNORED` does not add up to the same counts in `IGNORED_SEVERITY`.
3. Build into `docs/` with `uv run --script scripts/build_wiz_code_scan_report.py docs/<project>-wiz-code-scan-report.pdf`. The script pins `reportlab==4.5.1` as inline metadata, so `uv` installs it in an isolated environment.
4. Check the PDF with Poppler. Template: replace `<pdf>` with the PDF path and `<scratch-dir>` with a temporary folder.

   ```bash
   pdfinfo <pdf> | grep -E 'Title|Subject|Pages'
   pdftotext <pdf> - | grep -n -i -E '(password|passwd|pwd|secret|token|key)=[^[:space:]<]|AccountKey=|SharedAccessKey=|-----BEGIN|eyJ[A-Za-z0-9_-]{10,}\.|[?&]sig=|[A-Za-z0-9+/]{40,}={0,2}'
   pdftotext <pdf> - | grep -n -E '<[A-Za-z][^>]*>'
   pdftoppm -r 80 -png <pdf> <scratch-dir>/page
   ```

   The title and subject show the version. The secret scan and the placeholder scan print nothing. View every page image: header, footer, title block and tables, with no heading alone at the bottom of a page.
5. To issue a new version, change the text, add an entry at the top of `HISTORY`, and rebuild. A rescan changes more than the counts: reread every row and sentence against the new scan, the code at the scanned commit and the design, and correct what no longer holds. Never edit the PDF directly.
