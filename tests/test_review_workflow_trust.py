import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / ".github" / "workflows"


class ReviewWorkflowTrustTests(unittest.TestCase):
    def test_review_workflow_is_read_only_and_does_not_execute_candidate(self):
        source = (ROOT / "automated-audit-review-approve.yml").read_text()
        for forbidden in ("secrets.", "pull-requests: write", "issues: write",
                          "contents: write", "actions/checkout", "gh pr review",
                          "post-review-comment.sh", "refs/pull/"):
            self.assertNotIn(forbidden, source)
        self.assertIn("pull-requests: read", source)
        self.assertIn("github.ref == 'refs/heads/main' && github.ref_protected", source)
        self.assertIn("GH_TOKEN: ${{ github.token }}", source)
        self.assertIn("gh api", source)
        self.assertIn("Manual independent review", source)

    def test_auto_fix_has_no_privileged_inputs_or_secrets(self):
        source = (ROOT / "auto-fix-open-prs.yml").read_text()
        for forbidden in ("secrets.", "pull-requests: write", "issues: write",
                          "contents: write", "refs/pull/", "pr_number:",
                          "git config", "git push"):
            self.assertNotIn(forbidden, source)
        self.assertIn("persist-credentials: false", source)
        self.assertIn("github.ref == 'refs/heads/main' && github.ref_protected", source)


if __name__ == "__main__":
    unittest.main()
