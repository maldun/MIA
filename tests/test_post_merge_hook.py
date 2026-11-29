"""tools/hooks/post-merge-living-mvp (G-V4 T-LIVE-01, D-751 (3)): the living MVP is refreshed after a local merge of a goal/v4.* branch into goal/v4,
not after a pull and not on another branch; after a successful refresh the hook commits the record alone, with the guards of D-752. A
throw-away repository with the hook installed and a stand-in deploy/deploy-current.sh that writes down its argument and the record.
Run with: python tests/test_post_merge_hook.py
"""
import os
import shutil
import subprocess
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(os.path.dirname(HERE), "tools", "hooks", "post-merge-living-mvp")
RECORD = "specs/mia/deployment/current-state.md"
STAND_IN = """#!/bin/bash
echo "$1" >> "$CALLED"
cd "$(dirname "$0")/.."
[ -z "$STAGE_OTHER" ] || { echo x > other.txt; git add other.txt; }
[ -z "$DIRTY_OTHER" ] || echo changed >> deploy/deploy-current.sh
[ -z "$LOCK_INDEX" ] || { touch "$(git rev-parse --git-path index.lock)"; (sleep 1; rm -f "$(git rev-parse --git-path index.lock)") & }
echo "running dev+${1:0:8}" > specs/mia/deployment/current-state.md
exit "${EXIT:-0}"
"""


class PostMergeHook(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.called = os.path.join(self.tmp, "called")
        self.env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
                    "CALLED": self.called, "XDG_STATE_HOME": os.path.join(self.tmp, "state")}
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(os.path.join(self.repo, "deploy"))
        os.makedirs(os.path.join(self.repo, os.path.dirname(RECORD)))
        with open(os.path.join(self.repo, "deploy", "deploy-current.sh"), "w") as fp:
            fp.write(STAND_IN)
        with open(os.path.join(self.repo, RECORD), "w") as fp:
            fp.write("nothing yet\n")
        self.git("init", "-q", "-b", "goal/v4")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        shutil.copy(HOOK, os.path.join(self.repo, ".git", "hooks", "post-merge"))

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, env=self.env, check=True, capture_output=True, text=True).stdout.strip()

    def branch_with_commit(self, name, base="goal/v4"):
        self.git("checkout", "-q", "-b", name, base)
        self.git("commit", "-q", "--allow-empty", "-m", "work on " + name)
        self.git("checkout", "-q", "goal/v4")

    def hook_log(self):
        """the hook's log once the background part has ended (it says what happened to the record)"""
        path = os.path.join(self.tmp, "state", "mia-live", "post-merge.log")
        for _ in range(100):
            if os.path.exists(path):
                with open(path) as fp:
                    text = fp.read()
                if "record " in text or "refresh failed" in text:
                    return text
            time.sleep(0.1)
        return ""

    def merge_goal_branch(self):
        self.branch_with_commit("goal/v4.edit")
        self.git("merge", "-q", "--no-ff", "-m", "merge", "goal/v4.edit")
        return self.git("rev-parse", "HEAD")

    def calls(self):
        for _ in range(50):          # the hook starts the refresh in the background
            if os.path.exists(self.called):
                break
            time.sleep(0.1)
        if not os.path.exists(self.called):
            return []
        with open(self.called) as fp:
            return fp.read().split()

    def test_local_merge_of_a_goal_branch_refreshes(self):
        """A local merge of goal/v4.* into goal/v4 starts deploy-current.sh with the merged head.

        Example: git merge --no-ff goal/v4.edit on goal/v4 -> deploy-current.sh <new head>.
        """
        # Given: a goal branch with a commit
        self.branch_with_commit("goal/v4.edit")
        # When: it is merged locally
        self.git("merge", "-q", "--no-ff", "-m", "merge", "goal/v4.edit")
        merged = self.git("rev-parse", "HEAD")
        # Then: the refresh got the merged head (the record's commit may follow it)
        self.assertEqual(self.calls(), [merged])

    def test_pull_does_not_refresh(self):
        """A merge that comes from a pull does not refresh.

        Example: git pull of a clone's goal/v4 -> no call.
        """
        # Given: a second clone whose goal/v4 moved on
        other = os.path.join(self.tmp, "other")
        self.git("clone", "-q", "-b", "goal/v4", self.repo, other, cwd=self.tmp)
        self.git("commit", "-q", "--allow-empty", "-m", "elsewhere", cwd=other)
        self.git("commit", "-q", "--allow-empty", "-m", "here")
        # When: it is pulled
        self.git("pull", "-q", "--no-rebase", "--no-edit", other, "goal/v4")
        # Then: no refresh
        self.assertEqual(self.calls(), [])

    def test_other_branches_do_not_refresh(self):
        """A merge of another branch, or a merge on another branch, does not refresh.

        Example: git merge fix/x on goal/v4 -> no call; git merge goal/v4.edit on goal/v4.view -> no call.
        """
        # Given: a fix branch and two goal branches
        self.branch_with_commit("fix/x")
        self.branch_with_commit("goal/v4.edit")
        self.git("checkout", "-q", "-b", "goal/v4.view")
        # When: merged where the hook must stay quiet
        self.git("merge", "-q", "--no-ff", "-m", "merge", "goal/v4.edit")
        self.git("checkout", "-q", "goal/v4")
        self.git("merge", "-q", "--no-ff", "-m", "merge", "fix/x")
        # Then: no refresh
        self.assertEqual(self.calls(), [])


    def test_record_committed_alone(self):
        """After a successful refresh the record is committed on goal/v4, that one path, with the fixed message (D-752).

        Example: merge -> commit "docs: living MVP refreshed to dev+<head>" touching only current-state.md.
        """
        # Given / When: a local merge of a goal branch, the refresh succeeds
        head = self.merge_goal_branch()
        # Then: one more commit, the record alone
        self.assertIn("record committed", self.hook_log())
        self.assertEqual(self.git("log", "-1", "--format=%s"), "docs: living MVP refreshed to dev+" + head[:8])
        self.assertEqual(self.git("show", "--name-only", "--format=", "HEAD"), RECORD)
        self.assertEqual(self.git("rev-parse", "HEAD~1"), head)

    def test_record_not_committed_when_others_are_staged(self):
        """Other staged changes leave the record uncommitted, and the log says why (D-752).

        Example: other.txt staged during the refresh -> no commit, "other changes are staged".
        """
        # Given: something else is staged while the refresh runs
        self.env["STAGE_OTHER"] = "1"
        # When: a local merge
        head = self.merge_goal_branch()
        # Then: no commit of the record
        self.assertIn("other changes are staged", self.hook_log())
        self.assertEqual(self.git("rev-parse", "HEAD"), head)

    def test_unstaged_changes_stay_out_of_the_commit(self):
        """A changed file that is not staged stays out of the record's commit (D-752: that one path only).

        Example: deploy/deploy-current.sh changed in the worktree -> the commit holds the record alone, the change is still there.
        """
        # Given: another tracked file changes while the refresh runs
        self.env["DIRTY_OTHER"] = "1"
        # When: a local merge
        self.merge_goal_branch()
        # Then: the record alone is committed, the other change stays in the worktree
        self.assertIn("record committed", self.hook_log())
        self.assertEqual(self.git("show", "--name-only", "--format=", "HEAD"), RECORD)
        self.assertEqual(self.git("diff", "--name-only"), "deploy/deploy-current.sh")

    def test_record_not_committed_after_a_failed_refresh(self):
        """A failed refresh commits nothing.

        Example: deploy-current.sh exits 1 -> "refresh failed", HEAD unchanged.
        """
        # Given: the refresh fails
        self.env["EXIT"] = "1"
        # When: a local merge
        head = self.merge_goal_branch()
        # Then: no commit
        self.assertIn("refresh failed", self.hook_log())
        self.assertEqual(self.git("rev-parse", "HEAD"), head)

    def test_record_waits_for_the_index_lock(self):
        """A short index.lock of another git command is waited for (D-752).

        Example: index.lock for one second -> the record is committed afterwards.
        """
        # Given: the index is locked for a moment
        self.env["LOCK_INDEX"] = "1"
        # When: a local merge
        head = self.merge_goal_branch()
        # Then: the record is committed after the lock is gone
        self.assertIn("record committed", self.hook_log())
        self.assertEqual(self.git("rev-parse", "HEAD~1"), head)


if __name__ == "__main__":
    unittest.main()
