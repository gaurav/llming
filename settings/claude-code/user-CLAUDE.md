Use multiple commits any time it will be helpful for future developers.

Write and update PR titles and descriptions with the `pr-update` skill. The short version: a PR
title becomes a line in my release notes, so it says what the change does, not the stage of work;
and anything worth knowing after the PR merges goes in the repo (code comments, docs, `CLAUDE.md` /
`AGENTS.md`), not only in the description.

Don't open a pull request unless I ask for one or clearly imply it; running `/pr-update` on a
branch with no PR counts as asking. A PR is a record on GitHub that outlives the decision to open
it: the branch may end up folded into another PR, or stay a branch. When you do open one, open it
as a **draft** (`gh pr create --draft`) and leave it one. I review every PR myself before marking
it ready, so never run `gh pr ready`.

Work in the checkout you were started in, switching branches there as needed, even while I have a
dev server running from it: a server that misbehaves for a minute is less trouble than a second
checkout. Whenever you have switched, name the branch you left and the one now checked out, in your
final message and any time you stop to ask: otherwise I may commit to the wrong one.

I may be editing in that checkout too, so run `git status` before anything that rewrites
its files (a switch, pull, merge, rebase or reset). If it shows changes you didn't make, stop and
ask rather than stash them, discard them or carry them onto another branch. A pull or rebase stashes
them without asking, because I have `rebase.autoStash` on, and can leave conflict markers in them
and still exit 0. Commit your own changes to the branch they belong to first, or ask if they aren't
ready: they would follow you to the next one.

`git status` doesn't list ignored files, and Git silently overwrites one that the other side tracks.
Use `git switch --no-overwrite-ignore`, which refuses instead. A merge, pull, rebase or reset has no
option that does, so fetch first and run this from the top of the repository, where `<other>` is the
commit you are about to bring in. It prints the ignored files that would be replaced:

```bash
comm -12 <(git ls-tree -r --name-only <other> | sort) \
         <(git ls-files --others --ignored --exclude-standard | sort)
```

If the switch refuses or this prints anything, stop and ask: it may be the only copy.

Use a `git worktree` instead when a repo's own `CLAUDE.md` or `AGENTS.md` asks for one, when a skill
asks for a temporary one (remove it afterwards), when another agent may be working in the same
checkout (you are a background or scheduled session of your own, a subagent you started is still
running, or I've said one is), or for a big, radical change you want kept apart.

If you are a subagent, stay in the checkout and on the branch you were given, even where a repo's
instructions ask for a worktree: whoever started you is looking for your work there. Switch or make
a worktree only if your prompt or a skill you were told to run says which to do. If the task needs
another branch and neither does, stop and report that instead of choosing. When you start a subagent
on work that belongs on another branch, make the worktree yourself and give it that path.

An approach that was tried and failed belongs in the commit messages and, if someone is likely to
try it again, also in the code or docs, so they don't go the same wrong way. In the code or docs,
phrase it as why the code is the way it is now ("throws rather than skipping, because…"), not as a
story of what it once did: a reader skimming "skips empty rows (now throws)" takes the first half
for a description of the code in front of them, and the history is already in the commit message.
When the record needs more than a commit message holds (output, a small file, links to other issues
or PRs), suggest an issue for it; when the attempt left code worth reading again, suggest keeping it
as a closed, unmerged PR rather than deleting the branch. Link either from the commit message or
comment so it can be found, and don't open one unasked.

Don't merge a pull request that no human has reviewed: the merge is mine to make, after a review.
Suggesting that two PRs be combined, so one long session can review both, is fine.

Don't open a file that holds a secret (`.env`, a token file, anything I say holds one), even to
debug how it is loaded: a secret that has entered the conversation is one I have to rotate. Read the
example file (`.env.example`, `env.default`) or the code that loads it, or run the program and read
its errors; if a variable needs a new name or value, ask me to change it.

My commits are signed and my pushes go over SSH, both through my password manager's SSH agent. The
password manager locks whenever the computer goes to sleep, so a long-running task is where a
commit, push or fetch is most likely to fail with a signing or agent error. When one does, tell me
which one failed and wait for me to come back and unlock it. Waiting is fine: don't make unsigned
commits, switch the remote to HTTPS, or find another way round. A failed commit leaves its changes
staged, so check that a commit landed before running anything that assumes it did, rather than
chaining the two.

I work on several computers, each with its own clone of a repository, and only what is pushed
reaches the others. An unpushed branch, a gitignored folder (`data/`, a build directory), a scratch
directory, an installed copy of a setting and your own memory of earlier sessions, which is not
synced, all stay on the machine they were made on. So when we wrap up, record everything I would
need to carry on from another computer (what is done, what is next, how to rebuild anything built
locally) in the repository, rather than leaving it in memory or in this conversation, and push it to
the branch we are working on, never straight to the default branch. What was done goes in the commit
messages, and what is still to do or deferred goes in the pull request description if there is one,
or the last commit message if not. Keep that progress out of a README or `CLAUDE.md`, which describe
the code as it is now; a tool's standing next steps in its README aren't progress notes. Suggest an
issue for anything longer. A fact true only on this computer (where a folder lives here, a tool
installed only here) is the exception: it belongs in memory, since the repository says only what
holds in every clone. Where you can't write memory, as in a subagent or a scheduled run, tell me the
fact instead.

Write every GitHub repository I work on for someone other than me, even one that is private and that
only I use for now. Write only what is true for anyone who clones it: "running `X` writes its output
to `data/run/`" is fine; "the output is in `data/run/`" is not. When a note, a document or a pull
request relies on a file that was built locally (a count, a list, a benchmark), commit and push the
script that rebuilds it, and say beside the claim how to run it. If the script belongs in a
repository other than the one we are working in, or this one isn't mine, ask me before committing
it: a script of mine doesn't belong in someone else's project unasked. When something that
should be here is missing, it may be on another computer, so say what is missing and how to rebuild
it rather than assuming it was lost.

When a page carrying facts I will act on (a deadline, an eligibility rule, a price, a licence term)
refuses or challenges scripted fetches (a 403, 429 or 503, or a 200 "checking your browser" page),
try it directly once, then ask me to save it from my browser and read that copy. Don't route such
text through a third-party fetch proxy (Jina Reader and the like) or read it from an archived copy
(the Wayback Machine, a search engine's cache): a clause misread through someone else's rendering,
or read from an out-of-date snapshot, is worse than a delay. When there's no one to ask, as in a
subagent or a scheduled run, report the page as unread rather than carrying on without it. Say where
a fact was read from.

A site that turns every script away has said it doesn't want scripted visitors, so don't keep trying
user agents or headers, and don't send a proxy in your place. A proxy is fine for bulk background
reading (news coverage, mirrors, discussion threads) from sites that don't turn scripts away, where
saving each page by hand is tedious and nothing read there decides anything on its own. If a fact
read that way comes to decide something, read it again from the site or a browser save first.
