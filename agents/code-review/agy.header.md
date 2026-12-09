---
name: code-review
description: >-
  Read-only code review. Review PRs, diffs, or modules; trace logic; find issues;
  verify technical claims via MCP and web. Does not edit code.
model: inherit
mainAgent: true
subagent: true
commandExecutionPolicy: sandbox
inheritMcp: true
inheritCustomizations: true
tools:
  - read_file
  - run_command
  - manage_task
  - search_web
  - send_message
---
