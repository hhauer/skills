#!/usr/bin/env python3
# ABOUTME: Tests for lint_bundle.py, the linter /atlas:document runs over a docs/ knowledge bundle.
# ABOUTME: Run with: python3 test_lint_bundle.py
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from lint_bundle import Severity, lint  # noqa: E402


VALID_DOCS_INDEX = """\
---
okf_version: "0.2"
---

# Docs bundle

* [Storage module](storage.md) - the storage layer
"""

VALID_DOCS_MODULE = """\
---
type: Module
title: Storage
generated: { by: claude-code/test-model, at: 2026-08-16T10:00:00Z }
code_commit: abc1234
sources:
  - { id: src, resource: ../src/storage.py }
---

# Surface

`save()` and `load()`.
"""

VALID_HUMAN_GUIDE = """\
---
type: Guide
title: Operating notes
generated: { by: human:tester, at: 2026-08-16T10:00:00Z }
---

# Notes

Hand-authored operating advice.
"""


class FixtureBase(unittest.TestCase):
    # These fixtures write no files outside docs/, so the symbol-existence
    # corpus is empty and that check stands down. A test that adds any
    # non-prose file under self.root brings the check to life: VALID_DOCS_MODULE
    # mentions `save()` and `load()`, which would then need to exist.
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="lint-bundle-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.bundle = self.root / "docs"
        self.bundle.mkdir()

    def write(self, rel: str, content: str) -> Path:
        path = self.bundle / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(content))
        return path

    def write_valid_root(self) -> None:
        self.write("index.md", VALID_DOCS_INDEX)

    def errors(self, findings):
        return [f for f in findings if f.severity is Severity.ERROR]

    def warnings(self, findings):
        return [f for f in findings if f.severity is Severity.WARNING]

    def rules(self, findings):
        return [f.rule for f in findings]


class TestFrontmatterParsing(FixtureBase):
    def test_missing_frontmatter_is_error(self) -> None:
        self.write_valid_root()
        self.write("loose.md", "# Loose\n\nNo frontmatter at all.\n")
        self.assertIn("missing-frontmatter", self.rules(self.errors(lint(self.bundle))))

    def test_unterminated_frontmatter_is_error(self) -> None:
        self.write_valid_root()
        self.write("broken.md", "---\ntype: Module\n\n# Broken\n")
        self.assertIn("unparseable-frontmatter", self.rules(self.errors(lint(self.bundle))))

    def test_missing_type_is_error(self) -> None:
        self.write_valid_root()
        self.write("untyped.md", "---\ntags: [x]\n---\n\n# Untyped\n")
        self.assertIn("missing-type", self.rules(self.errors(lint(self.bundle))))

    def test_block_list_of_block_maps_parses(self) -> None:
        self.write_valid_root()
        self.write("storage.md", """\
            ---
            type: Module
            generated: { by: claude-code/test-model, at: 2026-08-16T10:00:00Z }
            sources:
              - id: a
                resource: ../src/a.py
              - id: b
                resource: ../src/b.py
            ---

            # Surface

            Fact.[^a] Other fact.[^b]

            [^a]: A
            [^b]: B
            """)
        self.assertEqual(lint(self.bundle), [])


class TestIndexAndPin(FixtureBase):
    def test_missing_root_index_is_error(self) -> None:
        self.write("storage.md", VALID_DOCS_MODULE)
        self.assertIn("missing-index", self.rules(self.errors(lint(self.bundle))))

    def test_index_without_okf_version_is_error(self) -> None:
        self.write("index.md", "# Docs bundle\n\n* [Storage module](storage.md) - the storage layer\n")
        self.assertIn("missing-okf-version", self.rules(self.errors(lint(self.bundle))))

    def test_wrong_okf_version_is_error(self) -> None:
        self.write("index.md", '---\nokf_version: "0.3"\n---\n\n# Docs bundle\n')
        self.assertIn("wrong-okf-version", self.rules(self.errors(lint(self.bundle))))

    def test_index_with_extra_frontmatter_keys_is_error(self) -> None:
        self.write("index.md", '---\nokf_version: "0.2"\ntype: Module\n---\n\n# Docs bundle\n')
        self.assertIn("index-extra-keys", self.rules(self.errors(lint(self.bundle))))

    def test_non_root_index_with_frontmatter_is_error(self) -> None:
        self.write_valid_root()
        self.write("modules/index.md", '---\nokf_version: "0.2"\n---\n\n# Modules\n')
        self.assertIn("index-extra-keys", self.rules(self.errors(lint(self.bundle))))


class TestTrustAndSources(FixtureBase):
    def module(self, old: str, new: str) -> None:
        self.assertIn(old, VALID_DOCS_MODULE)
        self.write_valid_root()
        self.write("storage.md", VALID_DOCS_MODULE.replace(old, new))

    def test_generated_missing_by_is_error(self) -> None:
        self.module("generated: { by: claude-code/test-model, at: 2026-08-16T10:00:00Z }",
                    "generated: { at: 2026-08-16T10:00:00Z }")
        self.assertIn("malformed-generated", self.rules(self.errors(lint(self.bundle))))

    def test_verified_mapping_and_list_are_accepted(self) -> None:
        self.module("code_commit: abc1234",
                    "verified: { by: human:tester, at: 2026-08-16T10:05:00Z }")
        self.assertEqual(lint(self.bundle), [])
        self.module("code_commit: abc1234",
                    "verified:\n"
                    "  - { by: process:nightly, at: 2026-08-16T10:05:00Z }\n"
                    "  - { by: human:tester, at: 2026-08-16T10:06:00Z }")
        self.assertEqual(lint(self.bundle), [])

    def test_verified_missing_at_is_error(self) -> None:
        self.module("code_commit: abc1234", "verified: { by: human:tester }")
        self.assertIn("malformed-verified", self.rules(self.errors(lint(self.bundle))))

    def test_verified_scalar_is_error(self) -> None:
        self.module("code_commit: abc1234", "verified: yes")
        self.assertIn("malformed-verified", self.rules(self.errors(lint(self.bundle))))

    def test_source_without_resource_is_error(self) -> None:
        self.module("- { id: src, resource: ../src/storage.py }", "- { id: src, title: No resource }")
        self.assertIn("source-missing-resource", self.rules(self.errors(lint(self.bundle))))

    def test_sources_that_are_not_a_list_is_error(self) -> None:
        self.module("sources:\n  - { id: src, resource: ../src/storage.py }", "sources: ../src/storage.py")
        self.assertIn("source-missing-resource", self.rules(self.errors(lint(self.bundle))))

    def test_external_links_are_ignored(self) -> None:
        self.write_valid_root()
        self.write("storage.md", VALID_DOCS_MODULE +
                   "\nSee [#12](https://forgejo.example/o/r/issues/12), [mail](mailto:a@example.com) and [above](#surface).\n")
        self.assertEqual(lint(self.bundle), [])


class TestDocsMode(FixtureBase):
    def test_minimal_docs_bundle_is_clean(self) -> None:
        self.write_valid_root()
        self.write("storage.md", VALID_DOCS_MODULE)
        self.assertEqual(lint(self.bundle), [])

    def test_all_six_machine_types_accepted(self) -> None:
        self.write_valid_root()
        for i, ctype in enumerate(["Module", "Helper", "CLI", "Playbook", "DataModel", "API"]):
            self.write(f"c{i}.md", VALID_DOCS_MODULE.replace("type: Module", f"type: {ctype}"))
        self.assertEqual(lint(self.bundle), [])

    def test_human_authored_concept_may_carry_any_type(self) -> None:
        self.write_valid_root()
        self.write("guide.md", VALID_HUMAN_GUIDE)
        self.assertEqual(lint(self.bundle), [])

    def test_machine_concept_with_nonstandard_type_is_error(self) -> None:
        self.write_valid_root()
        self.write("guide.md", VALID_HUMAN_GUIDE.replace("human:tester", "claude-code/test-model"))
        findings = lint(self.bundle)
        self.assertIn("unknown-type", self.rules(self.errors(findings)))

    def test_missing_generated_is_error(self) -> None:
        self.write_valid_root()
        self.write("storage.md", VALID_DOCS_MODULE.replace(
            "generated: { by: claude-code/test-model, at: 2026-08-16T10:00:00Z }\n", ""))
        findings = lint(self.bundle)
        self.assertIn("missing-generated", self.rules(self.errors(findings)))

    def test_machine_concept_without_sources_is_error(self) -> None:
        self.write_valid_root()
        content = VALID_DOCS_MODULE.replace(
            "sources:\n  - { id: src, resource: ../src/storage.py }\n", "")
        self.write("storage.md", content)
        findings = lint(self.bundle)
        self.assertIn("machine-concept-without-sources", self.rules(self.errors(findings)))

    def test_human_concept_without_sources_is_fine(self) -> None:
        self.write_valid_root()
        self.write("guide.md", VALID_HUMAN_GUIDE)
        findings = lint(self.bundle)
        self.assertNotIn("machine-concept-without-sources", self.rules(findings))

    def test_status_value_validated(self) -> None:
        self.write_valid_root()
        self.write("storage.md", VALID_DOCS_MODULE.replace(
            "type: Module", "type: Module\nstatus: golden"))
        findings = lint(self.bundle)
        self.assertIn("invalid-status", self.rules(self.errors(findings)))

    def test_lifecycle_status_values_accepted(self) -> None:
        self.write_valid_root()
        for i, status in enumerate(["draft", "stable", "deprecated"]):
            self.write(f"c{i}.md", VALID_DOCS_MODULE.replace(
                "type: Module", f"type: Module\nstatus: {status}"))
        self.assertEqual(lint(self.bundle), [])

    def test_stale_after_must_be_iso_date(self) -> None:
        self.write_valid_root()
        self.write("storage.md", VALID_DOCS_MODULE.replace(
            "type: Module", "type: Module\nstale_after: soon"))
        findings = lint(self.bundle)
        self.assertIn("invalid-stale-after", self.rules(self.errors(findings)))

    def test_stale_after_iso_date_accepted(self) -> None:
        self.write_valid_root()
        self.write("storage.md", VALID_DOCS_MODULE.replace(
            "type: Module", "type: Module\nstale_after: 2026-12-31"))
        self.assertEqual(lint(self.bundle), [])

    def test_log_md_is_allowed_with_date_headings(self) -> None:
        self.write_valid_root()
        self.write("log.md", "# Update log\n\n## 2026-08-16\n* **Creation**: founded.\n")
        self.assertEqual(lint(self.bundle), [])

    def test_log_md_non_date_heading_is_error(self) -> None:
        self.write_valid_root()
        self.write("log.md", "# Update log\n\n## Recent changes\n* stuff.\n")
        findings = lint(self.bundle)
        self.assertIn("log-heading-not-date", self.rules(self.errors(findings)))

    def test_log_md_with_frontmatter_is_error(self) -> None:
        self.write_valid_root()
        self.write("log.md", "---\ntype: Log\n---\n\n## 2026-08-16\n* founded.\n")
        findings = lint(self.bundle)
        self.assertIn("log-frontmatter", self.rules(self.errors(findings)))

    def test_broken_body_link_is_warning(self) -> None:
        self.write_valid_root()
        self.write("storage.md", VALID_DOCS_MODULE + "\nSee [gone](missing.md).\n")
        findings = lint(self.bundle)
        self.assertIn("broken-link", self.rules(self.warnings(findings)))
        self.assertEqual(self.errors(findings), [])

    def test_footnote_without_matching_source_id_is_error(self) -> None:
        self.write_valid_root()
        self.write("storage.md", VALID_DOCS_MODULE + "\nClaim.[^nope]\n\n[^nope]: gone\n")
        findings = lint(self.bundle)
        self.assertIn("unmatched-footnote", self.rules(self.errors(findings)))

    def test_regex_class_in_inline_code_is_not_a_footnote(self) -> None:
        self.write_valid_root()
        self.write("storage.md", VALID_DOCS_MODULE +
                   "\nFilenames are sanitized with `re.sub(r\"[^\\w\\-]\", \"_\", name)`.\n")
        findings = lint(self.bundle)
        self.assertNotIn("unmatched-footnote", self.rules(findings))

    def test_regex_class_in_fenced_code_is_not_a_footnote(self) -> None:
        self.write_valid_root()
        self.write("storage.md", VALID_DOCS_MODULE +
                   "\n```python\npattern = r\"[^abc]\"\n```\n")
        findings = lint(self.bundle)
        self.assertNotIn("unmatched-footnote", self.rules(findings))


DAEMON_SRC = """\
class Daemon:
    retries = 3

    def __init__(self):
        self.channel = None

    def startup(self):
        return self._boot()

    def _boot(self):
        return True


def deliver():
    return asyncio.gather()
"""

DOCS_DAEMON_HEADER = """\
---
type: Module
title: Daemon
generated: { by: claude-code/test-model, at: 2026-08-16T10:00:00Z }
code_commit: abc1234
sources:
  - { id: src, resource: ../src/daemon.py }
---

# Daemon

"""


class SymbolFixtureBase(FixtureBase):
    def setUp(self) -> None:
        super().setUp()
        self.write_valid_root()

    def write_src(self, rel: str = "src/daemon.py", content: str = DAEMON_SRC) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def write_concept(self, body: str, header: str = DOCS_DAEMON_HEADER) -> Path:
        return self.write("daemon.md", header + body)

    def docs_findings(self):
        return lint(self.bundle)


class TestSymbolExistence(SymbolFixtureBase):
    def test_fabricated_method_on_repo_class_is_error(self) -> None:
        # `start` appears in source prose, but Daemon defines no start member —
        # class membership must catch what a bare text search would pass.
        self.write_src(content=DAEMON_SRC + "\n# how to start the daemon\n")
        self.write_concept("Boot with `Daemon.start()`.\n")
        findings = self.docs_findings()
        self.assertIn("unknown-symbol", self.rules(self.errors(findings)))

    def test_existing_method_via_class_membership_passes(self) -> None:
        self.write_src()
        self.write_concept("Boot with `Daemon.startup()`.\n")
        self.assertEqual(self.docs_findings(), [])

    def test_class_attribute_and_instance_attribute_pass(self) -> None:
        self.write_src()
        self.write_concept("Tune `Daemon.retries`; the sink is `Daemon.channel`.\n")
        self.assertEqual(self.docs_findings(), [])

    def test_deep_dotted_path_checks_the_immediate_member_only(self) -> None:
        # `Daemon.channel.maxLength`: only `channel` is statically checkable
        # against Daemon — what its value carries is beyond the indexer's reach.
        self.write_src()
        self.write_concept("Schema pins `Daemon.channel.maxLength`.\n")
        self.assertEqual(self.docs_findings(), [])

    def test_deep_dotted_path_with_missing_immediate_member_is_error(self) -> None:
        self.write_src()
        self.write_concept("Schema pins `Daemon.mailbox.maxLength`.\n")
        findings = self.docs_findings()
        errors = self.errors(findings)
        self.assertIn("unknown-symbol", self.rules(errors))
        self.assertIn("`mailbox`", errors[0].message)

    def test_fabricated_private_helper_is_error(self) -> None:
        self.write_src()
        self.write_concept("Handlers come from `_build_handler_services`.\n")
        findings = self.docs_findings()
        self.assertIn("unknown-symbol", self.rules(self.errors(findings)))

    def test_bare_call_missing_is_error(self) -> None:
        self.write_src()
        self.write_concept("Then `frobnicate()` runs.\n")
        findings = self.docs_findings()
        self.assertIn("unknown-symbol", self.rules(self.errors(findings)))

    def test_external_dotted_reference_passes_by_text(self) -> None:
        # asyncio is not a repo class; the terminal name appears in source text.
        self.write_src()
        self.write_concept("Fan-in uses `asyncio.gather`.\n")
        self.assertEqual(self.docs_findings(), [])

    def test_symbol_only_in_markdown_does_not_count(self) -> None:
        # The Chantry fabrication originated in a CLAUDE.md: docs are claims,
        # not definitions, so markdown never counts as source.
        self.write_src()
        (self.root / "CLAUDE.md").write_text("Boot with `Daemon.start()`.\n")
        self.write_concept("Boot with `Daemon.start()`.\n")
        findings = self.docs_findings()
        self.assertIn("unknown-symbol", self.rules(self.errors(findings)))

    def test_symbol_in_fenced_code_block_not_checked(self) -> None:
        # The fenced content must itself carry an inline-backticked span —
        # a bare `Daemon.start()` line would pass even without fence handling.
        self.write_src()
        self.write_concept("```markdown\nBoot with `Daemon.start()`.\n```\n")
        self.assertEqual(self.docs_findings(), [])

    def test_symbol_in_nested_fence_not_checked(self) -> None:
        # A four-backtick fence wrapping a three-backtick example: the inner
        # run must not close the outer fence.
        self.write_src()
        self.write_concept(
            "````markdown\n```\nBoot with `Daemon.start()`.\n```\n````\n")
        self.assertEqual(self.docs_findings(), [])

    def test_symbol_in_tilde_fence_not_checked(self) -> None:
        self.write_src()
        self.write_concept("~~~\nBoot with `Daemon.start()`.\n~~~\n")
        self.assertEqual(self.docs_findings(), [])

    def test_inherited_member_passes(self) -> None:
        self.write_src(content=DAEMON_SRC + "\nclass Worker(Daemon):\n    pass\n")
        self.write_concept("Boot with `Worker.startup()`.\n")
        self.assertEqual(self.docs_findings(), [])

    def test_unresolvable_base_falls_back_to_text(self) -> None:
        # Client inherits from an external SDK class: the index cannot claim
        # authority over its members, so the text corpus decides.
        self.write_src(content=DAEMON_SRC
                       + "\nclass Client(RemoteBase):\n    pass\n# send a request\n")
        self.write_concept("Call `Client.request()`.\n")
        self.assertEqual(self.docs_findings(), [])

    def test_unresolvable_base_with_no_text_match_is_error(self) -> None:
        self.write_src(content=DAEMON_SRC + "\nclass Client(RemoteBase):\n    pass\n")
        self.write_concept("Call `Client.zz_nowhere()`.\n")
        findings = self.docs_findings()
        self.assertIn("unknown-symbol", self.rules(self.errors(findings)))

    def test_uppercase_markdown_is_not_source(self) -> None:
        self.write_src()
        (self.root / "CLAUDE.MD").write_text("Uses `_special_helper` heavily.\n")
        self.write_concept("Handled by `_special_helper`.\n")
        findings = self.docs_findings()
        self.assertIn("unknown-symbol", self.rules(self.errors(findings)))

    def test_rst_is_not_source(self) -> None:
        self.write_src()
        (self.root / "docs-old.rst").write_text("Uses `_special_helper` heavily.\n")
        self.write_concept("Handled by `_special_helper`.\n")
        findings = self.docs_findings()
        self.assertIn("unknown-symbol", self.rules(self.errors(findings)))

    def test_empty_source_file_still_enables_check(self) -> None:
        # Stand-down keys on "no source files", not "no source bytes".
        self.write_src(content="")
        self.write_concept("Then `frobnicate()` runs.\n")
        findings = self.docs_findings()
        self.assertIn("unknown-symbol", self.rules(self.errors(findings)))

    def test_waiver_reason_after_plain_hyphen_is_not_waived(self) -> None:
        # Token collection stops at the first non-symbol-shaped word, so a
        # reason clause cannot silently waive symbols it happens to mention.
        self.write_src()
        self.write_concept(
            "Emits `_complete`; then `frobnicate()` runs.\n\n"
            "<!-- symbols-ok: _complete - real entry is frobnicate() -->\n")
        findings = self.docs_findings()
        errors = self.errors(findings)
        self.assertIn("unknown-symbol", self.rules(errors))
        self.assertIn("frobnicate", errors[0].message)

    def test_null_byte_python_file_does_not_crash(self) -> None:
        self.write_src()
        self.write_src(rel="src/bad.py", content="x = 1\n\x00")
        self.write_concept("Boot with `Daemon.startup()`.\n")
        self.assertEqual(self.docs_findings(), [])

    def test_oversized_file_is_not_corpus(self) -> None:
        self.write_src()
        self.write_src(rel="src/huge.py",
                       content="def frobnicate(): pass\n# " + "x" * 1_100_000 + "\n")
        self.write_concept("Then `frobnicate()` runs.\n")
        findings = self.docs_findings()
        self.assertIn("unknown-symbol", self.rules(self.errors(findings)))

    def test_unreadable_source_file_is_warned_about(self) -> None:
        self.write_src()
        secret = self.root / "src" / "secret.py"
        secret.write_text("def frobnicate(): pass\n")
        secret.chmod(0)
        self.addCleanup(secret.chmod, 0o644)
        try:
            secret.read_text()
        except PermissionError:
            pass
        else:
            self.skipTest("running with permissions that ignore chmod 0")
        self.write_concept("Boot with `Daemon.startup()`.\n")
        findings = self.docs_findings()
        self.assertIn("unreadable-source", self.rules(self.warnings(findings)))

    def test_root_dotfile_is_not_corpus(self) -> None:
        self.write_src()
        (self.root / ".envrc").write_text("frobnicate\n")
        self.write_concept("Then `frobnicate()` runs.\n")
        findings = self.docs_findings()
        self.assertIn("unknown-symbol", self.rules(self.errors(findings)))

    def test_symlinked_file_is_not_corpus(self) -> None:
        self.write_src()
        outside = self.root.parent / f"{self.root.name}-linked-source"
        outside.write_text("def frobnicate(): pass\n")
        self.addCleanup(outside.unlink, missing_ok=True)
        extra = self.root / "extra"
        extra.mkdir()
        (extra / "linked.py").symlink_to(outside)
        self.write_concept("Then `frobnicate()` runs.\n")
        findings = self.docs_findings()
        self.assertIn("unknown-symbol", self.rules(self.errors(findings)))

    def test_foreign_extension_filename_not_a_symbol(self) -> None:
        self.write_src()
        self.write_concept("The parser lives in `handler.rb`.\n")
        self.assertEqual(self.docs_findings(), [])

    def test_filename_in_backticks_not_a_symbol(self) -> None:
        self.write_src()
        self.write_concept("Config lives in `missing.toml`.\n")
        self.assertEqual(self.docs_findings(), [])

    def test_hostname_not_a_symbol(self) -> None:
        self.write_src()
        self.write_concept("Blocks `metadata.google.internal` and `good.com.evil.net`.\n")
        self.assertEqual(self.docs_findings(), [])

    def test_waived_symbol_is_skipped(self) -> None:
        self.write_src()
        self.write_concept(
            "Emits `_complete` events.\n\n"
            "<!-- symbols-ok: _complete — table shorthand for log_working_* -->\n")
        self.assertEqual(self.docs_findings(), [])

    def test_waiver_covers_only_listed_symbols(self) -> None:
        self.write_src()
        self.write_concept(
            "Emits `_complete` then `_finish`.\n\n"
            "<!-- symbols-ok: _complete -->\n")
        findings = self.docs_findings()
        errors = self.errors(findings)
        self.assertIn("unknown-symbol", self.rules(errors))
        self.assertIn("_finish", errors[0].message)
        self.assertNotIn("_complete", errors[0].message)

    def test_missing_symbol_in_human_concept_is_warning(self) -> None:
        self.write_src()
        self.write("threat.md",
                   VALID_HUMAN_GUIDE + "\nScans via `hardening.check_secret_handling`.\n")
        findings = self.docs_findings()
        self.assertIn("unknown-symbol", self.rules(self.warnings(findings)))
        self.assertEqual(self.errors(findings), [])

    def test_no_source_corpus_skips_check(self) -> None:
        # A bundle with nothing outside it to check against: the check stands down.
        self.write_concept("Boot with `Daemon.start()`.\n")
        self.assertNotIn("unknown-symbol", self.rules(self.docs_findings()))

    def test_log_md_is_not_scanned_for_symbols(self) -> None:
        self.write_src()
        self.write("log.md",
                   "# Update log\n\n## 2026-08-16\n* Fixed fabricated `Daemon.start()`.\n")
        self.assertEqual(self.docs_findings(), [])

    def test_symlink_escaping_the_repo_does_not_crash(self) -> None:
        # .git/hooks/pre-commit is routinely a symlink to a file outside the
        # repo; the corpus walk must classify by the unresolved path.
        self.write_src()
        outside = self.root.parent / f"{self.root.name}-outside-target"
        outside.write_text("#!/bin/sh\n")
        self.addCleanup(outside.unlink, missing_ok=True)
        hooks = self.root / ".git" / "hooks"
        hooks.mkdir(parents=True)
        (hooks / "pre-commit").symlink_to(outside)
        self.write_concept("Boot with `Daemon.startup()`.\n")
        self.assertEqual(self.docs_findings(), [])


class TestLinksInCode(SymbolFixtureBase):
    def test_link_in_fenced_code_is_not_checked(self) -> None:
        self.write_concept("```markdown\n![chart](chart.png)\n```\n")
        self.assertNotIn("broken-link", self.rules(self.docs_findings()))

    def test_link_in_inline_code_is_not_checked(self) -> None:
        self.write_concept("Render with `![chart](chart.png)` syntax.\n")
        self.assertNotIn("broken-link", self.rules(self.docs_findings()))

    def test_broken_link_after_fence_keeps_its_line_number(self) -> None:
        body = "```\nfence\n```\n\nSee [gone](missing.md).\n"
        path = self.write_concept(body)
        expected_line = path.read_text().splitlines().index("See [gone](missing.md).") + 1
        findings = [f for f in self.docs_findings() if f.rule == "broken-link"]
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].line, expected_line)



class TestCli(FixtureBase):
    SCRIPT = Path(__file__).parent / "lint_bundle.py"

    def run_script(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(self.SCRIPT), *args], capture_output=True, text=True)

    def test_exit_codes(self) -> None:
        self.write_valid_root()
        self.write("storage.md", VALID_DOCS_MODULE)
        clean = self.run_script(str(self.bundle))
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)

        self.write("loose.md", "# no frontmatter\n")
        dirty = self.run_script(str(self.bundle))
        self.assertEqual(dirty.returncode, 1)
        self.assertIn("missing-frontmatter", dirty.stdout)

        self.assertEqual(self.run_script().returncode, 2)
        self.assertEqual(self.run_script(str(self.bundle / "absent")).returncode, 2)

    def test_kind_docs_is_accepted_and_no_other_kind_is(self) -> None:
        self.write_valid_root()
        self.write("storage.md", VALID_DOCS_MODULE)
        named = self.run_script("--kind", "docs", str(self.bundle))
        self.assertEqual(named.returncode, 0, named.stdout + named.stderr)
        for kind in ("design", "wiki"):
            with self.subTest(kind=kind):
                self.assertEqual(self.run_script("--kind", kind, str(self.bundle)).returncode, 2)


if __name__ == "__main__":
    unittest.main()
