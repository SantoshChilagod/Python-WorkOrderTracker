from datetime import datetime

from sqlalchemy import (
    Integer,
    Unicode,
    UnicodeText,
    DateTime,
    func
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column
)

from app.database import Base


class WorkOrder(Base):

    __tablename__ = "WorkOrders"

    WorkOrderId: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    Title: Mapped[str] = mapped_column(
        Unicode(200),
        nullable=False
    )

    Description: Mapped[str] = mapped_column(
        UnicodeText,
        nullable=False
    )

    Priority: Mapped[str] = mapped_column(
        Unicode(20),
        nullable=False
    )

    Status: Mapped[str] = mapped_column(
        Unicode(20),
        nullable=False,
        server_default="Open"
    )

    AssignedTo: Mapped[str | None] = mapped_column(
        Unicode(100),
        nullable=True
    )

    CreatedDate: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.current_timestamp()
    )

    UpdatedDate: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )