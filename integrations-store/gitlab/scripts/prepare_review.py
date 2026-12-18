"""Prepare a read-only review of one GitLab MR diff version via the operator's glab."""
import argparse
import json
import re
import subprocess
import sys
from urllib.parse import quote, urlsplit


def prepare(host, project, number, version, read, head=None):
    if (not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.-]*", host) or min(number, version) < 1
            or "/" not in project or any(not re.fullmatch(r"[\w.-]+", item) or item in (".", "..")
                                         for item in project.split("/"))):
        raise ValueError("Проверьте хост, путь проекта, IID и версию MR")
    path = f"projects/{quote(project, safe='')}/merge_requests/{number}"
    mr = read(path)
    url = urlsplit(mr["web_url"])
    if (mr["iid"] != number or url.hostname != host.lower()
            or url.path != f"/{project}/-/merge_requests/{number}"
            or mr["project_id"] != mr["target_project_id"] or not mr["source_project_id"]):
        raise ValueError("Проверьте исходный и целевой проекты MR")
    data = read(f"{path}/versions/{version}")
    base, target, tip = (data[key + "_commit_sha"] for key in ("base", "start", "head"))
    if (data["id"] != version or data["merge_request_id"] != mr["id"]
            or any(not re.fullmatch("[0-9a-f]{40}", sha) for sha in (base, target, tip))
            or head is not None and head != tip):
        raise ValueError("Проверьте версию и ревизии MR")
    files, seen, gaps = [], set(), set()
    if data["state"] != "collected" or data.get("overflow"):
        gaps.add("version_incomplete")
    rows = data.get("diffs")
    if not isinstance(rows, list):
        rows = []
        gaps.add("missing_diffs")
    if str(data.get("real_size")) != str(len(rows)):
        gaps.add("file_count")
    for row in rows:
        old, name = row["old_path"], row["new_path"]
        if not old or not name or (old, name) in seen:
            raise ValueError("Пустой или повторный путь MR")
        seen.add((old, name))
        reasons = [key for key in ("collapsed", "too_large") if row.get(key)]
        if not isinstance(row.get("diff"), str) or not row["diff"].strip():
            reasons.append("missing_patch")
        gaps.update(reasons)
        files.append(dict(path=name, old_path=old, deleted=row["deleted_file"], gaps=reasons))
    return dict(provider="gitlab", host=host, project=project, number=number, version=version,
                source_project_id=mr["source_project_id"], target_project_id=mr["target_project_id"],
                target=target, base=base, head=tip, comparison=f"{base}..{tip}",
                count=data.get("real_size"), files=files, gaps=sorted(gaps))


def main():
    parser = argparse.ArgumentParser(description="Сверить состав версии MR без публикации")
    parser.add_argument("--host", required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--number", type=int, required=True)
    parser.add_argument("--version", type=int, required=True)
    parser.add_argument("--head")
    args = parser.parse_args()

    def read(path):
        result = subprocess.run(["glab", "api", "--hostname", args.host, "--method", "GET", path],
                                stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=60)
        return json.loads(result.stdout)

    try:
        data = prepare(args.host, args.project, args.number, args.version, read, args.head)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError):
        sys.exit("Не удалось сверить MR. Проверьте проект, доступ, версию и полноту ответа glab.")
    print(json.dumps(data))
    return 2 if data["gaps"] else 0


if __name__ == "__main__":
    sys.exit(main())
