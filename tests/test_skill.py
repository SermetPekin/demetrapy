from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import re
import tempfile
import unittest
from pathlib import Path

from demetrapy.cli import run


SKILL_DIR = Path(__file__).resolve().parents[1] / "src" / "demetrapy" / "skills" / "demetrapy"


class SkillContentTests(unittest.TestCase):
    def test_frontmatter_has_name_and_description(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
        self.assertIsNotNone(match)
        header = match.group(1)
        self.assertRegex(header, r"(?m)^name: demetrapy$")
        description = re.search(r"(?m)^description: (.+)$", header).group(1)
        self.assertLessEqual(len(description), 1024)
        self.assertTrue((SKILL_DIR / "reference.md").exists())


class SkillCommandTests(unittest.TestCase):
    def test_install_copies_skill_files(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            with redirect_stdout(StringIO()):
                self.assertEqual(run(["skill", "install", "--target", str(target)]), 0)
            installed = target / "demetrapy"
            self.assertEqual(
                sorted(path.name for path in installed.iterdir()),
                ["SKILL.md", "reference.md"],
            )

    def test_install_refuses_overwrite_without_force(self):
        with tempfile.TemporaryDirectory() as directory:
            arguments = ["skill", "install", "--target", directory]
            with redirect_stdout(StringIO()):
                run(arguments)
            stderr = StringIO()
            with redirect_stderr(stderr):
                self.assertEqual(run(arguments), 2)
            self.assertIn("--force", stderr.getvalue())
            with redirect_stdout(StringIO()):
                self.assertEqual(run([*arguments, "--force"]), 0)

    def test_path_prints_bundled_location(self):
        stdout = StringIO()
        with redirect_stdout(stdout):
            self.assertEqual(run(["skill", "path"]), 0)
        self.assertTrue(stdout.getvalue().strip().endswith("demetrapy"))


if __name__ == "__main__":
    unittest.main()
