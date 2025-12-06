from pydantic import BaseModel


class ServiceStatus(BaseModel):
    name: str
    description: str | None = None
    unit_file_state: str | None = None
    active_state: str | None = None
    sub_state: str | None = None

