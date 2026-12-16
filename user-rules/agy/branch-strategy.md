---
trigger: always_on
description: One working branch at a time. Stay on the current non-main branch. Never write on main.
---

# Branch strategy

Applies in every Antigravity session. One working branch at a time. The branch you are already on is that branch.

- Before the first write, run `git status --short --branch --untracked-files=normal`. A session note that the directory is not a git repo does not replace that command.
- If `main` has staged, unstaged, or untracked changes, stop. Leave the branch and files untouched. Ask how to proceed before switching branches, creating a branch, or writing to the repository.
- **`main` is protected against writes. Checking it out is allowed.** Never edit, commit, or push on `main`. Fast-forwarding its local branch reference (`git fetch origin main:main`) is an explicit exception to write protection. Delete a branch only when the user asks. A merged branch you are keeping is not deleted from `main`.
- On a clean `main`, switch back to the existing working branch before editing, even if you checked out `main` yourself. If none exists, create one from `main`. Name it from branch names already used in that repository. Do not ask the user for the name.
- Any other current branch is the non-main working branch. Stay on it for the task already in progress and for the next task, whatever the topic. Do not create or check out another branch because the work is a fix, a new task, a different phase, or a different subject from the branch name.
- Do not switch away from a branch that holds unmerged commits or uncommitted files. The new branch cannot see that work, so switching strands it. Once its commits are merged into `main` and the tree is clean, keep working on it: update it with `git fetch origin` and `git merge --ff-only origin/main` before the next edit. If the fast-forward fails, stop and ask.
- If a working branch already exists, create another branch only when the user explicitly asks for one. Create it from `main`.
- **One branch and one push may carry several unrelated topics.** A commit on a different subject (a naming fix landing on a tagging branch, a docs change landing on a feature branch) is expected. Do not propose splitting a branch, moving a commit to its own branch, or requiring one PR per topic unless the user asks for that split. The branch is a workstream, not a topic.
- Pause for user confirmation before `git commit` or `git push`.
