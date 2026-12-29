import argparse
import json
import subprocess
from pathlib import Path
from uuid import uuid4


def git(workspace: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(workspace), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def get_repository_root(workspace: Path) -> Path:
    root = git(workspace, "rev-parse", "--show-toplevel")
    return Path(root).resolve()


def ensure_clean_workspace(workspace: Path) -> None:
    status = git(
        workspace,
        "status",
        "--porcelain",
        "--untracked-files=all",
    )

    if status:
        raise RuntimeError("Original workspace contains uncommitted changes.")


def create_worktree(workspace: Path) -> dict:
    root = get_repository_root(workspace)

    ensure_clean_workspace(root)

    base_commit = git(root, "rev-parse", "HEAD")

    remediation_id = uuid4().hex[:12]

    worktree = root.parent / (f"{root.name}-remediation-{remediation_id}")

    if worktree.exists():
        raise RuntimeError("Worktree path already exists.")

    git(
        root,
        "worktree",
        "add",
        "--detach",
        str(worktree),
        base_commit,
    )

    return {
        "remediation_id": remediation_id,
        "original_workspace": str(root),
        "worktree": str(worktree.resolve()),
        "base_commit": base_commit,
        "status": "created",
    }


def main() -> None:
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--workspace",
        type=Path,
        required=True,
    )

    args = parser.parse_args()

    try:
        result = create_worktree(args.workspace)
        print(json.dumps(result, indent=2))

    except (
        RuntimeError,
        OSError,
        subprocess.CalledProcessError,
    ) as exc:
        parser.exit(1, f"Workspace creation failed: {exc}\n")


if __name__ == "__main__":
    main()
