from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from .schemas import ServiceLogs, ServiceStatus
from .systemd import SERVICE_DIR, SystemdError, control_service, get_service_logs, get_service_status, list_services

app = FastAPI(title="Systemd User Services")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "service_dir": str(SERVICE_DIR)},
    )


@app.get("/api/services", response_model=list[ServiceStatus])
async def service_statuses() -> list[ServiceStatus]:
    services = list_services()
    statuses: list[ServiceStatus] = []
    for name in services:
        try:
            data = get_service_status(name)
            statuses.append(
                ServiceStatus(
                    name=name,
                    description=data.get("Description"),
                    unit_file_state=data.get("UnitFileState"),
                    active_state=data.get("ActiveState"),
                    sub_state=data.get("SubState"),
                )
            )
        except SystemdError as exc:
            statuses.append(
                ServiceStatus(
                    name=name,
                    description=str(exc),
                    unit_file_state="error",
                    active_state="unknown",
                    sub_state=None,
                )
            )
    return statuses


@app.get("/api/services/{service}/logs", response_model=ServiceLogs)
async def service_logs(service: str, lines: int = 200) -> ServiceLogs:
    services = list_services()
    if service not in services:
        raise HTTPException(status_code=404, detail=f"Service {service} not found in {SERVICE_DIR}")

    try:
        logs = get_service_logs(service, lines=lines)
    except SystemdError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return ServiceLogs(service=service, logs=logs)


@app.post("/api/services/{service}/{action}", response_model=ServiceStatus)
async def operate_service(service: str, action: str) -> ServiceStatus:
    services = list_services()
    if service not in services:
        raise HTTPException(status_code=404, detail=f"Service {service} not found in {SERVICE_DIR}")

    try:
        control_service(service, action)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except SystemdError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    data = get_service_status(service)
    return ServiceStatus(
        name=service,
        description=data.get("Description"),
        unit_file_state=data.get("UnitFileState"),
        active_state=data.get("ActiveState"),
        sub_state=data.get("SubState"),
    )

