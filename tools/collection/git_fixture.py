"""Build trusted Git examples in fresh profile copies. Never open a submitted repo."""
import os
import subprocess

from catalog import check_package, copy_for_evaluation


def copy_inputs(profile, work, *versions):
    check_package(profile)
    if any("/" in name or "\\" in name or name in (".git", ".", "..")
           or (profile / name).exists() or (profile / name).is_symlink()
           for files in versions for name in files):
        raise ValueError("Небезопасный путь примера или конфликт с профилем")
    copy_for_evaluation(profile, work)


class Repository:
    def __init__(self, work):
        self.work = work
        self.env = dict(PATH=os.environ["PATH"], GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        for actor in ("AUTHOR", "COMMITTER"):
            self.env.update({f"GIT_{actor}_NAME": "Fixture", f"GIT_{actor}_EMAIL": "test@example.invalid",
                             f"GIT_{actor}_DATE": "2026-01-01T00:00:00Z"})
        self.git("init", "--template=", "-q", "-b", "main")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.work, env=self.env, check=True, stdout=subprocess.DEVNULL)

    def commit(self, files, title):
        for path, content in files.items():
            (self.work / path).write_text(content, encoding="utf-8")
        self.git("add", "--all")
        self.git("commit", "-qm", title)
