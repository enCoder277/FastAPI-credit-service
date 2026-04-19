from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime

from app.deps import get_db
from app.models import Plan, Credit, Payment

router = APIRouter(tags=["Analytics"])


@router.get("/plans_performance")
def plans_performance(
    date: str = Query(..., description="Format: YYYY-MM-DD"),
    db: Session = Depends(get_db)
):
    try:
        input_date = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

    month_start = input_date.replace(day=1)

    plans = db.query(Plan).filter(Plan.period == month_start).all()

    result = []

    for plan in plans:
        if plan.category_id == 3:
            actual = db.query(func.sum(Credit.body)).filter(
                Credit.issuance_date >= month_start,
                Credit.issuance_date <= input_date
            ).scalar() or 0

        elif plan.category_id == 4:
            actual = db.query(func.sum(Payment.sum)).filter(
                Payment.payment_date >= month_start,
                Payment.payment_date <= input_date
            ).scalar() or 0

        else:
            actual = 0

        percent = (actual / plan.sum * 100) if plan.sum else 0

        result.append({
            "period": plan.period,
            "category_id": plan.category_id,
            "plan_sum": plan.sum,
            "actual_sum": float(actual),
            "performance_percent": round(percent, 2)
        })

    return result

@router.get("/year_performance")
def year_performance(
    year: int,
    db: Session = Depends(get_db)
):
    credits_data = db.query(
        extract('month', Credit.issuance_date).label("month"),
        func.count(Credit.id).label("count"),
        func.sum(Credit.body).label("sum")
    ).filter(
        extract('year', Credit.issuance_date) == year
    ).group_by("month").all()

    payments_data = db.query(
        extract('month', Payment.payment_date).label("month"),
        func.count(Payment.id).label("count"),
        func.sum(Payment.sum).label("sum")
    ).filter(
        extract('year', Payment.payment_date) == year
    ).group_by("month").all()

    plans_data = db.query(Plan).filter(
        extract('year', Plan.period) == year
    ).all()

    credits_dict = {int(c.month): c for c in credits_data}
    payments_dict = {int(p.month): p for p in payments_data}

    plans_issue = {}
    plans_collection = {}

    for p in plans_data:
        month = p.period.month
        if p.category_id == 3:
            plans_issue[month] = p.sum
        elif p.category_id == 4:
            plans_collection[month] = p.sum

    total_credit_year = sum(c.sum or 0 for c in credits_data)
    total_payment_year = sum(p.sum or 0 for p in payments_data)

    result = []

    for month in range(1, 13):
        credit = credits_dict.get(month)
        payment = payments_dict.get(month)

        credit_count = credit.count if credit else 0
        credit_sum = float(credit.sum) if credit and credit.sum else 0

        payment_count = payment.count if payment else 0
        payment_sum = float(payment.sum) if payment and payment.sum else 0

        plan_issue = plans_issue.get(month, 0)
        plan_collection = plans_collection.get(month, 0)

        issue_percent = (credit_sum / plan_issue * 100) if plan_issue else 0
        collection_percent = (payment_sum / plan_collection * 100) if plan_collection else 0

        credit_year_percent = (credit_sum / total_credit_year * 100) if total_credit_year else 0
        payment_year_percent = (payment_sum / total_payment_year * 100) if total_payment_year else 0

        result.append({
            "month": month,
            "credit_count": credit_count,
            "credit_sum": credit_sum,
            "plan_issue": plan_issue,
            "issue_percent": round(issue_percent, 2),

            "payment_count": payment_count,
            "payment_sum": payment_sum,
            "plan_collection": plan_collection,
            "collection_percent": round(collection_percent, 2),

            "credit_year_percent": round(credit_year_percent, 2),
            "payment_year_percent": round(payment_year_percent, 2),
        })

    return result
