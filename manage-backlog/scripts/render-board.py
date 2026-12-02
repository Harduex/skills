#!/usr/bin/env python3
"""
render-board.py — render a local task folder (Backlog.md format) as a read-only
kanban board in one standalone, browser-openable HTML file (no server, no CDN).

Usage:
  python3 render-board.py BACKLOG_DIR [-o OUT.html] [-t TEMPLATE.html]

Defaults: template = ../assets/board.template.html (next to this script);
          out      = ${XDG_CACHE_HOME:-~/.cache}/manage-backlog/<project>-board.html

Reads BACKLOG_DIR/tasks/*.md only, so archived tasks stay off the board. Exits
non-zero and writes nothing on unreadable frontmatter, a missing id, title or
status, or a duplicate id. Warns but still renders on a status that config.yml
does not list, or a dependency that no file under BACKLOG_DIR has.
stdout = output path; stderr = warnings and a summary.

The parser reads only the frontmatter subset the board needs: `key: value`,
quoted values, inline lists `[a, b]` and block lists (`key:` then `  - item`).
Other lines are skipped, so it needs no YAML library.
"""
import argparse, datetime, html, json, os, re, sys
from pathlib import Path

DEFAULT_STATUSES = ["To Do", "In Progress", "Done"]
RANKED_STATUS = "To Do"
# The preview is for reading the gist; a cap keeps a page with many long tasks small.
BODY_LIMIT = 4000
KEY_VALUE = re.compile(r"^([A-Za-z_][\w-]*):\s*(.*)$")
LIST_ITEM = re.compile(r"^\s+-\s*(.*)$")


def die(m): print("error:", m, file=sys.stderr); sys.exit(1)
def warn(m): print("warn: ", m, file=sys.stderr)


def unquote(value):
    v = value.strip()
    if len(v) >= 2 and v[0] == v[-1] == "'":
        return v[1:-1].replace("''", "'")
    if len(v) >= 2 and v[0] == v[-1] == '"':
        try:
            return json.loads(v)
        except ValueError:
            return v[1:-1]
    return v


def split_items(text):
    """Split an inline list body on commas that sit outside quotes."""
    items, current, quote = [], "", None
    for ch in text:
        if quote:
            current += ch
            quote = None if ch == quote else quote
        elif ch in "'\"":
            current, quote = current + ch, ch
        elif ch == ",":
            items, current = items + [current], ""
        else:
            current += ch
    return [unquote(i) for i in items + [current] if i.strip()]


def parse_fields(lines):
    fields, list_key = {}, None
    for line in lines:
        item = LIST_ITEM.match(line)
        if item and list_key:
            fields[list_key].append(unquote(item.group(1)))
            continue
        pair = KEY_VALUE.match(line)
        if not pair:
            list_key = None
            continue
        key, value = pair.group(1), pair.group(2).strip()
        if value == "":
            fields[key], list_key = [], key
        elif value.startswith("[") and value.endswith("]"):
            fields[key], list_key = split_items(value[1:-1]), None
        else:
            fields[key], list_key = unquote(value), None
    return fields


def parse_frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("no opening '---' line")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        raise ValueError("no closing '---' line")
    return parse_fields(lines[1:end])


def repository_root(folder):
    for candidate in [Path(folder).resolve(), *Path(folder).resolve().parents]:
        if (candidate / ".git").exists():
            return candidate
    return None


def read_config(config_file):
    if not config_file or not config_file.is_file():
        return {}
    return parse_fields(config_file.read_text(encoding="utf-8").splitlines())


def task_body(text):
    """The Markdown after the frontmatter, without Backlog.md's hidden section markers."""
    lines = text.splitlines()
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), len(lines) - 1)
    body = re.sub(r"<!--.*?-->", "", "\n".join(lines[end + 1:]), flags=re.S)
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    return body if len(body) <= BODY_LIMIT else body[:BODY_LIMIT].rstrip() + " …"


def load_config(folder):
    """Backlog.md's rule: a root backlog.config.yml that names the project is the
    only config; otherwise the folder's own config.yml."""
    root = repository_root(folder)
    root_config = read_config(root and root / "backlog.config.yml")
    if root_config.get("project_name"):
        return root_config
    return read_config(Path(folder) / "config.yml")


def load_statuses(folder):
    statuses = load_config(folder).get("statuses")
    return statuses if isinstance(statuses, list) and statuses else list(DEFAULT_STATUSES)


def as_list(value):
    if isinstance(value, list):
        return value
    return [value] if value else []


def as_number(value):
    """Backlog.md's board stores midpoints unrounded, so an ordinal can be fractional."""
    try:
        number = float(str(value))
    except (TypeError, ValueError):
        return None
    return int(number) if number.is_integer() else number


def id_numbers(task_id):
    return [int(n) for n in re.findall(r"\d+", task_id)]


def sort_key(task):
    return (task["ordinal"] is None, task["ordinal"] or 0, id_numbers(task["id"]), task["id"])


def load_tasks(folder):
    folder = Path(folder)
    tasks, seen = [], {}
    for path in sorted((folder / "tasks").glob("*.md")):
        try:
            text = path.read_text(encoding="utf-8")
            fields = parse_frontmatter(text)
        except ValueError as error:
            raise ValueError(f"{path.name}: {error}") from None
        missing = [key for key in ("id", "title", "status") if not fields.get(key)]
        if missing:
            raise ValueError(f"{path.name}: missing {', '.join(missing)}")
        task_id = str(fields["id"])
        if task_id.upper() in seen:
            raise ValueError(f"duplicate id {task_id} in {seen[task_id.upper()]} and {path.name}")
        seen[task_id.upper()] = path.name
        tasks.append({"id": task_id, "title": str(fields["title"]), "status": str(fields["status"]),
                      "labels": as_list(fields.get("labels")),
                      "dependencies": as_list(fields.get("dependencies")),
                      "ordinal": as_number(fields.get("ordinal")), "file": path.name,
                      "body": task_body(text)})
    done = load_statuses(folder)[-1]
    open_ids = {t["id"].upper() for t in tasks if t["status"] != done}
    for task in tasks:
        task["blocked"] = ("blocked" in task["labels"]
                           or any(d.upper() in open_ids for d in task["dependencies"]))
    return tasks


def known_ids(folder):
    """Every id under the folder, archived and completed tasks included."""
    ids = set()
    for path in Path(folder).rglob("*.md"):
        try:
            task_id = parse_frontmatter(path.read_text(encoding="utf-8")).get("id")
        except (ValueError, OSError):
            continue
        if isinstance(task_id, str):
            ids.add(task_id.upper())
    return ids


def ranked_status(config, columns):
    """To Do holds the ranking, even when new tasks start in a Backlog column."""
    for status in (RANKED_STATUS, config.get("default_status")):
        if status in columns:
            return status
    return next(iter(columns))


def board_data(folder):
    folder = Path(folder).resolve()
    config = load_config(folder)
    statuses = load_statuses(folder)
    tasks = load_tasks(folder)
    columns = {status: [] for status in statuses}
    warnings = []
    for task in tasks:
        if task["status"] not in columns:
            warnings.append(f"{task['file']}: status '{task['status']}' is not in config.yml")
        columns.setdefault(task["status"], []).append(task)
    ids = known_ids(folder)
    for task in tasks:
        warnings += [f"{task['file']}: dependency {d} matches no task"
                     for d in task["dependencies"] if d.upper() not in ids]
    for column in columns.values():
        column.sort(key=sort_key)
    root = repository_root(folder)
    project = config.get("project_name") or (root or folder.parent).name
    return {"project": str(project), "statuses": list(columns), "columns": columns,
            "ranked_status": ranked_status(config, columns),
            "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "warnings": warnings}


def default_out(project):
    cache = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    name = re.sub(r"[^A-Za-z0-9]+", "-", project).strip("-") or "backlog"
    return Path(cache) / "manage-backlog" / f"{name}-board.html"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Render a local task folder as a standalone kanban board.")
    ap.add_argument("folder", help="path to the backlog/ folder")
    ap.add_argument("-o", "--out", help="output HTML path (default: the manage-backlog cache folder)")
    ap.add_argument("-t", "--template", help="template path (default: ../assets/board.template.html)")
    args = ap.parse_args(argv)

    folder = Path(args.folder)
    # git keeps no empty folders, so a fresh clone may lack tasks/: that is an empty board.
    if not folder.is_dir():
        die(f"task folder not found: {folder}")
    template = Path(args.template) if args.template else (
        Path(__file__).resolve().parent.parent / "assets" / "board.template.html")
    if not template.is_file():
        die(f"template not found: {template}")
    try:
        data = board_data(folder)
    except ValueError as error:
        die(str(error))
    for message in data["warnings"]:
        warn(message)

    page = template.read_text(encoding="utf-8")
    if "__BOARD_DATA__" not in page:
        die("template has no __BOARD_DATA__ placeholder")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    page = page.replace("__BOARD_DATA__", payload).replace(
        "<title>Task board</title>", "<title>" + html.escape(data["project"]) + " board</title>", 1)
    out = Path(args.out) if args.out else default_out(data["project"])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")

    print(out)
    counts = ", ".join(f"{len(tasks)} {status}" for status, tasks in data["columns"].items())
    print(f"rendered {sum(len(t) for t in data['columns'].values())} tasks ({counts})", file=sys.stderr)


if __name__ == "__main__":
    main()
