import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from scanner import expand, read_declarations, scan_text, summarize


class ScanTextTest(unittest.TestCase):
    def test_double_brace(self):
        found = scan_text("Hello {{ user }}")
        self.assertEqual([v.name for v in found], ["user"])
        self.assertEqual(found[0].syntax, "double")

    def test_single_brace(self):
        found = scan_text("Hi {name}")
        self.assertEqual([v.name for v in found], ["name"])
        self.assertEqual(found[0].syntax, "single")

    def test_double_brace_is_not_counted_twice(self):
        found = scan_text("{{ a }} and {b}")
        self.assertEqual([(v.name, v.syntax) for v in found], [("a", "double"), ("b", "single")])

    def test_line_numbers(self):
        found = scan_text("one\n{{ two }}\n")
        self.assertEqual(found[0].line, 2)

    def test_no_placeholders(self):
        self.assertEqual(scan_text("plain prompt text"), [])


class SummarizeTest(unittest.TestCase):
    def test_unused_and_undeclared(self):
        variables = scan_text("{{ kept }} {extra}")
        report = summarize(variables, ["kept", "spare"])
        self.assertEqual(report["used"], ["extra", "kept"])
        self.assertEqual(report["unused"], ["spare"])
        self.assertEqual(report["undeclared"], ["extra"])
        self.assertEqual(report["occurrences"], 2)

    def test_without_declarations(self):
        report = summarize(scan_text("{{ only }}"), [])
        self.assertEqual(report["unused"], [])
        self.assertEqual(report["undeclared"], [])


class FileHelpersTest(unittest.TestCase):
    def test_expand_filters_by_suffix(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("{{ a }}", encoding="utf-8")
            (root / "notes.rst").write_text("{{ b }}", encoding="utf-8")
            found = expand([str(root)])
            self.assertEqual([p.name for p in found], ["a.md"])

    def test_read_declarations_skips_comments(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "vars.txt"
            path.write_text("# comment\nalpha\n\nbeta\n", encoding="utf-8")
            self.assertEqual(read_declarations(path), ["alpha", "beta"])


if __name__ == "__main__":
    unittest.main()
