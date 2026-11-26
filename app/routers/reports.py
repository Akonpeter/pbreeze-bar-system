from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_roles
from app.services.report_service import (
    get_sales_summary,
    get_daily_sales_report,
    get_payment_methods_report,
    get_cancelled_sales_report
)
from datetime import date


router = APIRouter(
    prefix="/reports",
    tags=["Sales Reports"]
)



@router.get("/test")
def test_reports_router():
    return {
        "message": "Sales Reports router is working"
    }


@router.get("/sales/summary")
def sales_summary(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "manager"))
):
    return get_sales_summary(db)



@router.get("/sales/daily")
def daily_sales_report(
    report_date: date,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "manager"))
):
    return get_daily_sales_report(
        db,
        report_date
    )


@router.get("/sales/payment-methods")
def payment_methods_report(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "manager"))
):
    return get_payment_methods_report(db)



@router.get("/sales/cancelled")
def cancelled_sales_report(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "manager"))
):
    return get_cancelled_sales_report(db)