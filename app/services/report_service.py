from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.sale import Sale
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo



def get_sales_summary(db: Session):
    total_completed_sales = db.query(
        func.count(Sale.id)
    ).filter(
        Sale.status == "completed"
    ).scalar()

    total_revenue = db.query(
        func.coalesce(func.sum(Sale.total_amount), 0)
    ).filter(
        Sale.status == "completed"
    ).scalar()

    total_cancelled_sales = db.query(
        func.count(Sale.id)
    ).filter(
        Sale.status == "cancelled"
    ).scalar()

    total_cancelled_amount = db.query(
        func.coalesce(func.sum(Sale.total_amount), 0)
    ).filter(
        Sale.status == "cancelled"
    ).scalar()

    return {
        "total_completed_sales": total_completed_sales,
        "total_revenue": total_revenue,
        "total_cancelled_sales": total_cancelled_sales,
        "total_cancelled_amount": total_cancelled_amount
    }



def get_daily_sales_report(
    db: Session,
    report_date: date
):
    nigeria_timezone = ZoneInfo("Africa/Lagos")

    start_of_day = datetime.combine(
        report_date,
        time.min,
        tzinfo=nigeria_timezone
    )

    start_of_next_day = start_of_day + timedelta(days=1)

    start_utc = start_of_day.astimezone(timezone.utc)
    end_utc = start_of_next_day.astimezone(timezone.utc)

    completed_sales = db.query(
        Sale
    ).filter(
        Sale.status == "completed",
        Sale.created_at >= start_utc,
        Sale.created_at < end_utc
    ).all()

    cancelled_sales = db.query(
        Sale
    ).filter(
        Sale.status == "cancelled",
        Sale.created_at >= start_utc,
        Sale.created_at < end_utc
    ).all()

    total_revenue = sum(
        (sale.total_amount for sale in completed_sales),
        start=0
    )

    return {
        "report_date": report_date,
        "total_completed_sales": len(completed_sales),
        "total_revenue": total_revenue,
        "total_cancelled_sales": len(cancelled_sales)
    }



def get_payment_methods_report(db: Session):

    payment_report = db.query(
        Sale.payment_method,
        func.count(Sale.id).label("total_sales"),
        func.sum(Sale.total_amount).label("total_revenue")
    ).filter(
        Sale.status == "completed"
    ).group_by(
        Sale.payment_method
    ).all()

    return [
        {
            "payment_method": payment.payment_method,
            "total_sales": payment.total_sales,
            "total_revenue": payment.total_revenue
        }
        for payment in payment_report
    ]




def get_cancelled_sales_report(db: Session):

    cancelled_sales = db.query(
        Sale
    ).filter(
        Sale.status == "cancelled"
    ).order_by(
        Sale.cancelled_at.desc()
    ).all()

    return [
        {
            "sale_id": sale.id,
            "total_amount": sale.total_amount,
            "payment_method": sale.payment_method,
            "cancellation_reason": sale.cancellation_reason,
            "cancelled_at": sale.cancelled_at
        }
        for sale in cancelled_sales
    ]