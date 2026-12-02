---
name: distribute-fixups
description: Distributes uncommitted working-tree changes back to their originating commits on a multi-commit branch using git commit --fixup and a non-interactive autosquash rebase. Use when the user wants to "distribute" fixes into existing commits, clean up a branch after review feedback, fold review fixups into the right commits, or mentions fixup/autosquash workflows.
---

# Distribute Fixups

Folds uncommitted changes back into the commits that introduced the code they modify. The end state: each logical commit on the branch carries its own fixes, no trailing "review fixes" or "address feedback" commits, and the final tree matches what you had before the rebase.

## Preconditions

- [ ] Branch has more than one commit ahead of base (single-commit branches do not need this — just amend)
- [ ] Working tree has changes to distribute (staged or unstaged)
- [ ] Branch is not already pushed *to a shared remote that others rebuild from* — if it is, confirm with the user before rewriting history
- [ ] Repo allows non-interactive rebase via `GIT_SEQUENCE_EDITOR=true` (non-interactive convention — never run `git rebase -i` with a real editor)

## Source of changes

Before step 1, confirm with the user which mode applies. **Do not guess.**

- **Mode A — uncommitted changes**: Working tree already has the diff to distribute. Proceed to step 1 as-is.
- **Mode B — trailing FIX/WIP commits**: User points at one or more trailing commits (e.g. `FIX review feedback`) whose contents should be redistributed into earlier commits. Unwind them into the working tree first:

  ```bash
  git reset --mixed HEAD~<N>   # N = number of trailing commits to redistribute
  ```

  The unwound commit messages are discarded — the changes are being absorbed into other commits anyway. Then proceed to step 1.

If the commits to redistribute are **buried in the middle** of the branch (not at the tip), the safe path is interactive and beyond the scope of this skill — flag it to the user instead of improvising.

## Workflow

### 1. Map the branch

```bash
git log --oneline <base>..HEAD              # see commits to distribute into
git status                                  # see uncommitted changes
```

The verification baseline is captured at the end of step 3, not here — the
current HEAD does not yet contain the changes you are about to distribute.

### 2. Attribute each change to an originating commit

For each modified file (or each hunk if the file spans multiple commits), find the commit that introduced the code being changed:

```bash
git blame -L <start>,<end> <file>           # narrow to the touched lines
git log --oneline <base>..HEAD -- <file>    # all commits on this branch touching the file
```

Pick the commit whose intent the fix belongs to — usually the commit that introduced the code being patched, not just the last commit that touched the line.

Planning artifacts have a fixed target: changes to specs and plans always fixup into the branch's root `…planning` commit — never into a code commit. They live wherever the project's own convention or planning framework puts them (e.g. `docs/superpowers/{specs,plans}/` in a superpowers project). With no convention, default to `docs/plans/` for plans and `docs/specs/` for specs.

### 3. Stage and fixup-commit, one originating commit at a time

For each originating commit `<sha>`:

```bash
git add <files-or-paths-for-this-commit>
git commit --fixup=<sha>
```

If a single file has hunks belonging to **different** originating commits, split them with `git add -p` (only acceptable interactive use here — there is no non-interactive equivalent that selects hunks). If `-p` is not allowed in your environment, stash, restore one hunk at a time via patch, and commit between each.

Repeat until the working tree is clean. Then record the tip of the fixup stack — **its tree is the exact end state the rebase must reproduce**:

```bash
git rev-parse HEAD                          # SAVE THIS as <expected-tree>
```

### 4. Autosquash non-interactively

```bash
GIT_SEQUENCE_EDITOR=true git rebase -i --autosquash <base>
```

`GIT_SEQUENCE_EDITOR=true` exits the sequence editor immediately, accepting the autosquash-ordered todo list as-is. No interactive prompt.

The `-i` is required: on git < 2.44, `--autosquash` without `-i` is silently ignored — the rebase "succeeds" but the `fixup!` commit is replayed as a normal commit at the tip. With `GIT_SEQUENCE_EDITOR=true`, `-i` never actually prompts.

On conflict: resolve in favor of the **consistent end state** the branch is supposed to reach, not whichever side feels safer. `git add` resolved files, `git rebase --continue`. Do not abort unless you are recovering, not navigating.

### 5. Verify tree integrity

The whole point of distribute-fixups is that **only history changed, not the content**. Confirm against `<expected-tree>` from step 3:

```bash
git diff <expected-tree> HEAD               # MUST be empty
git log --oneline <base>..HEAD              # should show no fixup! commits remain
```

Compare against the fixup-stack tip, **never against the sha you started from**: that commit predates the changes being distributed, so its diff to the new HEAD is exactly your fixes and can never be empty. Treating it as the check either raises a false alarm or, worse, teaches you to wave the check through.

If `git diff` is non-empty, something was lost or doubled during the rebase. Investigate before pushing — do NOT force-push a tree that differs from `<expected-tree>` without understanding why.

Then re-read the message of every commit that took a fixup. The rebase keeps each target's old message, so a fix that changed what a commit does leaves its message wrong. To reword one, add an empty commit whose subject is `amend! <target's subject>` and whose body is the full new message, then run step 4 again. (`--fixup=reword:` refuses `-m` and `-F`, so it needs an editor.)

```bash
git commit --allow-empty -F <msgfile>       # line 1: amend! <target's subject>, a blank line, then the new message
```

## Force-push

Only after step 5 passes, hand the user the exact command and let them run it — a force-push rewrites published history, so it is never yours to run:

```bash
git -C <repo-path> push --force-with-lease origin HEAD:<branch>
```

Name the repository with `-C` and the branch with an explicit refspec: the user's terminal may sit in another repository, and a bare `git push` acts on whichever folder it runs in. Use `--force-with-lease`, never `--force`. Never force-push to `main`; warn the user if they ask for it on a shared branch.

## Red flags

- `git diff <expected-tree> HEAD` is non-empty → STOP. Content was lost or doubled.
- `fixup!` commits remain after rebase → autosquash didn't run; check the rebase actually used `--autosquash` and the fixup target shas are in range.
- Repeated conflicts on the same hunk across multiple fixups → the fixups are out of order or one of them belongs to a different originating commit. Reorder via the targets, not by editing the rebase todo. One exception: when the conflicting targets end up squashed into one commit anyway, write the todo yourself and run it with `GIT_SEQUENCE_EDITOR="cp <todo-file>" git rebase -i <base>`. In it, `pick` the group's first commit, `fixup` its other commits, then `fixup` each fixup in the order you created it (they were made on top of the whole stack, so they apply cleanly), then `exec git commit --amend -F <msgfile>` for the combined message. Step 5 still applies.
- A fix uses a name that a later commit on the branch introduces → after the fold, the target commit does not build. Insert `exec` lines into the todo with a `GIT_SEQUENCE_EDITOR` script. After the target's fixup, rewrite the fix to the name the target commit has and run `git commit -a --amend --no-edit`. After the commit that introduces the new name, rewrite it back the same way. Keep the fix's new lines away from lines that a later commit edits, because git treats edits on adjacent lines as a conflict. Then build the target commit on its own. Step 5 still applies.
- A backup tag or branch is left over → delete it before you hand back. Make one only if the work needs it, and never push it unless the user or the workflow asks for it. The expected-tree SHA and the reflog already recover the branch, and a tag goes out with the next `git push --tags`.

## When NOT to use this

- Single-commit branches → just `git commit --amend`.
- Changes that are genuinely new work, not fixes to existing commits → make a new commit, don't force-fit it into an unrelated one.
- Branches already merged or in code review where rewriting history confuses reviewers → coordinate first.
