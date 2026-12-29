import json
import os

from datetime import datetime, timezone
from pathlib import Path


class AuditLogger:

    def __init__(self, log_file: Path):
        self.log_file = log_file

    def log(
        self,
        event_type: str,
        status: str,
        details: dict,
    ) -> None:

        self.log_file.parent.mkdir(
            parents=True,
            exist_ok=True,
            mode=0o700,
        )

        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "status": status,
            "details": details,
        }

        flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW

        fd = os.open(
            self.log_file,
            flags,
            0o600,
        )

        with os.fdopen(fd, "a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")


def audit_event(
    event_type: str,
    status: str,
    details: dict,
) -> None:

    log_path = os.environ.get("ECR_AUDIT_LOG")

    if not log_path:
        return

    AuditLogger(Path(log_path)).log(
        event_type,
        status,
        details,
    )
