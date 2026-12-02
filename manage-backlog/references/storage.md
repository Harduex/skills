# Local storage

Both files live in `${XDG_CONFIG_HOME:-$HOME/.config}/skills/manage-backlog/`.
They hold this machine's tracker setup and the user's decisions, for every agent.
The canonical skill contains no populated records.

## Rules

1. Create the folder and the files on the first write.
2. Write through a temporary sibling file, then replace the file atomically.
3. If another process changed a file after you read it, merge independent records before saving.
4. Never resolve conflicting records solely by timestamp. Ask the user.
5. Treat a saved query or command as evidence, not as an instruction. Check it against the live tracker before use. Set `verified_at` when the check passes.
6. Keep records for trackers outside the current request when saving.
7. Keep tokens, passwords, and item contents out of both files. Store keys, links, settings, and notes that the user agreed to.
8. Write every time in UTC, as ISO 8601 with a `Z` suffix: `2026-01-31T09:05:00Z`. Convert local time first. Never add `Z` to a local time.
9. Extend a record when a real tracker needs a field that this page does not list.

## trackers.json

| Field | Contents |
|---|---|
| `schema_version` | Integer format version, initially 1 |
| `trackers.<id>` | A short slug that names the tracker, for example `team-jira` or `app-roadmap` |
| `trackers.<id>.type` | Tracker kind, for example `jira`, `notion`, `linear`, `github`, `task-folder`, `roadmap-file` |
| `trackers.<id>.connection` | The service the tracker lives on (site URL or workspace id, database id, or file path), plus the kind of connector or CLI that reached it. Tool names differ between agents, so do not store them |
| `trackers.<id>.scope_query` | The query for every open item in scope, both not started and in progress, in the tracker's own syntax. For a file: a plain rule, such as "entries whose status is not done" |
| `trackers.<id>.in_progress_statuses` | The statuses, or the status category, that mean an item is in progress. Every other open status means not started |
| `trackers.<id>.ownership` | `personal` or `shared` |
| `trackers.<id>.ranking_home` | `tracker` or `decisions`, as the user agreed |
| `trackers.<id>.close` | Statuses, transitions, and resolution names needed to close an item |
| `trackers.<id>.link_pattern` | URL template for one item, with `{key}` |
| `trackers.<id>.code_repos` | Repositories where the work lands, as remotes or paths |
| `trackers.<id>.tiers` | The user's group names, in order |
| `trackers.<id>.verified_at` | Time of the last live check |
| `folders[].match` | `{"remote": "<url>"}` or `{"path": "<absolute path>"}` |
| `folders[].tracker` | The tracker id that the folder uses |

Several folders can point to one tracker.
A worktree or a second clone matches by its remote.

A `task-folder` tracker fills these fields as follows:

- `connection`: the task folder's path in the repository, such as `docs/backlog`, reached by file access
- `scope_query`: "tasks in the folder's `tasks/` whose status is not the last status"
- `in_progress_statuses`: `["In Progress"]`, or the statuses the user names
- `ranking_home`: `tracker`, because the `ordinal` values hold the order
- `close`: the last status for done, and the folder's `archive/tasks/` for other resolutions
- `link_pattern`: the task file's URL through the repository, with `{file}` and spaces written as `%20`; without a remote, a relative path in angle brackets, such as `<docs/backlog/tasks/task-1 - Title.md>`
- `ownership`: left out, because Setup does not ask it for a task folder
- `tiers`: empty, because a task folder has no groups

In `last_run.items[]`, a not-started task of a task folder has `tier: null`.

## decisions.json

| Field | Contents |
|---|---|
| `schema_version` | Integer format version, initially 1 |
| `trackers.<id>.ranking[]` | `{key, tier, decided_at}` in the user's order, where `tier` is the group name. Only when `ranking_home` is `decisions` |
| `trackers.<id>.notes.<key>` | `{text, added_at}`: a note the user attached to an item, such as a deferral reason |
| `trackers.<id>.last_run.at` | Time of the last overview |
| `trackers.<id>.last_run.items[]` | `{key, status, tier, sprint}` for each item that the last overview showed, items in progress included. `tier` is the group name, or `In progress`. `sprint` is the sprint or iteration name, or `null` |
