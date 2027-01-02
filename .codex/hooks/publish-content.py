"""Launch the blog publisher from a local Codex SessionEnd hook."""

import fcntl
import os
from pathlib import Path
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[2]
MAIN = "refs/heads/main"
CONTENT = "content/"


def git(*args):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    result = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        check=True,
        timeout=60,
    )
    return result.stdout


def common_git_dir():
    return Path(os.fsdecode(git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()))


def publish():
    if git("branch", "--show-current").strip() != b"main":
        return "Skipped: local branch is not main."

    for operation in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge",
                      "rebase-apply", "sequencer"):
        path = os.fsdecode(git("rev-parse", "--git-path", operation).strip())
        if (ROOT / path).exists():
            return "Skipped: another Git operation is in progress."

    if not git("status", "--porcelain", "--untracked-files=normal", "--", CONTENT):
        return "Skipped: no changes under content/."

    base = git("rev-parse", MAIN).strip()
    remote = git("ls-remote", "--exit-code", "origin", MAIN).split()
    if remote != [base, MAIN.encode()] or git("rev-parse", "HEAD").strip() != base:
        return "Skipped: local main differs from origin/main. No commits were pushed."

    # Include new content files. The path-limited commit excludes other staged files.
    git("add", "-A", "--", CONTENT)
    message = f"Publish blog content from Codex ({uuid.uuid4().hex[:12]})"
    git("commit", "--only", "-m", message, "--", CONTENT)

    commit = git("rev-parse", MAIN).strip()
    parents = git("rev-list", "--parents", "-n", "1", commit.decode()).split()
    subject = git("show", "-s", "--format=%s", commit.decode()).strip()
    paths = git(
        "diff-tree", "--no-commit-id", "--no-renames", "--name-only", "-r", "-z",
        base.decode(), commit.decode(),
    ).rstrip(b"\0").split(b"\0")
    if parents != [commit, base] or subject != message.encode() or not all(
        path.startswith(b"content/") for path in paths
    ):
        return "Skipped push: the new commit failed the parent or path check."

    # Bind the push to both verified commits. The checked commit is a direct child,
    # and the lease rejects a concurrent change to the remote branch.
    git(
        "push", "--no-follow-tags", "--recurse-submodules=no",
        f"--force-with-lease={MAIN}:{base.decode()}",
        "origin", f"{commit.decode()}:{MAIN}",
    )
    return f"Published {commit.decode()} to origin/main."


def run_worker():
    with (common_git_dir() / "codex-blog-publish.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("Skipped: another blog publisher is already running.", flush=True)
            return
        print(publish(), flush=True)


def launch_worker():
    # SessionEnd has a short deadline. Keep network I/O in a detached worker.
    with (common_git_dir() / "codex-blog-publish.log").open("ab") as log:
        subprocess.Popen(
            [sys.executable, str(Path(__file__).resolve()), "--worker"],
            cwd=ROOT,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=log,
            start_new_session=True,
        )


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--worker"]:
            run_worker()
        else:
            launch_worker()
    except subprocess.CalledProcessError as error:
        print(os.fsdecode(error.stderr).strip() or str(error), file=sys.stderr)
        sys.exit(1)
    except (OSError, subprocess.TimeoutExpired) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
