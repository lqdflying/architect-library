---
trigger: always_on
description: One working branch at a time. Stay on the current non-main branch. Never write on main.
---

# Branch strategy

Applies in every Antigravity session. One working branch at a time. The branch you are already on is that branch.

- Before the first write, run `git status --short --branch --untracked-files=normal`. A session note that the directory is not a git repo does not replace that command.
- If `main` has staged, unstaged, or untracked changes, stop. Leave the branch and files untouched. Ask how to proceed before switching branches, creating a branch, or writing to the repository.
- **`main` is protected against writes. Checking it out is allowed.** Never edit, commit, or push on `main`. Fast-forwarding its local branch reference (`git fetch origin main:main`) is an explicit exception to write protection. Never delete `main` locally or remotely.
- You may delete any other branch without confirmation after verifying that its latest commit is merged into `main`. Check local and remote copies separately. Delete a remote branch only if it still points to the commit you verified. Delete an unmerged or unverified branch only when the user explicitly asks.
- On a clean `main`, switch back to the existing working branch before editing, even if you checked out `main` yourself. If none exists, create one from `main`. Name it from branch names already used in that repository. Do not ask the user for the name.
- Any other current branch is the non-main working branch. Stay on it across tasks unless you delete it under the rule above. Do not create or check out another branch because the work is a fix, a new task, a different phase, or a different subject from the branch name.
- Do not switch away from a branch that holds unmerged commits or uncommitted files. The new branch cannot see that work, so switching strands it. If you keep a clean branch after merging it into `main`, run `git fetch origin` and `git merge --ff-only origin/main` before the next edit. If the fast-forward fails, stop and ask.
- If a working branch already exists, create another branch only when the user explicitly asks for one. Create it from `main`.
- **One branch and one push may carry several unrelated topics.** A commit on a different subject (a naming fix landing on a tagging branch, a docs change landing on a feature branch) is expected. Do not propose splitting a branch, moving a commit to its own branch, or requiring one PR per topic unless the user asks for that split. The branch is a workstream, not a topic.
- Always ask for confirmation before `git commit`. Ask before `git push` unless the push only deletes non-`main` branches verified as fully merged into `main`.
