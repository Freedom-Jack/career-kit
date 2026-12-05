"""Exercise the production publishing script against a local bare Git repository."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from careerkit.model import ROOT


def git(cwd, *args):
    proc = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if proc.returncode:
        raise RuntimeError(f"git {args[0]} failed: {proc.stderr.strip()}")
    return proc.stdout.strip()


def bash_path():
    if os.name == "nt":
        # The Windows system bash may point to WSL. Use the shell shipped with Git.
        path = Path(shutil.which("git") or "").resolve().parent.parent / "bin/bash.exe"
        return str(path) if path.is_file() else None
    return shutil.which("bash")


@unittest.skipUnless(shutil.which("git") and bash_path(), "Needs Git and Git Bash")
class PublishTests(unittest.TestCase):
    def test_create_noop_stale_and_update_only_pdf_branch(self):
        (ROOT / "build").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / "build", prefix="git-publish-") as temp:
            folder = Path(temp)
            remote, work, runner = folder / "remote.git", folder / "checkout", folder / "runner"
            git(folder, "init", "-q", "--bare", "-b", "main", str(remote))
            git(folder, "clone", "-q", str(remote), str(work))
            git(work, "config", "user.name", "Test")
            git(work, "config", "user.email", "fixture@example.invalid")
            (work / "README.md").write_text("synthetic fixture", encoding="ascii")
            git(work, "add", "README.md")
            git(work, "commit", "-qm", "source")
            git(work, "push", "-q", "origin", "HEAD:main")
            source_sha = git(work, "rev-parse", "HEAD")
            artifacts = runner / "reviewed-career"
            (artifacts / "website").mkdir(parents=True)
            regular = artifacts / "QijinXu_Resume.pdf"
            regular.write_bytes(b"simulated artifact 1")
            feed = artifacts / "website/resume.json"
            feed.write_bytes(b'{"fixture":1}\n')
            (artifacts / "private-note.md").write_text("fixture manual material", encoding="utf-8")
            def publish(sha):
                git(work, "switch", "-q", "--detach", source_sha)
                env = dict(os.environ, RUNNER_TEMP=runner.as_posix(), GITHUB_SHA=sha)
                return subprocess.run([bash_path(), (ROOT / "careerkit/tools/publish-pdfs.sh").as_posix()],
                                      cwd=work, env=env, capture_output=True)
            def pdf_tip():
                return git(remote, "rev-parse", "resume-pdf")
            run = publish(source_sha)
            self.assertEqual(run.returncode, 0, (run.stdout, run.stderr))
            first_tip = pdf_tip()
            self.assertEqual(publish(source_sha).returncode, 0)
            self.assertEqual(pdf_tip(), first_tip)
            # Migrate from the historical branch which also contained the static PDF.
            (work / "QijinXu_Resume_Static.pdf").write_bytes(b"legacy fixture")
            git(work, "add", "QijinXu_Resume_Static.pdf")
            git(work, "commit", "-qm", "legacy static")
            git(work, "push", "-q", "origin", "HEAD:resume-pdf")
            self.assertEqual(publish(source_sha).returncode, 0)
            self.assertNotIn("Static", git(remote, "ls-tree", "-r", "--name-only", "resume-pdf"))
            first_tip = pdf_tip()
            regular.write_bytes(b"simulated artifact 2")
            self.assertNotEqual(publish("0000000").returncode, 0)
            self.assertEqual(pdf_tip(), first_tip)
            # A fresh runner discards the staged files from the rejected attempt.
            git(work, "restore", "--staged", "--worktree", "--", "QijinXu_Resume.pdf")
            self.assertEqual(publish(source_sha).returncode, 0)
            self.assertNotEqual(pdf_tip(), first_tip)
            self.assertEqual(git(remote, "rev-parse", "main"), source_sha)
            before_feed_change = pdf_tip()
            feed.write_bytes(b'{"fixture":2}\n')
            self.assertEqual(publish(source_sha).returncode, 0)
            self.assertNotEqual(before_feed_change, pdf_tip())
            self.assertEqual(git(remote, "show", "resume-pdf:website/resume.json"), '{"fixture":2}')
            self.assertEqual(git(remote, "ls-tree", "-r", "--name-only", "resume-pdf").splitlines(),
                             ["QijinXu_Resume.pdf", "website/resume.json"])
            self.assertEqual(git(remote, "tag", "--list"), "")
