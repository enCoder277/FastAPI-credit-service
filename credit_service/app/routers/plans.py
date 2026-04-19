from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
import pandas as pd

from app.deps import get_db
from app.models import Plan, Dictionary

router = APIRouter(tags=["Plans"])


@router.post("/plans_insert")
def plans_insert(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        if file.filename.endswith(".csv"):
            df = pd.read_csv(file.file)
        else:
            df = pd.read_excel(file.file)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid file")

    required_columns = {"period", "sum"}
    if not required_columns.issubset(df.columns):
        raise HTTPException(
            status_code=400,
            detail="Missing required columns: period, sum"
        )

    if "category_id" not in df.columns and "category" not in df.columns:
        raise HTTPException(
            status_code=400,
            detail="Missing column: 'category' (name) or 'category_id'"
        )

    for _, row in df.iterrows():
        try:
            period = pd.to_datetime(row["period"], dayfirst=True)
        except Exception:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid date format: {row['period']}"
            )

        if period.day != 1:
            raise HTTPException(
                status_code=400,
                detail=f"Period must be first day of month: {period}"
            )

        if pd.isna(row["sum"]):
            raise HTTPException(
                status_code=400,
                detail="Sum cannot be empty"
            )

        if "category_id" in df.columns:
            category_id = int(row["category_id"])
        else:
            category_name = str(row["category"]).strip()
            category = db.query(Dictionary).filter(
                Dictionary.name == category_name
            ).first()

            if not category:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unknown category: '{category_name}'"
                )

            category_id = category.id

        existing = db.query(Plan).filter(
            Plan.period == period,
            Plan.category_id == category_id
        ).first()

        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"Plan already exists for period={period.date()} and category_id={category_id}"
            )

        plan = Plan(
            period=period,
            sum=float(row["sum"]),
            category_id=category_id
        )

        db.add(plan)

    db.commit()

    return {"message": "Plans successfully inserted"}