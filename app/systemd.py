from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Iterable, Mapping

SERVICE_DIR = Path(os.environ.get("SYSTEMD_USER_DIR", Path.home() / ".config/systemd/user"))


class SystemdError(RuntimeError):
    """Raised when a systemctl command fails."""


def list_services() -> list[str]:
    """Return service file names in the user systemd directory."""
    if not SERVICE_DIR.exists():
        return []

    return sorted(p.name for p in SERVICE_DIR.glob("*.service") if p.is_file())


def _run_systemctl(args: Iterable[str]) -> subprocess.CompletedProcess[str]:
    cmd = ["systemctl", "--user", *args]
    return subprocess.run(cmd, capture_output=True, text=True)


def get_service_status(service: str) -> Mapping[str, str | None]:
    """Return a mapping of key service properties."""
    result = _run_systemctl(
        [
            "show",
            service,
            "--no-pager",
            "--property=UnitFileState,ActiveState,SubState,Description",
        ]
    )

    if result.returncode != 0:
        raise SystemdError(result.stderr.strip() or f"systemctl show failed for {service}")

    status: dict[str, str | None] = {
        "UnitFileState": None,
        "ActiveState": None,
        "SubState": None,
        "Description": None,
    }
    for line in result.stdout.splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key in status:
            status[key] = value or None
    return status


def control_service(service: str, action: str) -> None:
    """Start, stop, restart, enable, or disable a service."""
    if action not in {"start", "stop", "restart", "enable", "disable"}:
        raise ValueError(f"Unsupported action: {action}")

    result = _run_systemctl([action, service])
    if result.returncode != 0:
        raise SystemdError(result.stderr.strip() or f"systemctl {action} failed for {service}")


def get_service_logs(service: str, lines: int = 200) -> list[str]:
    """Return the latest journal logs for a service."""
    result = subprocess.run(
        [
            "journalctl",
            "--user",
            "--unit",
            service,
            f"--lines={lines}",
            "--no-pager",
            "--output=short",
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise SystemdError(result.stderr.strip() or f"journalctl failed for {service}")

    # Splitlines keeps ordering newest last (journalctl default).
    return [line for line in result.stdout.splitlines() if line]

