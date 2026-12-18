from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field
)


class WorkOrderCreate(BaseModel):

    Title: str = Field(
        min_length=3,
        max_length=200
    )

    Description: str = Field(
        min_length=5
    )

    Priority: Literal[
        "Low",
        "Medium",
        "High",
        "Critical"
    ]

    AssignedTo: str | None = Field(
        default=None,
        max_length=100
    )


class WorkOrderStatusUpdate(BaseModel):

    Status: Literal[
        "Open",
        "In Progress",
        "Resolved",
        "Closed"
    ]


class WorkOrderResponse(WorkOrderCreate):

    model_config = ConfigDict(
        from_attributes=True
    )

    WorkOrderId: int

    Status: str

    CreatedDate: datetime

    UpdatedDate: datetime | None


class SummaryResponse(BaseModel):

    WorkOrderId: int

    Summary: str
