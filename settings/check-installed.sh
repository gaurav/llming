#!/usr/bin/env bash
# Reports when this machine's ~/.claude/CLAUDE.md or vimrc isn't the version on origin/main, and
# where the installed version came from. Prints nothing when both are up to date.
#
# Usage: bash settings/check-installed.sh
#
# It changes nothing but the remote-tracking refs, which it fetches first. It exits 0 whatever it
# finds: a difference is a question for the user, not a failure.
#
# It compares with origin/main, never with the checkout. On a branch cut before a change to one of
# these files, an outdated installed copy matches the checkout, and an up-to-date one doesn't.

cd "$(dirname "$0")/.." || exit 1

# --no-prune-tags because settings/git/gitconfig turns fetch.pruneTags on, which would delete every
# tag here that hasn't been pushed. --no-tags so that it doesn't add any either.
#
# Without a time limit, this could hold up the session that is running it. ssh's ConnectTimeout stops
# a connection that never opens, but not one that drops later, nor a locked password manager's SSH
# agent that waits to be unlocked before it signs. So within_limit stops the whole fetch. It is Perl
# because not every macOS has `timeout`. The fetch gets its own process group so that its ssh is
# stopped with it, and that group can't read from the terminal, hence GIT_TERMINAL_PROMPT=0.
within_limit() {  # <seconds> <command...>
  perl -e '
    my $limit = shift;
    defined(my $pid = fork) or exit 1;
    if (!$pid) { setpgrp; exec @ARGV or exit 127 }
    $SIG{$_} = sub { kill TERM => -$pid } for qw(ALRM INT TERM HUP);
    alarm $limit;
    waitpid $pid, 0;
    exit($? ? 1 : 0);
  ' "$@"
}
ssh="${GIT_SSH_COMMAND:-$(git config core.sshCommand || echo ssh)}"
if ! GIT_SSH_COMMAND="$ssh -o ConnectTimeout=10 -o BatchMode=yes" GIT_TERMINAL_PROMPT=0 \
  within_limit "${CHECK_INSTALLED_FETCH_LIMIT:-30}" \
  git fetch --quiet --no-tags --no-prune-tags origin 2>/dev/null; then
  echo "Couldn't fetch from origin, so this compares with origin/main as last fetched."
fi
if ! git rev-parse --quiet --verify origin/main >/dev/null; then
  echo "There is no origin/main here to compare with."
  exit 1
fi

# The commit that introduced a version of a file: <blob> <repo file> <revisions...>
# -m looks inside merges too, for a version that only a conflict resolution created. The log also
# lists the commit that replaced the version, so take the oldest.
introduced_by() {
  local blob=$1 file=$2
  shift 2
  git log -m --topo-order --format=%h --find-object="$blob" "$@" -- "$file" | tail -1
}

check() {  # <repo file> <installed file>
  local file=$1 installed=$2 blob commit branches
  git show "origin/main:$file" | cmp -s - "$installed" && return

  blob=$(git hash-object "$installed")
  if commit=$(introduced_by "$blob" "$file" origin/main) && [ -n "$commit" ]; then
    echo "$installed is out of date: it is $file as of $commit, and origin/main has a newer one."
  # Not --all, which would count a stash as a commit.
  elif commit=$(introduced_by "$blob" "$file" HEAD --branches --remotes) && [ -n "$commit" ]; then
    branches=$(git for-each-ref --contains "$commit" --format='%(refname:short)' \
      refs/heads refs/remotes | head -3 | paste -sd ' ' -)
    echo "$installed is $file as of $commit, which isn't in origin/main (it is on: $branches)."
  elif cmp -s "$file" "$installed"; then
    echo "$installed matches this checkout's $file, which has uncommitted changes."
  else
    echo "$installed was edited on this machine: no commit has this version of $file."
  fi
}

if [ -e ~/.claude/CLAUDE.md ]; then
  check settings/claude-code/user-CLAUDE.md ~/.claude/CLAUDE.md
else
  echo "$HOME/.claude/CLAUDE.md is missing: settings/claude-code/user-CLAUDE.md isn't installed."
fi

# Vim loads only the first of these that exists. ~/.vim/vimrc is where settings/vim/README.md
# installs ours, so a ~/.vimrc beside it is a stray that hides it, not an edited copy: say so, and
# compare the installed one. A machine with none of them has no config to compare.
if [ -e ~/.vimrc ] && [ -e ~/.vim/vimrc ] && ! [ ~/.vimrc -ef ~/.vim/vimrc ]; then
  echo "$HOME/.vimrc hides $HOME/.vim/vimrc: Vim loads only the first."
  check settings/vim/vimrc ~/.vim/vimrc
else
  for vimrc in ~/.vimrc ~/.vim/vimrc "${XDG_CONFIG_HOME:-$HOME/.config}/vim/vimrc"; do
    if [ -e "$vimrc" ]; then
      check settings/vim/vimrc "$vimrc"
      break
    fi
  done
fi
