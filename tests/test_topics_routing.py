import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import context_lint
import route_context


TOPIC = """
[[topics]]
id = "reference"
label = "Reference material"
aliases = ["guidance"]
card = "card.md"
truth = ["git:example.invalid/reference"]
entry = { path = "START.md" }
"""

SPECIALISTS = """
[[specialists]]
id = "review"
role = "reviewer"
domains = ["reports"]
intents = ["review"]

[[specialists]]
id = "diagnose"
role = "diagnostician"
domains = ["reports"]
intents = ["diagnose"]
"""


class TopicRoutingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "card.md").write_text("Routing card", encoding="utf-8")

    def registry(self, content):
        (self.root / "CONTEXT.toml").write_text(content, encoding="utf-8")
        return route_context.load_registry(self.root)

    def resolve(self, registry, query):
        result = route_context.resolve_project(registry, query, root=self.root)
        return route_context.result_for(registry, *result, query, root=self.root)

    def test_topic_only_registry_and_output(self):
        registry = self.registry(TOPIC)
        self.assertEqual([], context_lint.check_registry(self.root))
        self.assertEqual([], route_context.check_registry(registry, root=self.root))
        resolved = self.resolve(registry, "Read the guidance")
        self.assertEqual("topic", resolved["kind"])
        self.assertEqual("reference", resolved["topic"])
        self.assertEqual(["git:example.invalid/reference"], resolved["truth"])
        self.assertEqual({"path": "START.md"}, resolved["entry"])
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            route_context.print_human(resolved)
        for field in ("TOPIC=reference", "CARD=card.md", "TRUTH=", "ENTRY="):
            self.assertIn(field, stream.getvalue())

    def test_equal_aliases_across_project_and_topic(self):
        for project in ('[projects.directory]\naliases = ["guidance"]\n',
                        '[[projects]]\nid = "directory"\naliases = ["guidance"]\n'):
            with self.subTest(project=project):
                registry = self.registry(project + TOPIC)
                with self.assertRaisesRegex(LookupError, "AMBIGUOUS") as raised:
                    self.resolve(registry, "Read the guidance")
                error = route_context.unresolved_result(registry, "Read the guidance", raised.exception)
                self.assertEqual("AMBIGUOUS", error["status"])
                resolved = self.resolve(registry, "Read directory guidance")
                self.assertEqual("directory", resolved["project"])
                self.assertNotIn("specialists", resolved)

    def test_duplicate_identifiers_and_bad_card(self):
        registry = self.registry('[[projects]]\nid = "reference"\nreadme = "card.md"\n' + TOPIC)
        with self.assertRaisesRegex(RuntimeError, "duplicates"):
            self.resolve(registry, "reference")
        self.assertTrue(any("duplicates" in item["message"] for item in context_lint.check_registry(self.root)))
        self.registry(TOPIC.replace('"card.md"', '"../card.md"'))
        self.assertTrue(any("repository-relative" in item["message"] for item in context_lint.check_registry(self.root)))

    def test_specialists_choose_specific_match_and_keep_ties(self):
        registry = self.registry(TOPIC + SPECIALISTS)
        specific = self.resolve(registry, "Review guidance reports")["specialists"]
        self.assertEqual(["review"], [item["id"] for item in specific])
        self.assertEqual(["reports"], specific[0]["matched_domains"])
        tied = self.resolve(registry, "guidance reports")["specialists"]
        self.assertEqual(["diagnose", "review"], [item["id"] for item in tied])
        self.assertNotIn("specialists", self.resolve(registry, "guidance reports2"))
        unresolved = route_context.unresolved_result(registry, "review reports", LookupError("UNKNOWN"))
        self.assertEqual("review", unresolved["specialists"][0]["id"])

    def test_specialist_validation(self):
        registry = self.registry(TOPIC + SPECIALISTS.replace('id = "diagnose"', 'id = "review"')
                                 .replace('domains = ["reports"]', "domains = false")
                                 .replace('role = "reviewer"', 'role = ""'))
        self.assertEqual(4, len(route_context.check_registry(registry, root=self.root)))
        self.assertEqual(4, len(context_lint.check_registry(self.root)))

    def test_specialist_extra_fields_are_invalid_and_never_exposed_as_hints(self):
        registry = self.registry(TOPIC + SPECIALISTS + 'executor = "runtime"\n')
        self.assertTrue(any("unsupported fields" in error
                            for error in route_context.check_registry(registry, root=self.root)))
        hints = route_context.specialist_hints(registry, "diagnose reports")
        self.assertNotIn("executor", hints[0])
