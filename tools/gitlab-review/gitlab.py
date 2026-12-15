"""Read only the signed-in user's GitLab feedback for workspace checkouts."""

import functools
import json
import re
import ssl
import subprocess
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener

# Display hints only. Confirmed selections come from explicit refs or an operator map.
MENTION = re.compile(r"(?<![\w#])(?:[A-Za-z][A-Za-z0-9_]*-\d+|(?:[\w.-]+(?:/[\w.-]+)*)?#\d+)(?!\w)")
SHA = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")


class DirectOnly(HTTPRedirectHandler):
    # Never forward PRIVATE-TOKEN to another URL (including SSO redirects).
    def redirect_request(self, *args):
        return None


class NotFound(ValueError):
    """A remote-tracking ref can outlive a commit on the server."""


class GitLab:
    def __init__(self, host, token):
        if not re.fullmatch(r"[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?", host) or ".." in host:
            raise ValueError("Укажите DNS-имя GitLab без схемы, порта и пути.")
        self.base = f"https://{host}"
        if not token or not token.isascii() or not token.isprintable() or " " in token:
            raise ValueError("Задайте GITLAB_TOKEN для синхронизации.")
        self.token = token
        context = ssl.create_default_context()
        self.client = build_opener(DirectOnly, HTTPSHandler(context=context))

    def get(self, path, **params):
        url = f"{self.base}/api/v4/{path}"
        if params:
            url += "?" + urlencode(params)
        request = Request(url, headers={"PRIVATE-TOKEN": self.token, "Accept": "application/json"})
        try:
            with self.client.open(request, timeout=25) as response:
                return json.load(response), response.headers.get("X-Next-Page")
        except HTTPError as exc:
            hint = {
                401: "Проверьте GITLAB_TOKEN.",
                403: "Проверьте право read_api и доступ к проекту.",
                404: "Проверьте проект, ревизию и права доступа.",
                429: "Превышен лимит запросов. Повторите позже.",
            }.get(exc.code, "Проверьте доступ к API.")
            error = NotFound if exc.code == 404 else ValueError
            raise error(f"GitLab HTTP {exc.code} ({path}). {hint}") from None
        except URLError as exc:
            if isinstance(exc.reason, ssl.SSLCertVerificationError):
                raise ValueError(f"Ошибка TLS для {self.base}. Проверьте цепочку сертификатов.") from None
            raise ValueError(f"Сервер {self.base} недоступен. Проверьте сеть и VPN.") from None
        except (OSError, ValueError):
            raise ValueError(f"Нет ответа JSON от {self.base}. Проверьте сеть, VPN и сертификат.") from None

    def pages(self, path, **params):
        page = 1
        while True:
            rows, following = self.get(path, page=page, per_page=100, **params)
            if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
                raise ValueError("Неожиданный формат списка GitLab.")
            yield from rows
            if following == "" or (following is None and len(rows) < 100):
                return
            if following is not None and following != str(page + 1):
                raise ValueError("Неверная пагинация GitLab.")
            page += 1


def git(repo, *args):
    result = subprocess.run(["git", "-C", repo, *args], capture_output=True,
                            encoding="utf-8", errors="replace")
    if result.returncode:
        raise ValueError(f"{repo.name} — ошибка git {args[0]}. Проверьте локальный репозиторий.")
    return result.stdout.rstrip("\n")


def checkouts(root):
    for repo in sorted(root.iterdir()):
        marker = repo / ".git"
        if (repo.name.startswith(".") or repo.is_symlink() or marker.is_symlink()
                or not marker.exists() or not repo.is_dir()):
            continue
        if Path(git(repo, "rev-parse", "--show-toplevel")).resolve() == repo:
            yield repo


def projects(root, host):
    found = {}
    for repo in checkouts(root):
        name = repo.name
        if "origin" not in git(repo, "remote").splitlines():
            continue
        remote = git(repo, "remote", "get-url", "origin")
        if remote.startswith(f"git@{host}:"):
            path = remote.split(":", 1)[1]
        else:
            url = urlsplit(remote)
            if url.scheme not in ("https", "ssh") or url.hostname != host:
                continue
            path = url.path.lstrip("/")
        path = path.removesuffix(".git")
        if not re.fullmatch(r"[\w.-]+(?:/[\w.-]+)+", path) or ".." in path:
            raise ValueError(f"{name} — проверьте адрес origin.")
        if path in found:
            raise ValueError(f"{name} — несколько каталогов одного проекта.")
        found[path] = repo
    if not found:
        raise ValueError(f"Нет репозиториев с origin на {host}.")
    return found


def text(value):
    # Keep line breaks, but never render terminal control sequences.
    return "".join(c for c in value if c.isprintable() or c in "\n\t")


def discussions(api, endpoint, url, user_id):
    for thread in api.pages(endpoint + "/discussions"):
        notes = [n for n in thread["notes"] if not n["system"]]
        if not notes or any(n.get("resolved") for n in notes):
            continue
        if not any(n["author"]["id"] != user_id for n in notes):
            continue
        if not any(n.get("resolvable") for n in notes) and notes[-1]["author"]["id"] == user_id:
            continue
        first = notes[0]
        pos = first.get("position") or {}
        yield {
            "id": thread["id"], "url": f"{url}#note_{int(first['id'])}",
            "file": text(pos.get("new_path") or pos.get("old_path") or ""),
            "line": pos.get("new_line") or pos.get("old_line"),
            "notes": [{"id": n["id"], "author": text(n["author"]["username"]),
                       "body": text(n["body"]), "updated": n["updated_at"]} for n in notes],
        }


def add(items, repo, project, suffix, title, branch, sha, url, threads):
    if not SHA.fullmatch(sha):
        raise ValueError(f"{repo.name} — GitLab не вернул SHA. Повторите позже.")
    if threads:
        ref = repo.name + suffix
        if ref in items:
            raise ValueError("Повторный идентификатор ревью. Повторите синхронизацию.")
        # A commit comment can also appear on the MR. Keep replies from the fuller view.
        unique = {}
        for thread in threads:
            key = thread["notes"][0]["id"]
            if key not in unique or len(thread["notes"]) > len(unique[key]["notes"]):
                unique[key] = thread
        items[ref] = dict(ref=ref, repo=repo.name, project=project, title=text(title),
                          issues=sorted(set(MENTION.findall(f"{branch} {title}"))),
                          branch=branch, sha=sha, url=url, threads=list(unique.values()))


def collect(api, user, repos):
    """Build a full snapshot before updating the database. Do not fetch or switch branches."""
    items, associated = {}, set()
    emails = {str(user.get(field) or "").lower() for field in ("email", "commit_email", "public_email")}
    authors = {}
    for path, repo in repos.items():
        config = subprocess.run(["git", "-C", repo, "config", "--get", "user.email"],
                                capture_output=True, text=True, check=False)
        authors[path] = (emails | {config.stdout.strip().lower()}) - {""}

    @functools.cache
    def commit_threads(path, sha):
        if not SHA.fullmatch(sha):
            raise ValueError("Неверный SHA коммита GitLab.")
        endpoint = f"projects/{quote(path, safe='')}/repository/commits/{sha}"
        return list(discussions(api, endpoint, f"{api.base}/{path}/-/commit/{sha}", user["id"]))

    for mr in api.pages("merge_requests", scope="created_by_me", state="opened"):
        if mr["author"]["id"] != user["id"]:
            continue
        if urlsplit(mr["web_url"]).hostname != urlsplit(api.base).hostname:
            continue
        path = urlsplit(mr["web_url"]).path.strip("/").split("/-/merge_requests/")[0]
        if path not in repos:
            continue
        iid = int(mr["iid"])
        endpoint = f"projects/{int(mr['project_id'])}/merge_requests/{iid}"
        url = f"{api.base}/{path}/-/merge_requests/{iid}"
        threads = list(discussions(api, endpoint, url, user["id"]))
        for commit in api.pages(endpoint + "/commits"):
            if (commit.get("author_email") or "").lower() in authors[path]:
                associated.add((path, commit["id"]))
                threads.extend(commit_threads(path, commit["id"]))
        add(items, repos[path], path, f"!{iid}", mr["title"], mr["source_branch"],
            mr["sha"], url, threads)

    # Cover direct feedback outside MRs without scanning every remote commit via the API.
    for path, repo in repos.items():
        history = git(repo, "log", "--remotes=origin", "--since=14.days", "--format=%H%x00%ae%x00%s")
        for record in history.split("\n") if history else ():
            sha, email, title = record.split("\0", 2)
            if (path, sha) in associated or email.lower() not in authors[path]:
                continue
            try:
                threads = commit_threads(path, sha)
            except NotFound:
                print(f"{repo.name}@{sha[:12]} — GitLab вернул 404. Проверьте доступ и ссылки origin.",
                      file=sys.stderr)
                continue
            add(items, repo, path, "@" + sha[:12], title, "", sha,
                f"{api.base}/{path}/-/commit/{sha}", threads)
    return items
