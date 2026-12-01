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

I work on several computers, each with its own clone of a repository, and only what is pushed
reaches the others. An unpushed branch, a gitignored folder (`data/`, a build directory), a scratch
directory, an installed copy of a setting and your own memory of earlier sessions all stay on the
machine they were made on. Your memory is not synced, so a memory may name a file on this computer,
but a lesson the other computers also need goes in the repository (a `CLAUDE.md`, the docs), not
only in memory.

In a repository I share with other people, write only what is true for anyone who clones it:
"running `X` writes its output to `data/run/`" is fine; "the output is in `data/run/`" is not. A
private repository, read only by me and my agents, needs the same care, because I read it on several
computers. Either way, when a note, a document or a pull request relies on a file that was built
locally (a count, a list, a benchmark), commit and push the script that rebuilds it, and say beside
the claim how to run it. If the script belongs in a repository other than the one we are working in,
ask me before committing there. When something that should be here is missing, it may be on another
machine, so say what is missing and how to rebuild it rather than assuming it was lost.

In a private repository, a file another machine may need that can't reasonably be rebuilt (the
output of a long run, a one-off download) belongs where every machine can reach it: our HPC cluster
or my Dropbox. Don't read or write either yourself, even though Dropbox is a folder on the local
disk; ask me to copy the file there. Say beside the claim which computer it was made on and where it
went: a path on the cluster, or a path inside Dropbox, since the Dropbox folder sits in a different
place on each computer. Name the computer as I named it (`scutil --get ComputerName` on a Mac)
rather than by `hostname`, which can change with the network. When you need such a file back, ask me
to copy it into a scratch directory for you. In a shared repository, ask me where such a file should
go.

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
