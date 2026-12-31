
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, IPvAnyAddress, ConfigDict


class DeviceCreate(BaseModel):
    hostname: str = Field(min_length=1, max_length=100)
    ip_address: IPvAnyAddress
    operating_system: str = Field(min_length=1, max_length=100)
    device_type: str = Field(min_length=1, max_length=50)
    description: str | None = None


class DeviceUpdate(BaseModel):
    hostname: str | None = Field(default=None, min_length=1, max_length=100)
    ip_address: IPvAnyAddress | None = None
    operating_system: str | None = None
    device_type: str | None = None
    description: str | None = None
    status: Literal["online", "offline", "unknown"] | None = None


class DeviceResponse(BaseModel):
    id: int
    hostname: str
    ip_address: str
    operating_system: str
    device_type: str
    status: str
    agent_installed: bool
    description: str | None = None
    created_at: datetime
    last_seen: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
