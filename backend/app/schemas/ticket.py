
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TicketCreate(BaseModel):
    subject: str = Field(
        ...,
        min_length=5,
        max_length=255,
    )

    description: str = Field(
        ...,
        min_length=10,
    )

    category: str = Field(
        default="general",
        max_length=100,
    )

    priority: str = Field(
        default="medium",
        pattern="^(low|medium|high|urgent)$",
    )
class TicketStatusUpdate(BaseModel):
    status: str = Field(
        ...,
        pattern="^(open|in_progress|resolved|closed)$"
    )


class TicketResponse(BaseModel):
    id: UUID
    organization_id: UUID
    customer_id: UUID
    subject: str
    description: str
    category: str
    priority: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TicketListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[TicketResponse]

