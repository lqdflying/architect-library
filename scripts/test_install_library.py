#!/usr/bin/env python3
"""Installer integration tests; all writes stay in temporary fixture directories.

Run: python3 -m unittest discover -s scripts -p 'test_install_library.py'
Python 3.11+ is needed here for independent TOML parsing, not for installation.
"""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib
import unittest


ROOT = Path(__file__).resolve().parent.parent
BEGIN = b"<!-- BEGIN architect-library -->"
END = b"<!-- END architect-library -->"


def snapshot(directory):
    return {str(path.relative_to(directory)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in directory.rglob("*") if path.is_file()}


class InstallLibraryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="architect-install-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.repo = self.root / "source"
        for name in ("scripts", "skills", "agents", "user-rules"):
            shutil.copytree(ROOT / name, self.repo / name,
                            ignore=shutil.ignore_patterns(".venv", "__pycache__", "vendor", "node_modules", ".npm-bootstrap"))
        self.home = self.root / "home"
        self.project = self.root / "project with spaces"
        self.home.mkdir()
        self.project.mkdir()
        self.env = os.environ.copy()
        for key in ("CODEX_HOME", "NODE_BIN", "NODE_PATH", "NPM_CONFIG_PREFIX",
                    "ARCHITECT_ENV_FILE", "XDG_CONFIG_HOME", "ARCHITECT_NPM_BOOTSTRAP"):
            self.env.pop(key, None)
        self.env["HOME"] = str(self.home)

    def install(self, *args, success=True, cwd=None):
        result = subprocess.run(["bash", str(self.repo / "scripts/install_library.sh"), *args],
                                cwd=cwd or self.project, env=self.env, text=True, capture_output=True)
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("VERIFY: OK", result.stdout)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def instructions(self):
        return Path(self.env.get("CODEX_HOME", self.home / ".codex")) / "AGENTS.md"

    def assert_skills(self, directory, editor):
        for source in (self.repo / "skills").iterdir():
            if not source.is_dir():
                continue
            if editor == "claude" and source.name in ("mcp-tool-rules", "context7-docs"):
                self.assertFalse((directory / source.name).exists())
                continue
            shared = source / "SKILL.md"
            variant = source / f"SKILL.{editor}.md"
            if not shared.exists() and not variant.exists():
                continue
            installed = directory / source.name
            expected = variant if variant.exists() else shared
            self.assertEqual((installed / "SKILL.md").read_bytes(), expected.read_bytes())
            self.assertEqual(list(installed.glob("SKILL.*.md")), [])
        for relative in ("_shared/office-tools/office_tools.py", "word-document/references/docx-guide.md",
                         "notion-mcp-ops/references/formatting.md"):
            self.assertEqual((directory / relative).read_bytes(), (self.repo / "skills" / relative).read_bytes())

    def test_codex_global_preserves_personal_content_and_other_editors(self):
        for editor in ("cursor", "copilot", "claude"):
            marker = self.home / f".{editor}/skills/handoff/personal.md"
            marker.parent.mkdir(parents=True)
            marker.write_text("legacy content owned by another editor")
        personal_skill = self.home / ".agents/skills/personal/SKILL.md"
        personal_skill.parent.mkdir(parents=True)
        personal_skill.write_text("personal skill")
        personal_agent = self.home / ".codex/agents/personal.toml"
        personal_agent.parent.mkdir(parents=True)
        personal_agent.write_text('name = "personal"\n')
        before = snapshot(self.home)
        self.instructions().write_bytes(b"# Personal\r\nKeep this text verbatim.")
        self.instructions().chmod(0o600)
        self.install("all", "codex")
        after = snapshot(self.home)
        for path, digest in before.items():
            self.assertEqual(after[path], digest)
        self.assert_skills(self.home / ".agents/skills", "codex")
        self.assertTrue(self.instructions().read_bytes().startswith(b"# Personal\r\nKeep this text verbatim."))
        self.assertEqual(self.instructions().stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.instructions().read_bytes().count(BEGIN), 1)
        self.assertIn(b"~/.agents/skills/review-handoff/SKILL.md", self.instructions().read_bytes())
        self.assertNotIn(b"alwaysApply:", self.instructions().read_bytes())
        for name in ("code-review", "security-auditor"):
            agent = tomllib.loads((self.home / f".codex/agents/{name}.toml").read_text())
            self.assertEqual(agent["name"], name)
            self.assertEqual(agent["sandbox_mode"], "read-only")
            self.assertNotIn("model", agent)
            self.assertIn((self.repo / f"agents/{name}/INSTRUCTIONS.md").read_text(), agent["developer_instructions"])
        stable = snapshot(self.home)
        self.install("all", "codex")
        self.assertEqual(snapshot(self.home), stable)

    def test_codex_preserves_shared_skills_with_legacy_names(self):
        names = ("docx", "pptx", "xlsx", "pdf", "terraform-apply-fix-review",
                 "terraform-commit-review", "terraform-apply-assistance",
                 "mcp-tool-rules-copilot", "handoff")
        cases = ((("all", "codex"), self.home),
                 (("skills", "codex", "project"), self.project),
                 (("all", "all"), self.home))
        for args, base in cases:
            with self.subTest(args=args):
                originals = {}
                for name in names:
                    path = base / ".agents/skills" / name / "SKILL.md"
                    path.parent.mkdir(parents=True, exist_ok=True)
                    originals[path] = f"personal {name} skill\r\n".encode()
                    path.write_bytes(originals[path])
                legacy_dirs = []
                if args == ("all", "all"):
                    for editor in ("cursor", "copilot", "claude"):
                        for name in names:
                            directory = self.home / f".{editor}/skills" / name
                            directory.mkdir(parents=True, exist_ok=True)
                            (directory / "SKILL.md").write_text("legacy library skill")
                            legacy_dirs.append(directory)
                self.install(*args)
                for path, content in originals.items():
                    self.assertTrue(path.is_file(), str(path))
                    self.assertEqual(path.read_bytes(), content)
                for directory in legacy_dirs:
                    self.assertFalse(directory.exists(), str(directory))

    def test_codex_partial_installs_and_custom_home(self):
        self.env["CODEX_HOME"] = str(self.root / "custom codex profile")
        self.install("skills", "codex")
        self.assertFalse(self.instructions().exists())
        self.assertFalse(self.instructions().parent.exists())
        self.install("agents", "codex")
        self.assertFalse(self.instructions().exists())
        self.assertTrue((self.instructions().parent / "agents/code-review.toml").exists())
        self.install("rules", "codex")
        self.assertTrue(self.instructions().exists())
        self.assertFalse((self.home / ".codex").exists())

    def test_managed_block_update_preserves_prefix_and_suffix(self):
        self.instructions().parent.mkdir()
        prefix, suffix = b"personal prefix\r\n\r\n", b"\r\npersonal suffix\r\n"
        self.instructions().write_bytes(prefix + BEGIN + b"\nold rules\n" + END + suffix)
        self.install("all", "codex")
        content = self.instructions().read_bytes()
        self.assertTrue(content.startswith(prefix + BEGIN))
        self.assertTrue(content.endswith(END + suffix))
        self.assertNotIn(b"old rules", content)

    def test_rules_only_missing_skill_changes_nothing(self):
        self.instructions().parent.mkdir()
        self.instructions().write_text("personal")
        before = snapshot(self.home)
        result = self.install("rules", "codex", success=False)
        self.assertIn("Missing review-handoff", result.stderr)
        self.assertEqual(snapshot(self.home), before)

    def test_conflicting_override_blocks_all_editors_before_writes(self):
        self.instructions().parent.mkdir()
        self.instructions().with_name("AGENTS.override.md").write_text("personal override")
        before = snapshot(self.home)
        result = self.install("all", "all", success=False)
        self.assertIn("hides AGENTS.md", result.stderr)
        self.assertEqual(snapshot(self.home), before)

    def test_empty_override_does_not_block(self):
        self.instructions().parent.mkdir()
        self.instructions().with_name("AGENTS.override.md").write_text("\n")
        self.install("all", "codex")

    def test_malformed_managed_markers_change_nothing(self):
        self.instructions().parent.mkdir()
        for content in (BEGIN, END, END + b"\n" + BEGIN,
                        BEGIN + b"\n" + BEGIN + b"\n" + END,
                        b"prefix " + BEGIN + b"\n" + END):
            with self.subTest(content=content):
                self.instructions().write_bytes(content)
                before = snapshot(self.home)
                result = self.install("all", "codex", success=False)
                self.assertIn("Malformed", result.stderr)
                self.assertEqual(snapshot(self.home), before)

    def test_instruction_symlink_is_rejected_before_writes(self):
        self.instructions().parent.mkdir()
        target = self.root / "personal.md"
        target.write_text("personal")
        self.instructions().symlink_to(target)
        self.install("all", "codex", success=False)
        self.assertEqual(target.read_text(), "personal")
        self.assertFalse((self.home / ".agents").exists())

    def test_codex_project_does_not_touch_home_or_project_instructions(self):
        (self.project / "AGENTS.md").write_text("project policy")
        (self.project / "AGENTS.override.md").write_text("project override")
        before = snapshot(self.home)
        for what in ("all", "skills", "agents", "rules"):
            self.install(what, "codex", "project")
        self.assertEqual(snapshot(self.home), before)
        self.assertEqual((self.project / "AGENTS.md").read_text(), "project policy")
        self.assertEqual((self.project / "AGENTS.override.md").read_text(), "project override")
        self.assert_skills(self.project / ".agents/skills", "codex")
        self.assertTrue((self.project / ".codex/agents/code-review.toml").exists())

    def test_generation_drift_and_missing_variant_fail_before_writes(self):
        fragment = self.repo / "user-rules/codex/edit-scope.md"
        original = fragment.read_bytes()
        fragment.write_text("stale instructions")
        result = self.install("all", "codex", success=False)
        self.assertIn("Stale Codex fragment", result.stdout + result.stderr)
        self.assertEqual(snapshot(self.home), {})
        fragment.write_bytes(original)
        (self.repo / "skills/mcp-tool-rules/SKILL.codex.md").unlink()
        result = self.install("all", "codex", success=False)
        self.assertIn("Missing codex skill", result.stderr)
        self.assertEqual(snapshot(self.home), {})

    def test_each_legacy_editor_is_isolated_and_both_excludes_codex_and_agy(self):
        for editor in ("cursor", "copilot", "claude"):
            self.install("all", editor)
            self.assert_skills(self.home / f".{editor}/skills", editor)
            self.assertFalse((self.home / ".agents").exists())
            self.assertFalse((self.home / ".gemini").exists())
        self.install("all", "both")
        self.assertFalse((self.home / ".codex").exists())
        self.assertFalse((self.home / ".gemini").exists())
        self.install("all", "all")
        self.assertTrue(self.instructions().exists())
        self.assert_skills(self.home / ".agents/skills", "codex")
        self.assert_skills(self.home / ".gemini/config/skills", "agy")
        self.assertTrue((self.home / ".gemini/config/agents/code-review.md").exists())
        self.assertTrue((self.home / ".gemini/config/rules/response-style.md").exists())
        # Cursor, Copilot, and Antigravity also load ~/.agents/skills; the Codex variants must say they are Codex only.
        for name in ("mcp-tool-rules", "context7-docs", "notion-mcp-ops", "wiz-code-scan"):
            frontmatter, body = (self.home / f".agents/skills/{name}/SKILL.md").read_text().split("\n---\n", 1)
            self.assertIn("Codex only.", frontmatter)
            self.assertIn("**Codex only.**", body)
            self.assertNotIn("Codex only", (self.home / f".cursor/skills/{name}/SKILL.md").read_text())
            self.assertNotIn("Codex only", (self.home / f".gemini/config/skills/{name}/SKILL.md").read_text())

    def test_cursor_reviews_use_the_skill_installed_in_the_same_scope(self):
        skill = ".cursor/skills/review-handoff/SKILL.md"
        for scope, root, prefix in (("project", self.project, ""), ("global", self.home, "~/")):
            self.install("all", "cursor", scope)
            self.assertTrue((root / skill).is_file())
            for path in ("rules/review-handoff-reconciliation.mdc", "agents/code-review.md",
                         "agents/security-auditor.md"):
                with self.subTest(scope=scope, path=path):
                    instructions = (root / ".cursor" / path).read_text()
                    self.assertIn(f"`{prefix}{skill}`", instructions)
                    if scope == "project":
                        self.assertNotIn(f"~/{skill}", instructions)

    def test_cursor_project_partial_installs_require_the_local_handoff_skill(self):
        skill = Path(".cursor/skills/review-handoff")
        targets = (("agents", ".cursor/agents/code-review.md"),
                   ("rules", ".cursor/rules/review-handoff-reconciliation.mdc"))
        for state in ("empty", "global only", "missing purge script"):
            if state == "global only":
                shutil.copytree(self.repo / "skills/review-handoff", self.home / skill)
            for what, path in targets:
                with self.subTest(state=state, what=what):
                    project = self.project / state / what
                    project.mkdir(parents=True)
                    if state != "empty":
                        (project / path).parent.mkdir(parents=True)
                        (project / path).write_text("existing instructions")
                    missing = "SKILL.md"
                    if state == "missing purge script":
                        (project / skill).mkdir(parents=True)
                        shutil.copyfile(self.repo / "skills/review-handoff/SKILL.md", project / skill / "SKILL.md")
                        missing = "scripts/purge_handoff.py"
                    before = snapshot(project)
                    result = self.install(what, "cursor", "project", success=False, cwd=project)
                    self.assertEqual(snapshot(project), before)
                    self.assertIn(str(skill / missing), result.stderr)
                    self.assertIn("skills cursor project", result.stderr)

        self.install("skills", "cursor", "project")
        for what, path in targets:
            self.install(what, "cursor", "project")
            self.assertIn(f"`{skill}/SKILL.md`", (self.project / path).read_text())

    def test_project_scope_preserves_global_legacy_files(self):
        for editor in ("cursor", "copilot", "claude"):
            legacy = self.home / f".{editor}/skills/handoff/SKILL.md"
            legacy.parent.mkdir(parents=True)
            legacy.write_text("global legacy skill")
        agy_legacy = self.home / ".gemini/config/skills/handoff/SKILL.md"
        agy_legacy.parent.mkdir(parents=True)
        agy_legacy.write_text("global legacy skill")
        before = snapshot(self.home)
        self.install("all", "all", "project")
        self.assertEqual(snapshot(self.home), before)
        self.assertTrue((self.project / ".cursor/rules/response-style.mdc").exists())
        self.assertFalse((self.project / ".github/copilot-instructions.md").exists())
        self.assertFalse((self.project / ".claude/rules").exists())
        self.assertFalse((self.project / ".claude/settings.json").exists())
        self.assertFalse((self.project / "AGENTS.md").exists())
        self.assertFalse((self.project / ".agents/rules").exists())
        self.assertTrue((self.project / ".agents/agents/code-review.md").exists())

    def test_claude_rules_install_and_keep_personal_files(self):
        personal = {self.home / ".claude/CLAUDE.md": "personal instructions",
                    self.home / ".claude/rules/personal.md": "personal rule"}
        for path, text in personal.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        settings = self.home / ".claude/settings.json"
        settings.write_text(json.dumps({"theme": "light", "model": "sonnet",
                                        "env": {"PERSONAL": "1",
                                                "CLAUDE_CODE_SUBAGENT_MODEL": "claude-opus-5-5",
                                                "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "0"}}))
        self.install("all", "claude")
        for source in [*(self.repo / "user-rules/claude").iterdir(),
                       self.repo / "user-rules/claude-only/subagent-delegation.md"]:
            installed = (self.home / ".claude/rules" / source.name).read_bytes()
            self.assertEqual(installed, source.read_bytes())
            self.assertNotIn(b"alwaysApply", installed)
        self.assertIn(b"~/.claude/skills/review-handoff/SKILL.md",
                      (self.home / ".claude/rules/review-handoff.md").read_bytes())
        for path, text in personal.items():
            self.assertEqual(path.read_text(), text)
        managed = json.loads((self.repo / "user-rules/claude-only/settings.json").read_text())
        installed = json.loads(settings.read_text())
        self.assertEqual(installed,
                         {"theme": "light", "model": "sonnet",
                          "env": {"PERSONAL": "1", **managed["env"]}})
        self.assertNotIn("model", managed)
        self.assertEqual(installed["env"]["CLAUDE_CODE_SUBAGENT_MODEL"], "inherit")
        self.assertEqual(installed["env"]["CLAUDE_CODE_SUBAGENT_MODEL_FORCE"], "1")
        stable = snapshot(self.home)
        self.install("all", "claude")
        self.assertEqual(snapshot(self.home), stable)

    def test_claude_invalid_settings_change_nothing(self):
        settings = self.home / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_text("{ not json")
        before = snapshot(self.home)
        result = self.install("all", "claude", success=False)
        self.assertIn("Invalid JSON", result.stderr)
        self.assertEqual(snapshot(self.home), before)

    def test_claude_old_cli_changes_nothing(self):
        claude = self.root / "bin/claude"
        claude.parent.mkdir()
        self.env["PATH"] = f"{claude.parent}{os.pathsep}{self.env['PATH']}"
        claude.write_text("#!/bin/sh\necho '2.1.314 (Claude Code)'\n")
        claude.chmod(0o755)
        # The version check must not depend on a sort that supports -V.
        sort = self.root / "bin/sort"
        sort.write_text("#!/bin/sh\nexit 2\n")
        sort.chmod(0o755)
        result = self.install("all", "claude", success=False)
        self.assertIn("older than v2.1.315", result.stderr)
        self.assertEqual(snapshot(self.home), {})
        claude.write_text("#!/bin/sh\necho '2.1.315 (Claude Code)'\n")
        self.install("all", "claude")

    def test_claude_rules_only_missing_skill_changes_nothing(self):
        result = self.install("rules", "claude", success=False)
        self.assertIn("Missing review-handoff", result.stderr)
        self.assertEqual(snapshot(self.home), {})

    def test_maintainer_project_scope_preserves_rules(self):
        rules = self.repo / ".cursor/rules/response-style.mdc"
        rules.parent.mkdir(parents=True)
        rules.write_text("maintainer policy")
        self.install("rules", "cursor", "project", cwd=self.repo)
        self.assertEqual(rules.read_text(), "maintainer policy")
        self.install("all", "cursor", "project", cwd=self.repo)
        self.assertEqual(rules.read_text(), "maintainer policy")

    def test_agy_global_install_preserves_personal_files_and_cleans_legacy(self):
        other = self.home / ".cursor/skills/handoff/personal.md"
        other.parent.mkdir(parents=True)
        other.write_text("owned by cursor")
        personal = {
            self.home / ".gemini/AGENTS.md": "personal root instructions",
            self.home / ".gemini/config/AGENTS.md": "personal config instructions",
            self.home / ".gemini/config/skills/personal/SKILL.md": "personal skill",
            self.home / ".gemini/config/agents/personal.md": "personal agent",
            self.home / ".gemini/config/rules/personal.md": "---\ntrigger: always_on\n---\n\npersonal rule\n",
        }
        for path, text in personal.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        legacy_skill = self.home / ".gemini/config/skills/newagentlink/SKILL.md"
        legacy_skill.parent.mkdir(parents=True, exist_ok=True)
        legacy_skill.write_text("retired skill")
        legacy_handoff = self.home / ".gemini/config/skills/handoff/SKILL.md"
        legacy_handoff.parent.mkdir(parents=True, exist_ok=True)
        legacy_handoff.write_text("retired handoff")
        legacy_rule = self.home / ".gemini/config/rules/review-handoff-reconciliation.md"
        legacy_rule.write_text("manually copied legacy rule")

        self.install("all", "agy")

        self.assertEqual(other.read_text(), "owned by cursor")
        for path, text in personal.items():
            self.assertEqual(path.read_text(), text)
        self.assertFalse(legacy_skill.parent.exists())
        self.assertFalse(legacy_handoff.parent.exists())
        self.assertFalse(legacy_rule.exists())
        self.assert_skills(self.home / ".gemini/config/skills", "agy")
        for name in ("code-review", "security-auditor"):
            agent = (self.home / f".gemini/config/agents/{name}.md").read_text()
            self.assertIn("mainAgent: true", agent)
            self.assertIn("subagent: true", agent)
            self.assertIn("inheritMcp: true", agent)
            self.assertNotIn("edit_file", agent)
            self.assertNotIn("write_file", agent)
            self.assertIn((self.repo / f"agents/{name}/INSTRUCTIONS.md").read_text(), agent)
        for source in (self.repo / "user-rules/agy").iterdir():
            installed = (self.home / ".gemini/config/rules" / source.name).read_bytes()
            self.assertEqual(installed, source.read_bytes())
            self.assertIn(b"trigger: always_on\n", installed)
            self.assertNotIn(b"alwaysApply", installed)
        self.assertIn(b"~/.gemini/config/skills/review-handoff/SKILL.md",
                      (self.home / ".gemini/config/rules/review-handoff.md").read_bytes())
        stable = snapshot(self.home)
        self.install("all", "agy")
        self.assertEqual(snapshot(self.home), stable)

    def test_agy_project_scope_does_not_touch_home_or_rules_and_preserves_shared_legacy(self):
        (self.project / "AGENTS.md").write_text("project policy")
        shared_legacy = self.project / ".agents/skills/handoff/SKILL.md"
        shared_legacy.parent.mkdir(parents=True)
        shared_legacy.write_text("personal shared skill")
        before = snapshot(self.home)
        for what in ("all", "skills", "agents", "rules"):
            self.install(what, "agy", "project")
        self.assertEqual(snapshot(self.home), before)
        self.assertEqual((self.project / "AGENTS.md").read_text(), "project policy")
        self.assertFalse((self.project / ".agents/rules").exists())
        self.assertEqual(shared_legacy.read_text(), "personal shared skill")
        self.assert_skills(self.project / ".agents/skills", "agy")
        self.assertTrue((self.project / ".agents/agents/code-review.md").exists())
        self.assertTrue((self.project / ".agents/agents/security-auditor.md").exists())

    def test_agy_rules_only_missing_skill_and_drift_fail_before_writes(self):
        result = self.install("rules", "agy", success=False)
        self.assertIn("Missing review-handoff", result.stderr)
        self.assertEqual(snapshot(self.home), {})
        rule = self.repo / "user-rules/agy/edit-scope.md"
        original = rule.read_bytes()
        rule.write_text("stale antigravity rule")
        result = self.install("all", "agy", success=False)
        self.assertIn("Stale Antigravity rule", result.stdout + result.stderr)
        self.assertEqual(snapshot(self.home), {})
        rule.write_bytes(original)
        (self.repo / "skills/mcp-tool-rules/SKILL.agy.md").unlink()
        result = self.install("all", "agy", success=False)
        self.assertIn("Missing agy skill", result.stderr)
        self.assertEqual(snapshot(self.home), {})


if __name__ == "__main__":
    unittest.main()
