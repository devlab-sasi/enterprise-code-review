import subprocess

from pathlib import Path


class GitService:

    def __init__(self, workspace: Path):

        self.workspace = workspace.resolve(strict=True)

    def execute(self, *args: str) -> str:

        result = subprocess.run(
            [
                "git",
                "-C",
                str(self.workspace),
                *args,
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )

        return result.stdout

    def get_head(self) -> str:

        return self.execute(
            "rev-parse",
            "HEAD",
        ).strip()

    def get_changed_files(self) -> dict:

        output = self.execute(
            "diff",
            "HEAD",
            "--name-status",
            "--no-renames",
            "-z",
        )

        fields = output.split("\0")

        if fields and fields[-1] == "":
            fields.pop()

        changes = []

        for index in range(0, len(fields), 2):

            changes.append(
                {
                    "status": fields[index],
                    "file": fields[index + 1],
                }
            )

        untracked_output = self.execute(
            "ls-files",
            "--others",
            "--exclude-standard",
            "-z",
        )

        untracked = [
            file_name for file_name in untracked_output.split("\0") if file_name
        ]

        return {
            "workspace": str(self.workspace),
            "head": self.get_head(),
            "tracked_changes": changes,
            "untracked_files": untracked,
        }

    def validate_scope(
        self,
        approved_files: list[str],
    ) -> dict:

        result = self.get_changed_files()

        approved = set(approved_files)

        violations = []

        for change in result["tracked_changes"]:

            file_name = change["file"]

            if file_name not in approved or change["status"] != "M":
                violations.append(change)

        for file_name in result["untracked_files"]:

            violations.append(
                {
                    "status": "untracked",
                    "file": file_name,
                }
            )

        # Reject permission and file-mode changes.
        summary = self.execute(
            "diff",
            "HEAD",
            "--summary",
            "--no-renames",
        )

        if summary.strip():
            violations.append(
                {
                    "status": "structural_change",
                    "details": summary.strip(),
                }
            )

        return {
            **result,
            "scope_valid": not violations,
            "violations": violations,
        }
