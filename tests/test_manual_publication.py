"""Fail-closed workflow contracts; never dispatch or use network/credentials."""

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

WORKFLOWS = Path(__file__).parents[1] / ".github" / "workflows"


def workflow(name):
    return (WORKFLOWS / name).read_text(encoding="utf-8")


def job(source, name):
    match = re.search(
        rf"^  {name}:\n(.*?)(?=^  [\w-]+:\n|\Z)", source, re.MULTILINE | re.DOTALL
    )
    if not match:
        raise AssertionError(f"missing job {name}")
    return match[1]


class ManualPublicationTests(unittest.TestCase):
    def test_docker_manual_protected_main_and_confirmation(self):
        source = workflow("docker-publish.yml")
        self.assertIn(
            "  workflow_dispatch:\n    inputs:\n      confirm_publish:", source
        )
        self.assertIn("        default: false", source)
        build, publish = job(source, "docker-build"), job(source, "docker-publish")
        self.assertIn("contents: read", build)
        self.assertNotIn("push: true", build)
        self.assertIn("needs: docker-build", publish)
        self.assertIn("environment: container-publish", publish)
        self.assertIn(
            "if: github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main' && github.ref_protected && inputs.confirm_publish == true",
            publish,
        )

    def test_pages_manual_protected_main_and_confirmation(self):
        source = workflow("pages.yml")
        self.assertIn(
            "  workflow_dispatch:\n    inputs:\n      confirm_deploy:", source
        )
        self.assertIn("        default: false", source)
        build, deploy = job(source, "pages-build"), job(source, "deploy")
        self.assertIn("contents: read", build)
        self.assertNotIn("pages: write", build)
        self.assertNotIn("actions/deploy-pages", build)
        self.assertIn("needs: pages-build", deploy)
        self.assertIn("name: github-pages", deploy)
        self.assertIn(
            "if: github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main' && github.ref_protected && inputs.confirm_deploy == true && vars.ZASI_COCKPIT_API_ORIGIN != ''",
            deploy,
        )
        self.assertIn("  pull_request:\n    branches: [main]", source)

    def test_rollback_drill_does_not_hide_failure_behind_tee(self):
        source = workflow("dr-evidence.yml")
        match = re.search(
            r"      - name: Run bounded rollback restore drill\n        run: \|\n((?:          .*\n)+)",
            source,
        )
        self.assertIsNotNone(match)
        script = "\n".join(line[10:] for line in match[1].splitlines())
        with tempfile.TemporaryDirectory() as directory:
            mock = Path(directory) / "python"
            mock.write_text("#!/bin/sh\nprintf 'fixture failure\\n'\nexit 19\n")
            mock.chmod(0o700)
            env = {
                **os.environ,
                "PATH": directory + os.pathsep + os.environ["PATH"],
                "RUNNER_TEMP": directory,
            }
            result = subprocess.run(
                ["bash", "-e", "-c", script],
                env=env,
                capture_output=True,
                text=True,
                check=False,
                timeout=10,
            )
            self.assertEqual(result.returncode, 19)
            self.assertTrue((Path(directory) / "rollback-drill.json").exists())


if __name__ == "__main__":
    unittest.main()
