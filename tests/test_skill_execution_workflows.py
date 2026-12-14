import re
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path


CODE_REVIEW = Path(__file__).resolve().parents[1] / "skills" / "code-review" / "SKILL.md"


def git(cwd, *args):
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=True, timeout=30
    ).stdout


def scope_commands():
    """Git commands that code-review's first step tells the reviewer to run."""
    source = CODE_REVIEW.read_text(encoding="utf-8")
    step = source[source.index("### 1."):source.index("### 2.")]
    return re.findall(r"^\d+\. `(git [^`]+)`", step, re.MULTILINE)


class CodeReviewScopeBehaviorTests(unittest.TestCase):
    """Runs the review-scope commands from code-review against real Git repos."""

    def make_repo(self, root):
        git(root, "init", "-q", "-b", "main")
        git(root, "config", "user.email", "t@example.com")
        git(root, "config", "user.name", "t")
        git(root, "config", "core.autocrlf", "false")
        (root / ".gitignore").write_text("build/\n", encoding="utf-8")
        (root / "app.txt").write_text("base\n", encoding="utf-8")
        (root / "notes.txt").write_text("base\n", encoding="utf-8")
        git(root, "add", ".")
        git(root, "commit", "-q", "-m", "base")
        git(root, "switch", "-q", "-c", "feature")

    def run_scope(self, root):
        base = git(root, "merge-base", "main", "HEAD").strip()
        outputs = []
        for command in scope_commands():
            command = command.replace("<fixed-point>", "main").replace("<base>", base)
            outputs.append(git(root, *shlex.split(command)[1:]))
        return "\n".join(outputs)

    def test_scope_covers_committed_staged_unstaged_and_untracked_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root)
            (root / "app.txt").write_text("base\ncommitted-change\n", encoding="utf-8")
            git(root, "commit", "-q", "-am", "committed")
            (root / "staged.txt").write_text("staged-change\n", encoding="utf-8")
            git(root, "add", "staged.txt")
            (root / "notes.txt").write_text("base\nunstaged-change\n", encoding="utf-8")
            (root / "new_module.txt").write_text("untracked-change\n", encoding="utf-8")
            (root / "build").mkdir()
            (root / "build" / "out.txt").write_text("ignored-output\n", encoding="utf-8")

            scope = self.run_scope(root)

        for marker in ("committed-change", "staged-change", "unstaged-change", "new_module.txt"):
            with self.subTest(marker=marker):
                self.assertIn(marker, scope)
        self.assertNotIn("build/out.txt", scope)

    def test_new_feature_on_unchanged_head_has_a_non_empty_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root)
            (root / "app.txt").write_text("base\nfeature-edit\n", encoding="utf-8")
            (root / "feature.txt").write_text("feature-file\n", encoding="utf-8")

            scope = self.run_scope(root)

        self.assertIn("feature-edit", scope)
        self.assertIn("feature.txt", scope)

    def test_untracked_secret_contents_never_enter_the_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_repo(root)
            (root / "public.txt").write_text("public\n", encoding="utf-8")
            (root / ".env").write_text("API_TOKEN=hunter2-secret\n", encoding="utf-8")

            scope = self.run_scope(root)

        self.assertIn("public.txt", scope)
        self.assertNotIn("hunter2-secret", scope)


if __name__ == "__main__":
    unittest.main()
