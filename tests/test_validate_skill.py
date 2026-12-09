import tempfile
import unittest
from pathlib import Path

from scripts.validate_skill import validate_skill


class ValidateSkillTests(unittest.TestCase):
    def test_repository_skill_is_valid(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(validate_skill(root), [])

    def test_requires_name_and_description(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "SKILL.md").write_text("---\nname: Bad_Name\n---\nBody\n", encoding="utf-8")
            errors = validate_skill(root)
            self.assertTrue(any("kebab-case" in error for error in errors))
            self.assertTrue(any("requires description" in error for error in errors))

    def test_detects_broken_local_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "SKILL.md").write_text(
                "---\nname: valid-skill\ndescription: A valid test skill description.\n---\n"
                "[missing](references/not-found.md)\n",
                encoding="utf-8",
            )
            errors = validate_skill(root)
            self.assertTrue(any("broken local Markdown link" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
