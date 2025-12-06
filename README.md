# Systemd User Service Dashboard

FastAPI web UI to monitor and control user-level systemd services (e.g., the services in `~/.config/systemd/user`). Built with [uv](https://github.com/astral-sh/uv) for dependency management.

## Prerequisites

- Python 3.11+
- `uv` installed (`pip install uv` or download from the uv releases)
- User session with `systemctl --user` available

## Setup

```bash
cd /home/zetaphor/Code/systemd-model-switcher
uv venv
source .venv/bin/activate
uv sync
```

## Run the app

```bash
# from the repo root
uv run uvicorn app.main:app --reload --port 8000
```

Then open http://127.0.0.1:8000 to view the dashboard.

> The assistant is not running the server per your preference—execute the command yourself when ready.

## Configuration

- Services are read from `~/.config/systemd/user` by default.
- To point at a different directory, set `SYSTEMD_USER_DIR` before starting:

```bash
export SYSTEMD_USER_DIR=/path/to/custom/services
```

## API

- `GET /api/services` — list services with their states.
- `POST /api/services/{service}/{action}` — perform `start|stop|restart|enable|disable` on a service.
- `GET /api/services/{service}/logs?lines=200` — fetch recent journal logs for a service.

## Notes

- Commands are executed with `systemctl --user`, so this app should be run in the same user session that owns the services.
- Errors from systemd are surfaced in the API responses and the UI status bar.

