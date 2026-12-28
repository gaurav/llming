"""Runs check-installed.sh in throwaway clones, with a throwaway home directory."""

import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "check-installed.sh"
CLAUDE = "settings/claude-code/user-CLAUDE.md"
VIMRC = "settings/vim/vimrc"


class Machine:
    """A clone of a shared origin whose main has two versions of user-CLAUDE.md: old, then new."""

    def __init__(self, tmp_path):
        self.home = tmp_path / "home"
        self.repo = tmp_path / "clone"
        self.origin = tmp_path / "origin.git"
        self.home.mkdir()
        self.env = {
            "PATH": os.environ["PATH"],
            "HOME": str(self.home),
            "GIT_CONFIG_NOSYSTEM": "1",
            **{f"GIT_{who}_{key}": "test" for who in ("AUTHOR", "COMMITTER") for key in ("NAME", "EMAIL")},
        }
        self.run("git", "init", "-q", "--bare", "-b", "main", str(self.origin), cwd=tmp_path)
        self.run("git", "clone", "-q", str(self.origin), str(self.repo), cwd=tmp_path)
        self.run("git", "checkout", "-q", "-B", "main")
        (self.repo / VIMRC).parent.mkdir(parents=True)
        (self.repo / VIMRC).write_text("vimrc\n")
        shutil.copy(SCRIPT, self.repo / "settings")
        self.commit("old\n")
        self.commit("new\n")
        self.run("git", "push", "-q", "origin", "main")
        self.install(".claude/CLAUDE.md", "new\n")
        self.install(".vim/vimrc", "vimrc\n")

    def run(self, *args, cwd=None):
        return subprocess.run(
            args, cwd=cwd or self.repo, env=self.env, check=True, capture_output=True, text=True
        ).stdout

    def commit(self, text):
        path = self.repo / CLAUDE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        self.run("git", "add", "-A")
        self.run("git", "commit", "-q", "-m", text.strip())

    def install(self, name, text):
        path = self.home / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def check(self):
        return self.run("bash", "settings/check-installed.sh")


@pytest.fixture
def machine(tmp_path):
    return Machine(tmp_path)


def test_silent_when_up_to_date(machine):
    assert machine.check() == ""


def test_checked_out_branch_makes_no_difference(machine):
    machine.run("git", "checkout", "-q", "-b", "behind", "main~1")
    assert machine.check() == ""
    machine.install(".claude/CLAUDE.md", "old\n")
    assert "CLAUDE.md is out of date" in machine.check()


def test_fetches_before_comparing(machine):
    machine.commit("newer\n")
    machine.run("git", "push", "-q", "origin", "main")
    machine.run("git", "update-ref", "refs/remotes/origin/main", "main~1")
    assert "CLAUDE.md is out of date" in machine.check()


def test_failed_fetch_is_reported_and_the_check_still_runs(machine):
    machine.run("git", "remote", "set-url", "origin", str(machine.home / "nowhere"))
    machine.install(".claude/CLAUDE.md", "old\n")
    output = machine.check()
    assert "Couldn't fetch" in output
    assert "CLAUDE.md is out of date" in output


def test_gives_up_on_a_fetch_that_hangs(machine, tmp_path):
    # As when a locked password manager's SSH agent never answers a request to sign.
    ssh, pid = tmp_path / "ssh", tmp_path / "pid"
    ssh.write_text(f"#!/bin/sh\necho $$ > '{pid}'\nexec sleep 20\n")
    ssh.chmod(0o755)
    machine.run("git", "remote", "set-url", "origin", "ssh://example.invalid/repo")
    machine.env |= {"GIT_SSH_COMMAND": str(ssh), "CHECK_INSTALLED_FETCH_LIMIT": "2"}
    started = time.monotonic()
    assert "Couldn't fetch" in machine.check()
    assert time.monotonic() - started < 10
    with pytest.raises(ProcessLookupError):  # ssh is stopped too, not left waiting
        for _ in range(20):
            os.kill(int(pid.read_text()), 0)
            time.sleep(0.1)


def test_leaves_tags_alone(machine):
    # settings/git/gitconfig turns these on; the remote's own setting outranks fetch.pruneTags.
    for key in ("fetch.prune", "fetch.pruneTags", "remote.origin.pruneTags"):
        machine.run("git", "config", key, "true")
    machine.run("git", "tag", "unpushed")
    machine.run("git", "tag", "elsewhere")
    machine.run("git", "push", "-q", "origin", "elsewhere")
    machine.run("git", "tag", "-d", "elsewhere")
    assert machine.check() == ""
    assert machine.run("git", "tag").split() == ["unpushed"]


def test_names_the_branch_an_installed_version_came_from(machine):
    machine.run("git", "checkout", "-q", "-b", "feature")
    machine.commit("from feature\n")
    machine.run("git", "checkout", "-q", "main")
    machine.install(".claude/CLAUDE.md", "from feature\n")
    output = machine.check()
    assert "isn't in origin/main (it is on: feature)" in output
    assert machine.run("git", "rev-parse", "--short", "feature").strip() in output


def test_uncommitted_change_in_the_checkout(machine):
    (machine.repo / CLAUDE).write_text("draft\n")
    machine.install(".claude/CLAUDE.md", "draft\n")
    assert "uncommitted changes" in machine.check()


def test_edit_made_on_the_machine_even_if_stashed(machine):
    (machine.repo / CLAUDE).write_text("edited\n")
    machine.run("git", "stash", "-q")
    machine.install(".claude/CLAUDE.md", "edited\n")
    assert "CLAUDE.md was edited on this machine" in machine.check()


def test_missing_claude_md_is_reported_but_a_missing_vimrc_is_not(machine):
    shutil.rmtree(machine.home)
    machine.home.mkdir()
    output = machine.check()
    assert "CLAUDE.md is missing" in output
    assert "vim" not in output


def test_checks_the_vimrc_vim_loads(machine):
    machine.install(".config/vim/vimrc", "other\n")
    assert machine.check() == ""  # hidden by ~/.vim/vimrc, which matches
    (machine.home / ".vim/vimrc").unlink()
    assert "/.config/vim/vimrc was edited on this machine" in machine.check()
    machine.install(".vimrc", "stray\n")
    assert "/.vimrc was edited on this machine" in machine.check()


def test_stray_vimrc_hiding_the_installed_one(machine):
    machine.install(".vimrc", "stray\n")
    output = machine.check()
    assert "/.vimrc hides" in output
    assert "edited" not in output  # the installed copy matches, and the stray isn't a copy
    machine.install(".vim/vimrc", "changed\n")
    output = machine.check()
    assert "/.vimrc hides" in output
    assert "/.vim/vimrc was edited on this machine" in output


def test_vimrc_linked_to_the_installed_one_hides_nothing(machine):
    (machine.home / ".vimrc").symlink_to(machine.home / ".vim/vimrc")
    assert machine.check() == ""
