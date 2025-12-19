from pydantic import BaseModel, Field
from typing import Any

class CreateTopicRequest(BaseModel):
    name: str = Field(min_length=1, max_length=249)
    partitions: int = Field(ge=1, le=10000)
    replication_factor: int = Field(ge=1, le=20)
    configs: dict[str, str] | None = None

class CreateTopicsRequest(BaseModel):
    topics: list[CreateTopicRequest] = Field(min_length=1)

class AlterTopicConfigRequest(BaseModel):
    configs: dict[str, str] = Field(min_length=1)

class HealthResponse(BaseModel):
    status: str
