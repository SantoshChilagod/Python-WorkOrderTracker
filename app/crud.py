from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import WorkOrder
from app.schemas import WorkOrderCreate


# CREATE WORK ORDER
def create_workorder(
    db: Session,
    workorder: WorkOrderCreate
):

    db_workorder = WorkOrder(
        **workorder.model_dump(),
        Status="Open"
    )

    db.add(db_workorder)

    db.commit()

    db.refresh(db_workorder)

    return db_workorder


# GET ALL WORK ORDERS
def get_all_workorders(db: Session):

    statement = (
        select(WorkOrder)
        .order_by(WorkOrder.WorkOrderId.desc())
    )

    return db.scalars(statement).all()


# GET WORK ORDER BY ID
def get_workorder_by_id(
    db: Session,
    workorder_id: int
):

    return db.get(
        WorkOrder,
        workorder_id
    )


# UPDATE WORK ORDER STATUS
def update_workorder_status(
    db: Session,
    workorder: WorkOrder,
    new_status: str
):

    workorder.Status = new_status

    workorder.UpdatedDate = (
        datetime.now(timezone.utc)
        .replace(tzinfo=None)
    )

    db.commit()

    db.refresh(workorder)

    return workorder