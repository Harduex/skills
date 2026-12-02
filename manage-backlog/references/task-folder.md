# Local task folder

This format follows [Backlog.md](https://github.com/MrLesk/Backlog.md) (MIT license), so its terminal and web boards open the same folder. Nothing needs to be installed: read and write the files directly.

## Layout

```
docs/backlog/
├── config.yml
├── tasks/
│   └── task-3 - Add-dark-mode.md
└── archive/
    └── tasks/
```

1. Look for an existing task folder first, in this order: the folder that `backlog_directory` names in a `backlog.config.yml` at the repository root, `backlog/` or `.backlog/` at the root, and `docs/backlog/`. Adopt the first one that exists.
2. When none exists, create `docs/backlog/` with this `config.yml`:

   ```yaml
   project_name: <repository folder name>
   default_status: Backlog
   statuses: [Backlog, To Do, In Progress, Done]
   task_prefix: task
   ```

3. Read the statuses, the default status, and the prefix from the root `backlog.config.yml` when it has `project_name`, as Backlog.md does. Otherwise, read them from the folder's `config.yml`. Never rewrite an adopted config.

## Task file

```markdown
---
id: TASK-3
title: 'Add dark mode'
status: To Do
labels: [ui]
dependencies: [TASK-1]
ordinal: 2000
created_date: '2026-12-02 10:15'
---

## Description

What to do and why, in a few lines.
```

1. Write only these fields: `id`, `title`, `status`, `labels`, `dependencies`, `ordinal`, `created_date`.
2. Keep every other field and the body exactly as they are. Backlog.md's board adds fields such as `assignee` and `updated_date`.
3. Write `created_date` in local time, as `'YYYY-MM-DD HH:MM'`.
4. Always put the title in single quotes, because many titles break YAML without them. Inside the quotes, write each single quote twice.

## IDs and file names

1. Take the highest ID number in any file under the task folder, then add one.
2. Write the ID as the prefix in capitals, a hyphen, and the number: `TASK-12`.
3. Name the file `<prefix>-<number> - <title>.md`, with the prefix in lowercase. In the title part, keep letters and digits, replace every other run of characters with one hyphen, and drop hyphens at both ends. For example, `Fix: copy / paste` gives `task-12 - Fix-copy-paste.md`.
4. Keep the exact title in the `title` field.
5. When two files share an ID, warn the user in the Overview and name both files. Two branches can take the same number.

## Order

The order of the To Do tasks is the ranking. The top task is next.
New tasks start in the default status, which is Backlog in a folder this skill creates. Backlog has no rank: list its tasks, and those of any other not-started status, under the status's name after the ranked list. When To Do is empty and Backlog is not, offer to pick tasks for To Do. Under "Changed since last run", list tasks that moved into To Do.

1. Sort each column by `ordinal`, lowest first. Sort tasks without `ordinal`, or with equal values, by ID number.
2. Give a new task the highest `ordinal` in its column plus 1000. In an empty column, use 1000. A task that moves into To Do goes last the same way, unless the user names its place.
3. To move a task, write only that task. Set its `ordinal` halfway between its new neighbours. At the top, use half of the first value. At the bottom, use the last value plus 1000.
4. When a neighbour has no `ordinal`, first number every task without one in that column, after the last numbered task, in their current order.
5. When no whole number fits between the neighbours, renumber the whole column in steps of 1000.

## Statuses and closing

1. The statuses in `config.yml` are the board's columns. The last status means done.
2. To close a task as done, set `status` to the last status. Keep the file in `tasks/`, so the board shows it.
3. To close a task as won't do or cannot reproduce, add a line such as `Resolution: Won't do` at the end of the body. Then move the file to `archive/tasks/`.

## Blocked

A task is blocked when it has the label `blocked`, or when one of its `dependencies` is a task in `tasks/` that is not done.
Tag a blocked task in the Overview and on the board. Never move it in the order for that reason.

## Roadmap tasks line

Do this only when the user asks to turn a roadmap entry into tasks.

1. Propose the title of each task. Create the task files only after the user agrees.
2. At the end of that roadmap entry, after a blank line, add one line with their IDs: `Tasks: TASK-7, TASK-8`. When the entry already has a `Tasks:` line, add the new IDs to it.
3. Keep the roadmap's format. When the entry has no ID, such as a version heading, still put the line in it. Never invent roadmap IDs.
4. Leave the rest of the entry as it is. The tasks hold the work, so the entry keeps its own words.
5. Never write a roadmap ID or link into a task file. Never change the roadmap at any other time.

## Board

When the user asks to see the board:

1. Run `python3 <this skill's folder>/scripts/render-board.py <path to the task folder>`.
2. Give the user the path that it prints. The page is a read-only snapshot; a click on a card shows its description.
3. Offer Backlog.md's live board, which has drag and drop, in one line. When `backlog` is on PATH, offer to start `backlog browser`. Otherwise, offer `npx backlog.md browser`, and say that it downloads the tool.
4. Never run either command without the user's yes.
5. Backlog.md finds a folder outside the root only through a `backlog.config.yml` at the repository root, and then reads only that file. When the user accepts the offer and that file is missing, move the folder's `config.yml` there and add `backlog_directory: docs/backlog`. Commit the move with the task files. On its first run, Backlog.md adds its own default settings to that file.
6. When the script stops with an error, show the error. It names the file to fix, such as two files with one ID.
