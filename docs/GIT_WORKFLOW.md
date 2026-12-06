# Two-machine Git workflow

Use independent clones on Windows and macOS of the same private repository.
Do not share the live `.git` directory or use a cloud-synced clone. `main` holds
integrated reviewed work. Use `<type>/<machine>/<task-id>-<slug>`, for example
`chore/windows/infra-002-guard` or `research/macos/survey-002-capture`.

## Start and claim

Read AGENTS.md and memory first, inspect a clean tree, then:

```sh
git fetch --prune origin
git switch main
git pull --ff-only origin main
git switch -c research/windows/survey-001
```

Claim the task in TODO.md with owner, branch, touched areas and acceptance
criteria; publish the claim before parallel work. Fetch again before claiming
to check for an existing claim. This is a coordination convention, not a
distributed lock: two agents can race. The project owner or current owner must
resolve duplicate claims before both edit the same scope. Split survey work
into independent task IDs/branches if both agents contribute.

Prefer one agent editing each runtime lock, shared API contract or shared-memory
summary at a time. Unique handoff files reduce collisions; they do not remove
the need to reconcile PROGRESS.md/TODO.md. OS directories indicate capability,
not ownership of all work forever. Do not create permanent `windows`/`macos`
branches that drift from main.

## Complete and integrate

Update memory and create a unique handoff record before the task completion
commit. Run relevant checks. Stage explicit intended paths, inspect the diff,
then run `python scripts/check_repo.py --staged`. Commit and push the task branch:

```sh
git diff --cached --stat
git diff --cached --check
git commit -m "chore(infra): describe completed task"
git push -u origin HEAD
```

Open a PR with the included template; include validation and the next owner.
Review the actual diff and require the Infrastructure matrix checks before merge.
Prefer squash merge for independent tasks. Delete a task branch only after no
handoff depends on it. If an unshared task branch falls behind, with a clean tree
use `git fetch origin` then `git rebase origin/main`. Resolve conflicts manually,
rerun checks and `git rebase --continue`. Use `git rebase --abort` if the conflict
cannot safely be resolved. Never rewrite a branch already handed to another agent.
For shared/pushed work use `git merge origin/main` and push normally instead.
Do not force-push to solve a push rejection; fetch and reconcile first.

GitHub settings to activate after remote creation: private visibility, main as
default, PR requirement, required Infrastructure OS checks, no force pushes/main
deletion, resolved conversations and approvals when an independent reviewer is
available. Availability depends on the account/plan and permissions. One person
using two computers cannot satisfy an independent self-review approval; use a
documented manual review fallback if necessary. These settings are not enforced
by committed YAML. Local hooks are opt-in and bypassable; CI and review matter.

## Transfer one task between machines

Sender finishes a coherent checkpoint, records tests/blockers/resume steps,
sets TODO to `ready_for_handoff` and names the next writer. Commit and push all
source and memory together. Record the full pushed commit ID in the PR/message
using `git rev-parse HEAD`; verify the branch exists remotely. Stop writing to
that branch. No handoff is complete while changes exist only in a local clone.

Recipient reads memory at the referenced commit, checks its own tree is clean,
then, for a branch not yet present locally:

```sh
git fetch --prune origin
git switch --track origin/chore/windows/infra-002-guard
git rev-parse HEAD
```

Use the actual branch from the handoff, not the example. If it exists locally,
switch to it and `git pull --ff-only origin <actual-branch>`; investigate any
divergence. Confirm the commit matches the handoff, bootstrap the local OS,
download/verify required artifacts, claim write ownership and resume the listed
next step. Update the task owner when work resumes. A sender can continue other
work on a different branch; never have two writers on the transferred branch.

Resolve memory conflicts by retaining both task histories and recalculating the
current state/next actions. Do not configure union/ours/theirs merge drivers for
memory. Preserve existing uncommitted work; coordinate instead of resetting it.

## Text and authentication

Bootstrap sets local `core.autocrlf=false`, `core.safecrlf=true`, `pull.ff=only`,
`fetch.prune=true` and `core.hooksPath=.githooks` with `--configure-git`.
`.gitattributes` controls committed text normalization; `.editorconfig` helps
editors create UTF-8/LF files. Use case-consistent paths and portable filenames.

Each machine uses its own SSH key or Git Credential Manager credential. Never
put a token in a remote URL, .env.example, manifest or handoff. Authenticate with
the OS credential store and confirm access to the private repo separately.
See [Git attributes](https://git-scm.com/docs/gitattributes) and
[GitHub authentication](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/about-authentication-to-github).
