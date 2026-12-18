from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    status
)

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.database import get_db
from app import crud, schemas
from app.ai_service import summarize_workorder


app = FastAPI(
    title="Python Work Order Tracker",
    description="Work Order Management API",
    version="1.0.0"
)


# HEALTH CHECK
@app.get("/health")
def health_check():

    return {
        "status": "Running"
    }


# CREATE WORK ORDER
@app.post(
    "/workorders",
    response_model=schemas.WorkOrderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_workorder(
    workorder: schemas.WorkOrderCreate,
    db: Session = Depends(get_db)
):

    try:

        return crud.create_workorder(
            db,
            workorder
        )

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=503,
            detail="Database operation failed"
        )


# GET ALL WORK ORDERS
@app.get(
    "/workorders",
    response_model=list[schemas.WorkOrderResponse]
)
def get_all_workorders(
    db: Session = Depends(get_db)
):

    try:

        return crud.get_all_workorders(db)

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Database operation failed"
        )


# GET WORK ORDER BY ID
@app.get(
    "/workorders/{workorder_id}",
    response_model=schemas.WorkOrderResponse
)
def get_workorder_by_id(
    workorder_id: int,
    db: Session = Depends(get_db)
):

    try:

        workorder = crud.get_workorder_by_id(
            db,
            workorder_id
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Database operation failed"
        )

    if workorder is None:

        raise HTTPException(
            status_code=404,
            detail="Work order not found"
        )

    return workorder


# UPDATE WORK ORDER STATUS
@app.patch(
    "/workorders/{workorder_id}/status",
    response_model=schemas.WorkOrderResponse
)
def update_workorder_status(
    workorder_id: int,
    data: schemas.WorkOrderStatusUpdate,
    db: Session = Depends(get_db)
):

    try:

        workorder = crud.get_workorder_by_id(
            db,
            workorder_id
            
        )

        if workorder is None:

            raise HTTPException(
                status_code=404,
                detail="Work order not found"
            )

        return crud.update_workorder_status(
            db,
            workorder,
            data.Status
        )

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=503,
            detail="Database operation failed"
        )


# AI SUMMARY
@app.post(
    "/workorders/{workorder_id}/summarize",
    response_model=schemas.SummaryResponse
)
async def summarize_workorder_endpoint(
    workorder_id: int,
    db: Session = Depends(get_db)
):

    try:

        workorder = crud.get_workorder_by_id(
            db,
            workorder_id
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Database operation failed"
        )

    if workorder is None:

        raise HTTPException(
            status_code=404,
            detail="Work order not found"
        )

    summary = await summarize_workorder(
        workorder.Description
    )

    return {
        "WorkOrderId": workorder.WorkOrderId,
        "Summary": summary
    }