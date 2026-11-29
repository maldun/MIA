"""tools/hooks/post-merge-living-mvp (G-V4 T-LIVE-01, D-751 (3)): the living MVP is refreshed after a local merge of a goal/v4.* branch into goal/v4,
not after a pull and not on another branch. A throw-away repository with the hook installed and a stand-in deploy/deploy-current.sh that only
writes down its argument.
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
STAND_IN = '#!/bin/bash\necho "$1" >> "$CALLED"\n'


class PostMergeHook(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.called = os.path.join(self.tmp, "called")
        self.env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
                    "CALLED": self.called, "XDG_STATE_HOME": os.path.join(self.tmp, "state")}
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(os.path.join(self.repo, "deploy"))
        with open(os.path.join(self.repo, "deploy", "deploy-current.sh"), "w") as fp:
            fp.write(STAND_IN)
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
        # Then: the refresh got the new head
        self.assertEqual(self.calls(), [self.git("rev-parse", "HEAD")])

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


if __name__ == "__main__":
    unittest.main()
