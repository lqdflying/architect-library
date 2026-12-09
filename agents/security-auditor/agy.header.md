---
name: security-auditor
description: >-
  Read-only security review. Threat modeling, vulnerability detection, OWASP and LLM
  security checks, CVE verification via MCP and web. Does not edit code.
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
