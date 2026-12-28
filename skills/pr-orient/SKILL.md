---
name: pr-orient
description: Get oriented on an existing pull request or branch before working on it — fetch, bring the local base branch up to date, merge the base into the branch so the PR is mergeable again, push that merge, gather the PR's state (CI, review threads, open checkboxes, stale description), then run a code review and rank what to do next. Use when the user says "/pr-orient", "orient me on this PR", "catch this branch up with main", "get this PR mergeable", starts a session on an existing branch or PR, or names a PR to work on next ("/pr-orient 62", "let's work on PR 62 next"), switching to it first. Pass --no-review to stop after the setup and orientation report.
---

# pr-orient

Picking up a branch means the same few things every time: update the base branch, merge it in so
the PR on GitHub is mergeable, find out what state the PR is in, and review the work to decide what
to do next. This skill does those in order and ends with a ranked list of next steps.

The goal is to be **in sync with the PR on GitHub**, so pushing the merge is part of the job and
needs no further permission. Nothing else in this skill changes the PR: no description edits, no
replies to threads, no fixes from the review. Those are what the next-steps list hands on to.

Arguments, all optional: a PR number, URL or branch (default: the current branch); `--no-review`
to stop after step 5; and a review level (`low`, `medium`, `high`, …) to pass through to
`code-review` in step 6.

## Step 0 — Identify the PR and check it's safe to start

```bash
git status --porcelain
git worktree list
git remote -v
gh repo view --json parent -q '.parent | if . then .owner.login + "/" + .name else empty end'
gh pr view <target> --repo <base repo> --json number,url,state,isDraft,author,baseRefName,headRefName,headRepository,headRepositoryOwner,isCrossRepository,maintainerCanModify,mergeable,mergeStateStatus,reviewDecision,closingIssuesReferences
gh api user --jq .login
gh pr checks <number> --repo <base repo>   # CI on the head now, before step 4's push replaces it
```

**The base repo** (`<base repo>`, as `owner/name`) is the parent the `gh repo view` line prints on a
fork checkout, and this repo when it exits 0 and prints nothing. If it fails, stop: that is an
error, not an answer. Pass `--repo <base repo>` to every `gh pr`
call in this skill: without it, `gh` answers for the clone's default repo, which on a fork checkout
is the fork, and either fails or returns a different PR with the same number. `gh api` has no
`--repo`, so the GraphQL query in step 5 takes its owner and repo from `<base repo>` too.

**What to pass as `<target>`.** With `--repo`, `gh pr view` needs an argument. A PR number or URL
goes in as it is. For a branch (the one named, or `git branch --show-current` when no target was
given), try these in order until one finds a PR:

1. `<fork owner>:<branch>`, on a fork checkout. `gh` finds a fork's PR only in this form: the bare
   name fails, or returns a PR from a branch of the same name in the base repo.
2. `<branch>`. A PR within one repo is found only by the bare name, never with an owner.
3. The branch it tracks, when that has another name. This finds the PR of a branch checked out as
   `<owner>-<branch>` (below). `git config branch.<branch>.merge` prints it. For
   `refs/heads/<name>`, pass `<name>`, with `<owner>:` in front if
   `git config branch.<branch>.remote` is a fork. For `refs/pull/<n>/head`, pass `<n>`. Skip the
   base repo's default branch: that is only what the branch was cut from.

Keep the `gh pr checks` output for step 5. Once step 4 pushes, `gh pr checks` reports the new head,
where every check is pending, and the old head's failures can't be read from it any more. It exits
non-zero when a check is failing (1), when one is pending (8) and when the head has no checks at
all, which here are answers, not errors.

Stop and ask, saying which of these you found, when:

- **The tree has changes you didn't make.** A merge on top of someone's uncommitted work mixes the
  two. Don't stash it.
- **The PR is closed or merged.** `gh pr view` happily returns a merged PR for its old branch, and
  pushing a merge into it adds commits nothing will ever merge.
- **You are on the default branch,** with no PR and no target named. There is nothing to merge in.

**Switching to the target.** A target that isn't the current branch means "work on that one next",
so switch this checkout to the PR's head in step 1 rather than stopping. Fetch first, target or not,
since everything below reads the remote-tracking refs:

```bash
git fetch --prune --all
```

It has to cover every remote. On a fork checkout the branch you are leaving was probably pushed to
`origin` while `<remote>` (defined below) is `upstream`, and a stale ref for a branch already
deleted on GitHub would vouch for commits that are now only on this computer. If a remote can't be
fetched, say which: its refs can't be trusted for the checks below.

**In a narrow clone, fetch each branch by name as well.** A clone made with `--single-branch`, which
`--depth` implies, only fetches one branch: `git config --get-all remote.<remote>.fetch` names it
instead of printing `refs/heads/*`. A missing ref there doesn't mean the branch is gone. So for
`<head ref>`, `<remote>/<base>` and the branch you are leaving, ask the remote:

```bash
git ls-remote <remote> refs/heads/<name>                              # empty: really gone
git fetch <remote> +refs/heads/<name>:refs/remotes/<remote>/<name>    # if it was listed
git update-ref -d refs/remotes/<remote>/<name>                        # if it wasn't
```

Do this even for a ref that exists, and again wherever this skill fetches: `git fetch --prune`
neither updates nor removes a ref fetched this way, so it goes stale without a sign. If you put the
name in a shell variable, write `${name}`: zsh reads the `:r` in `$name:refs/...` as a modifier.

Then find `<local branch>`, the PR's branch in this clone. A local branch is the PR's when either:

- **It has the name this skill would give it:** `headRefName` for a PR within one repo, whatever its
  upstream, or `<headRepositoryOwner.login>-<headRefName>` for a PR from a fork
  (`isCrossRepository`). Within one repo the upstream proves nothing: `git checkout -b feat
  origin/main` leaves the PR's own branch tracking `origin/main`. A fork's `headRefName` is often
  `main`, and under its own name step 1 would switch to your local `main` and fast-forward it onto
  the fork's commits.
- **It tracks the PR's head under another name,** as `gh pr checkout` and some worktree setups leave
  it. List the candidates (for a fork with no remote here yet, add one first, asking as below):

  ```bash
  git config --get-regexp '^branch\..*\.merge$' |
    awk '$2 == "refs/heads/<headRefName>" || $2 == "refs/pull/<number>/head" {print $1}' |
    while read -r k; do
      b=${k#branch.}; b=${b%.merge}
      echo "$b remote=$(git config "branch.$b.remote") ahead=$(git rev-list --count "<head ref>..refs/heads/$b")"
    done
  ```

  A `refs/heads/` candidate counts only if its remote is the head repo, by remote name or by URL.
  This reads the config rather than `@{u}` because `gh pr checkout` records a fork that has no
  remote here by its URL, and `@{u}` then fails although the branch does track the PR.

**A branch stacked on the PR's looks the same.** `git checkout -b child origin/parent` leaves
`child` tracking `parent`, and step 4 would push `child`'s commits into `parent`'s PR. So when a
candidate is `ahead` of `<head ref>` by any commits, and isn't named `headRefName`,
`<headRepositoryOwner.login>-<headRefName>` or `<headRepositoryOwner.login>/<headRefName>`, ask
whether it is the PR's branch under another name or a separate branch on top of it. Leave it out if
it is separate. Ask this about the current branch too, even when no target was given: if it turns
out to be separate, the PR found is its parent's, and it has no PR of its own. If its commits are
also on no remote (the check below), say so in the same question: a separate branch then has to be
pushed before the run can leave it.

If the current branch is the PR's by either test, and the question above didn't rule it out, it is
the target, and there is nothing to switch.
Otherwise take the branch with the skill's own name, then one that tracks the head. If several track
it, ask which. If there is none, step 1 creates one under the skill's own name.

With no target and no PR, the current branch is the target. A branch named as the target with no PR
has no `headRefName`, so `<local branch>` is the branch named. If no local branch has that name,
look for it on the remotes, as below.

Switch in place, not into a new worktree: the work that follows happens in this checkout, and a
branch another worktree holds can't be checked out here. First check that leaving the current
branch can't strand or mix up work. Each command below prints nothing when that check passes; the
`for` loop and the `grep` also exit non-zero then, which is the passing case, not an error:

```bash
git log --oneline HEAD --not --remotes       # commits that are on no remote
git status --porcelain
for f in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD sequencer rebase-merge rebase-apply BISECT_LOG; do
  test -e "$(git rev-parse --git-path "$f")" && echo "in progress: $f"
done
git worktree list --porcelain | grep -x -B2 "branch refs/heads/<local branch>"
```

**A branch with no PR that isn't local** is looked for on the remotes themselves, since a narrow
clone has no ref for it:

```bash
for r in $(git remote); do git ls-remote "$r" "refs/heads/<branch>" | sed "s|^|$r |"; done
```

It exits 0 whether or not anything matches, so read its output, not its status. One match is the
`<head ref>` that step 1 tracks, `<that remote>/<branch>`: fetch it by name, as above, if it has no
ref here. Run the candidate lookup above with it, the branch's name standing in for `<headRefName>`:
a local branch that already tracks it under another name is `<local branch>`, as for a PR. With more
than one match, ask which. With none, stop: there is no such branch. Say that the fetch was the only
thing that changed anything, and name any remote branch with a similar name, since a typo is the
likeliest cause.

If any check fails, **stop the run** and say which one. Don't fall back to orienting the current
branch instead: the user asked about the target.

- **Commits on no remote.** They would exist only on this computer once you leave. List them (the
  `git log` above), so the user can decide. This catches commits ahead of the upstream, a branch
  never pushed and an upstream pointing somewhere else. Being behind the remote is fine: switching
  away loses nothing. If the branch looks finished, say it may have been squash-merged and its
  remote branch deleted, which also leaves its commits on no remote.
- **The tree isn't clean.** Before a switch this counts every change, your own and untracked files
  included, since they would all follow the switch. It goes beyond the "changes you didn't make"
  stop above, which is about merging on top of them.
- **A merge, rebase, cherry-pick, revert or bisect is in progress.** A clean `git status
  --porcelain` doesn't show these. `--git-path` finds them in a linked worktree too. `sequencer`
  is what catches a multi-commit cherry-pick or revert paused between commits: once a conflict in
  one is resolved and committed, `CHERRY_PICK_HEAD` is gone and only `sequencer` remains.
- **Another worktree has `<local branch>` checked out.** The `grep` prints its directory, two lines
  up. Name it and suggest running `/pr-orient` there, or removing that worktree once it is clean
  and pushed and then running this again.

Two things change step 4's push, without stopping here:

- **Someone else's PR** (`author.login` isn't the user's login). Ask before pushing to their branch,
  unless the user's instructions or memory already allow pushes to that person's PRs.
- **A PR from a fork** (`isCrossRepository`). The head lives on the fork, not the base repo.
  Pushing needs `maintainerCanModify`, and fetching needs a remote for the fork, so ask before
  adding one.

**Merge the PR's `baseRefName`, not the default branch.** A PR stacked on another PR has that PR's
branch as its base, and merging `main` into it would drag in everything the lower PR hasn't merged
yet. Below:

- `<base>` is `baseRefName`, and `<remote>` is the remote whose URL (in `git remote -v`) is the base
  repo, usually `origin`.
- `<head remote>` is the remote whose URL is the head repo, `headRepositoryOwner.login` /
  `headRepository.name`. For a PR within one repo it is `<remote>`. For a fork it is the fork's
  remote: `origin` when the fork is your clone and the base is `upstream`, say.
- `<head ref>` is `<head remote>/<headRefName>`, the PR's head as GitHub has it. Steps 1 and 4
  name it explicitly rather than trusting `@{u}`, because a branch made with `git checkout -b feat
  origin/main`, as some worktree setups do, has `origin/main` as its upstream.

**No PR for the branch?** `gh pr view` says so with `no pull requests found for branch`, and only
that answer, to every form of the name above, means it. Any other failure (authentication, the
network, a PR number that doesn't exist) is an error: stop and report it, rather than carrying on as
if the branch had no PR. With no PR, skip `gh pr checks`, which needs a number. Merge the default
branch, run steps 1–3 and the checks in step 4, but don't push: without a PR, nothing says the
branch is meant to be on GitHub at all. Say so in the report.

## Step 1 — Fetch, and catch up with the PR's head

```bash
git rev-parse HEAD                                 # note it as <start>, before anything moves HEAD
git fetch --prune <remote>                         # and <head remote>, if it differs
```

The fetch repeats step 0's on purpose: a fork's remote may have been added since, and step 4 sends a
rejected push back to here.

Shell variables don't survive between commands, so write `<start>` down and substitute it
literally. Step 4 diffs against it. When step 0 decided to switch, `<start>` is the branch you are
leaving, so step 4's lockfile check also covers the difference between the two branches.

**Switch now, if step 0 decided to,** after the fetch so `<head ref>` exists. Note the branch you
are leaving (`git branch --show-current`) as `<from>`. On a detached HEAD that prints nothing: use
`<start>` as `<from>`, and `git switch --detach <start>` wherever `git switch <from>` appears below.

```bash
git show-ref --verify --quiet refs/heads/<local branch>                       # does it exist?
git switch --no-overwrite-ignore <local branch>                               # if it does
git switch --no-overwrite-ignore -c <local branch> --no-track <head ref>      # if it doesn't
```

The checks below then catch an existing branch up, or stop on divergence. Without
`--no-overwrite-ignore`, a gitignored file here that the target branch tracks is replaced with no
warning, and `git status --porcelain` never listed it. If git refuses because of one, stop and name
the file (git calls it "untracked"), and say that nothing was switched: it may be the only copy.

`--no-track` because `--track` fails in a narrow clone, and fails late: no branch is made, but the
PR's files are left staged on `<from>`. The upstream is set below instead.

**Every stop after the switch says so.** Whatever stops the run from here on, in this step or a
later one, begin by naming `<from>` and the branch now checked out, and offer `git switch <from>` to
go back. If the stop leaves a merge in progress in this checkout (a signing failure, a conflict
needing a decision), offer `git merge --abort && git switch <from>` instead: `git switch` refuses
while a merge is in progress. A run that stops never reaches step 5's report, which is otherwise the
only place the switch is mentioned. A user who thinks they are still on `<from>` will commit to the
wrong branch, and in a checkout that something reads live, the switch has also changed what every
other session sees. Don't switch back yourself: the stop is usually a question about the target
branch, which is easiest to answer from it.

```bash
git rev-parse --abbrev-ref @{u}                    # should print <head ref>
git rev-list --left-right --count HEAD...<head ref>    # prints "<ours> <theirs>"
```

- `0 0`: in sync.
- Only `<theirs>`: someone pushed (a reviewer, Copilot, another machine). Fast-forward with
  `git merge --ff-only --no-overwrite-ignore <head ref>` before merging the base, so the merge is
  built on what GitHub has. A refusal over an ignored file is a stop, as for the switch.
- Only `<ours>`: local commits not yet pushed. Fine, because step 4's push carries them, but list
  them in the report so the user knows they're going up.
- Both: diverged. Stop and ask: reconciling two histories is the user's decision, not a setup
  step.
- `<head ref>` is unknown after the fetch, and `git ls-remote` doesn't list the branch either (see
  step 0): the PR's branch is gone from its remote. Stop and ask.

The upstream only matters for what plain `git pull` and `git push` do later, since this skill never
reads it:

- **Unset** (`fatal: no upstream configured`), as on a branch just created: set it with
  `git branch -u <head ref>`. In a narrow clone that fails too. Say in the report that the branch
  has no upstream because of how the repo was cloned, and that
  `git remote set-branches <head remote> '*'` followed by a fetch widens it.
- **`not stored as a remote-tracking branch`:** the branch tracks a URL or a ref with no local copy,
  which works. Leave it.
- **Something else:** leave it, but put it in the report and offer that command. Changing where the
  user's own pushes go is their call.

With no PR, `<head ref>` is the branch's upstream: the remote branch step 0 found, if it had to
look, and otherwise `@{u}`. Run the checks above against it. If the branch has no upstream, it has
never been pushed, and there is nothing to catch up with.

## Step 2 — Bring the local base branch up to date

Merging `<remote>/<base>` is what matters, and that is already current after step 1. Updating the
local `<base>` too just saves the user from doing it later. Only ever fast-forward it:

```bash
git worktree list --porcelain | grep -x "branch refs/heads/<base>"   # is it checked out anywhere?
```

- **Not checked out anywhere:** `git fetch <remote> <base>:<base>`. Git refuses a non-fast-forward,
  so a local `<base>` with commits of its own is left alone. If that happens, report it.
- **Checked out in a worktree with a clean tree:** `git -C <that worktree> merge --ff-only
  <remote>/<base>`.
- **Checked out with local changes:** leave it, and say so.

## Step 3 — Preview, then merge the base

**First, check that `<base>` hasn't already done this PR's job.** The longer a PR has waited, the
likelier that another one did the same work, and then resolving its conflicts is wasted. A closed
issue is the cheapest sign. This lists the issues the PR closes that are already closed, and the PRs
that closed them:

```bash
gh pr view <number> --repo <base repo> --json closingIssuesReferences \
    --jq '.closingIssuesReferences[].url' |
  while read -r issue; do
    gh issue view "$issue" --json url,state,stateReason,closedByPullRequestsReferences --jq '
      select(.state == "CLOSED")
      | [.url, .stateReason, (.closedByPullRequestsReferences[].url)] | join(" ")'
  done
```

It prints nothing for a PR with no such issue. The list can include this PR itself, so ignore that
one. Conflicts are the other sign: below, look for an incoming PR on the conflicted files whose
title describes what this one does.

Neither is proof, since a PR can close an issue and leave part of it undone. Read the other PR, and
compare what this one adds with what `<base>` has now. If this PR still adds something substantial,
carry on, and say in the report which part is still needed. If little or nothing is left, **stop
before merging**, or run `git merge --abort` if you had started. Say what `<base>` already covers,
list anything this PR has that it doesn't, and recommend closing this PR with a comment naming the
one that replaced it, with the leftovers on a new branch from `<remote>/<base>`. Closing it is the
user's call.

```bash
git merge-base --is-ancestor <remote>/<base> HEAD && echo "already contains <base>"
git rev-list --count HEAD..<remote>/<base>                      # how far behind
git merge-tree --write-tree --name-only HEAD <remote>/<base>    # exit 1 = conflicts
```

**Already contains `<base>`?** Then there is nothing to merge. Say so, skip the rest of this step,
and go on to step 4 with no `<merge>`: steps 5 and 6 skip whatever reads it.

`merge-tree` changes nothing. Its first line is a tree id. The conflicted files follow, up to a
blank line, then git's messages. Report the count behind and the conflicted files before merging.

Find the incoming PRs that touched the conflicted files (squash merges carry `(#N)` in the
subject):

```bash
git log --first-parent --format='%h %s' HEAD..<remote>/<base> -- <conflicted files>
```

**Check that the merge won't replace an ignored file.** `git merge` honours `--no-overwrite-ignore`
only when it fast-forwards. A real merge overwrites a gitignored file that the base now tracks,
without a warning, so look first:

```bash
comm -12 <(git diff --name-only --no-renames --diff-filter=A HEAD <remote>/<base> | sort) \
         <(git ls-files --others --ignored --exclude-standard | sort)
```

It prints nothing when the merge is safe. If it names a file, stop and list it, so the user can move
it away first.

Merge with a message naming the PRs that actually caused the conflicts (at most three, so it fits
on one line), in this form:

```text
Merge main, now with #1309 and #1421, into claude/orphanet-mondo-non-rare
```

With no conflicts, name the incoming PR most relevant to this branch, or just `Merge main into
<branch>`.

```bash
git merge <remote>/<base> -m "<subject>"
```

**Don't merge with conflicts in a checkout that something else reads live.** In some repos other
things use the working tree as it stands: skills or settings symlinked from it, or a dev server
that reloads. The repo's `CLAUDE.md` or `README.md` usually says so. If `merge-tree` reported
conflicts there, a merge that stops to ask leaves conflict markers in those files until the user
answers, and everything reading them gets a mix of both versions. Merge in a detached worktree
instead, and bring the result back once it is committed:

```bash
git worktree add --detach <scratch>/merge HEAD
git -C <scratch>/merge merge <remote>/<base> -m "<subject>"   # resolve and commit in there
git merge --ff-only <merge>                                    # back here, once <merge> exists
git worktree remove <scratch>/merge
```

The rest of this step happens in that worktree. If the fast-forward is refused, something
committed here in the meantime: stop and say so.

**Resolving conflicts.** Keep both sides' intent: the base's change has already merged and been
reviewed, and this branch's change is the point of the PR. Read an incoming PR's description
(`gh pr view N --repo <base repo>`) whenever its intent isn't obvious from the diff. Regenerate
generated files (lockfiles, reports, snapshots) with their tool rather than hand-merging them. If
two changes are incompatible, so that resolving needs a decision about behaviour, stop with the
merge in progress (in the worktree, if you made one above). Show the hunk and ask, with a
recommendation.

Then add one line per conflicted file to the merge commit's body saying how it was resolved. This
is the part a reviewer most needs and the hardest to recover later. Write the subject, a blank line
and those lines to a file in your scratch directory, `git add` the resolved files, and commit with
`git commit -F <file>`.

**Check the commit landed** (`git log -1 --format='%H %P'` shows two parents) before going on. A
signing or SSH-agent failure leaves the merge staged but uncommitted. If that happens, say which
failed and wait for the user to unlock it. Never commit unsigned or work around it.

Note the merge commit's SHA as `<merge>`. Steps 5 and 6 read the merge through it, not through
`HEAD`: a fix committed in step 4 moves `HEAD` past the merge, and then `HEAD^2` doesn't exist and
`git show HEAD` shows the fix.

## Step 4 — Check the merge, then push

1. **Dependencies.** If a lockfile changed since `<start>` (`git diff --name-only <start> HEAD`),
   sync it (`uv sync`, `npm ci`, …) before running anything. That covers step 1's fast-forward as
   well as the merge. `ORIG_HEAD` would not: it is whatever the last reset, rebase or merge left,
   which may be days old when step 3 found nothing to merge.
2. **Fast checks.** Run the repo's documented quick lint and unit-test commands, if its
   `AGENTS.md`/`CLAUDE.md`/`CONTRIBUTING.md` names them. Skip anything slow (network, pipeline,
   full builds). When something fails, check whether it fails on `<remote>/<base>` too, in a
   temporary worktree and never by switching this checkout:

   ```bash
   git worktree add --detach <scratch>/base <remote>/<base>   # run the failing check in there
   git worktree remove --force <scratch>/base
   ```

   Switching branches here would leave the merge or a fix half-done, and in a checkout something
   else reads live it changes what every other session sees. The worktree may need its own setup
   (a virtualenv, say): if that would be slow, skip the comparison and say so.

   A failure the base already has is a note. A failure the merge caused is mechanical when it's an
   import or call site of something the base renamed, a test fixture the base changed, or a check
   the base added that this branch's new code doesn't meet yet (a repo-wide test over every rule,
   say, that the branch's new rule predates). Fix a mechanical one in its own commit after the
   merge. Otherwise, stop before pushing and report it with a
   recommendation. Don't push a merge that breaks checks the branch passed before.
3. **Push,** unless `HEAD` already equals `<head ref>`, which happens when nothing was merged, fixed
   or committed locally. Run `git push <head remote> HEAD:refs/heads/<headRefName>`, **never**
   `--force` or `--force-with-lease`. Naming the destination means a mismatched or missing upstream
   can't send the push somewhere else, or make `push.default=simple` refuse it. If it's rejected,
   stop and say why, with a recommendation (usually: someone pushed meanwhile, so re-run from
   step 1). A signing or agent failure is handled as in step 3.
4. **Confirm the push against the remote.** The exit status isn't proof:

   ```bash
   git ls-remote <head remote> refs/heads/<headRefName>   # first column must equal:
   git rev-parse HEAD
   ```

5. Re-read `gh pr view <number> --repo <base repo> --json mergeable,mergeStateStatus`. GitHub
   recomputes these asynchronously, so `UNKNOWN` just after a push means "not yet", not a problem,
   and `UNSTABLE` with `MERGEABLE` just means checks on the new head are still running.

## Step 5 — Orientation report

Each item is cheap and read-only. Report one line each, and leave out items with nothing to say.

- **Switched.** `<from>`, the branch step 1 switched away from, if it did. Step 0 checked that all
  of its commits are on a remote, so nothing was left behind.
- **Merge.** Commits behind before the merge, the conflicts and how each was resolved
  (`git show --remerge-diff <merge>` shows exactly what the resolution changed relative to git's
  own merge), check results, and the pushed head. With no `<merge>`, just say the branch already
  contained `<base>`.
- **What came in that matters.** Incoming PRs that touched files this branch also changes.
  Skip this with no `<merge>`: nothing came in.

  ```bash
  B=$(git merge-base <merge>^1 <merge>^2)
  comm -12 <(git diff --name-only "$B" <merge>^1 | sort) \
           <(git diff --name-only "$B" <merge>^2 | sort)
  ```

  Name the few whose changes plausibly interact with this PR's purpose, not every PR that edited a
  shared config file. Look especially for a convention an incoming PR set that this branch's new
  code should now follow: a naming rule stated in a comment beside a conflicted hunk, or a new
  check. The merge resolves the text, and nothing else will notice the convention.
- **PR state.** Draft or ready, `reviewDecision`, the issues it closes (`closingIssuesReferences`),
  and the open checkboxes in the body
  (`gh pr view <number> --repo <base repo> --json body --jq .body | grep -n '^\s*- \[ \]'`).
- **Review threads.** Unresolved threads, split by author: anything from Copilot suggests
  `/copilot-review`, and a human's thread is listed by name.

  ```bash
  gh api graphql -F owner=<base repo owner> -F repo=<base repo name> -F n=<number> -f query='
    query($owner:String!,$repo:String!,$n:Int!){
      repository(owner:$owner,name:$repo){pullRequest(number:$n){
        createdAt lastEditedAt
        reviewThreads(first:100){nodes{isResolved isOutdated path
          comments(first:1){nodes{author{login} url}}}}}}}' \
    --jq '.data.repository.pullRequest'
  ```

- **CI.** Failing or pending checks on the head before this push, from the `gh pr checks` output
  saved in step 0, not a fresh run. Checks on the new head take a while, so say they are still
  running rather than waiting.
- **Stale description.** Count the commits since the body was last edited (`lastEditedAt`, or
  `createdAt` if it never was):
  `git log --oneline --since=<that time> --no-merges <remote>/<base>..HEAD`. If there are any,
  suggest `/pr-update`. The merge itself doesn't make a description stale, and nor does a fix
  this run made for the merge, unless it changes what the PR does. What came in can, though: an
  incoming PR that changes the behaviour this PR describes is worth a `/pr-update` too.
- **Left behind.** Stash entries naming this branch (`git stash list | grep <branch>`), and
  anything in your memory about this branch or PR number. A stash isn't yours to apply: just
  report it.
- **This checkout.** If the repo's docs or your memory say a fresh worktree needs local setup (a
  virtualenv, gitignored inputs symlinked from the main clone), check it's there.

## Step 6 — Review

Skip with `--no-review`. Otherwise invoke the `code-review` skill on the PR number (or, with no PR,
on the branch), passing a level only if the user gave one. Never pick `max` or `ultra` yourself:
those are the user's call. A merge's conflict resolutions are the change the review is least likely
to look at, so read `git show --remerge-diff <merge>` yourself (when there is one) and add anything
doubtful to step 7.

## Step 7 — Next steps

End with one ranked list that merges what steps 4–6 found: review findings, failing checks,
unresolved threads and open checkboxes, worst first. Each item should say which skill or action
handles it (`/copilot-review`, `/pr-update`, "fix in this branch", "ask <reviewer>"). Fix none of
them here: choosing is the user's decision, and this skill's job ends once the branch is in sync and
the list is in front of them.
