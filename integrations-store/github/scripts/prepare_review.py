"""Prepare a read-only review of one GitHub PR via the operator's gh client."""
import argparse
import json
import re
import subprocess
import sys


def prepare(host, project, number, read, head=None):
    if (not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.-]*", host) or number < 1
            or not re.fullmatch(r"[\w-]+/[\w.-]+", project, re.ASCII) or project.split("/")[1] in (".", "..")):
        raise ValueError("Проверьте хост, owner/repo и номер PR")
    path = f"repos/{project}/pulls/{number}"

    def identity():
        pr = read(path)
        target, source = pr["base"], pr["head"]
        count = pr["changed_files"]
        if (pr["number"] != number or target["repo"]["full_name"].lower() != project.lower()
                or not source["repo"]["full_name"] or type(count) is not int or count < 0
                or any(not re.fullmatch("[0-9a-f]{40}", ref["sha"]) for ref in (target, source))
                or head is not None and head != source["sha"]):
            raise ValueError("Проверьте проект, номер и ревизии PR")
        return dict(target=target["sha"], head=source["sha"], source=source["repo"]["full_name"],
                    branch=target["ref"], count=count)

    start = identity()
    files, seen, gaps = [], set(), set()
    if start["count"] > 3000:
        gaps.add("file_limit")
    for page in range(1, 31):
        rows = read(f"{path}/files?per_page=100&page={page}")
        if not isinstance(rows, list) or len(rows) > 100:
            raise ValueError("Неожиданный формат страницы файлов")
        for row in rows:
            name = row["filename"]
            if not isinstance(name, str) or not name or name in seen:
                raise ValueError("Пустой или повторный путь PR")
            seen.add(name)
            old = row.get("previous_filename")
            if row["status"] == "renamed" and not old:
                gaps.add("missing_old_path")
            available = isinstance(row.get("patch"), str) and bool(row["patch"].strip())
            if not available:
                gaps.add("missing_patch")
            files.append(dict(path=name, old_path=old, status=row["status"], patch_available=available))
        if len(rows) < 100 or len(files) >= start["count"]:
            break
    if len(files) != start["count"]:
        gaps.add("file_count")
    if identity() != start:
        raise ValueError("PR изменился во время чтения")
    return dict(provider="github", host=host, project=project, number=number, **start,
                comparison=f"{start['target']}...{start['head']}", files=files, gaps=sorted(gaps))


def main():
    parser = argparse.ArgumentParser(description="Сверить состав PR без публикации")
    parser.add_argument("--host", required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--number", type=int, required=True)
    parser.add_argument("--head")
    args = parser.parse_args()

    def read(path):
        result = subprocess.run(["gh", "api", "--hostname", args.host, "--method", "GET", path],
                                stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=60)
        return json.loads(result.stdout)

    try:
        data = prepare(args.host, args.project, args.number, read, args.head)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError):
        sys.exit("Не удалось сверить PR. Проверьте проект, доступ, ревизии и полноту ответа gh.")
    print(json.dumps(data))
    return 2 if data["gaps"] else 0


if __name__ == "__main__":
    sys.exit(main())
