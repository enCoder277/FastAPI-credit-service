from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date

from app.deps import get_db
from app.models import User, Credit, Payment

router = APIRouter(tags=["Users"])


@router.get("/user_credits/{user_id}")
def get_user_credits(user_id: int, db: Session = Depends(get_db)):
    credits = db.query(Credit).filter(Credit.user_id == user_id).all()

    result = []
    today = date.today()

    for credit in credits:
        is_closed = credit.actual_return_date is not None

        total_payments = (
            db.query(func.sum(Payment.sum))
            .filter(Payment.credit_id == credit.id)
            .scalar()
            or 0
        )

        body_payments = (
            db.query(func.sum(Payment.sum))
            .filter(
                Payment.credit_id == credit.id,
                Payment.type_id == 1  # body
            )
            .scalar()
            or 0
        )

        percent_payments = (
            db.query(func.sum(Payment.sum))
            .filter(
                Payment.credit_id == credit.id,
                Payment.type_id == 2  # percent
            )
            .scalar()
            or 0
        )

        overdue_days = 0
        if not is_closed and credit.return_date < today:
            overdue_days = (today - credit.return_date).days

        if is_closed:
            item = {
                "issuance_date": credit.issuance_date,
                "is_closed": True,
                "return_date": credit.actual_return_date,
                "body": credit.body,
                "percent": credit.percent,
                "total_payments": float(total_payments),
            }
        else:
            item = {
                "issuance_date": credit.issuance_date,
                "is_closed": False,
                "return_date": credit.return_date,
                "overdue_days": overdue_days,
                "body": credit.body,
                "percent": credit.percent,
                "body_payments": float(body_payments),
                "percent_payments": float(percent_payments),
            }

        result.append(item)

    return result
