"""Dependency-free tests for packaging and CLI checks."""
import ast
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SourceTests(unittest.TestCase):
    def test_python_source_syntax(self):
        for name in ("app.py", "convert.py"):
            with self.subTest(file=name):
                ast.parse((ROOT / name).read_text(encoding="utf-8"))

    def test_required_files_present(self):
        for name in ("README.md", "app.py", "convert.py", "requirements.txt"):
            self.assertTrue((ROOT / name).is_file(), name)

    def test_gitignore_excludes_large_models(self):
        self.assertIn("*.glb", (ROOT / ".gitignore").read_text())


if __name__ == "__main__":
    unittest.main()
