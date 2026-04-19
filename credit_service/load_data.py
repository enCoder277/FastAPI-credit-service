import pandas as pd
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine, Base
from app import models

Base.metadata.create_all(bind=engine)


def read_csv(path: str) -> pd.DataFrame:
    return pd.read_csv(path, sep=None, engine='python')


def load_csv_to_db():
    db: Session = SessionLocal()

    try:
        df = read_csv("dictionary.csv")

        print("DICTIONARY COLUMNS:", df.columns.tolist())

        for _, row in df.iterrows():
            item = models.Dictionary(
                id=int(row["id"]) if "id" in row else None,
                name=row["name"]
            )
            db.merge(item)

        db.commit()
        print("Dictionary loaded")

        df = read_csv("users.csv")

        print("USERS COLUMNS:", df.columns.tolist())

        for _, row in df.iterrows():
            item = models.User(
                id=int(row["id"]) if "id" in row else None,
                login=row["login"],
                registration_date=pd.to_datetime(row["registration_date"], dayfirst=True)
            )
            db.merge(item)

        db.commit()
        print("Users loaded")

        df = read_csv("credits.csv")

        print("CREDITS COLUMNS:", df.columns.tolist())

        for _, row in df.iterrows():
            item = models.Credit(
                id=int(row["id"]) if "id" in row else None,
                user_id=int(row["user_id"]),
                issuance_date=pd.to_datetime(row["issuance_date"], dayfirst=True),
                return_date=pd.to_datetime(row["return_date"], dayfirst=True),
                actual_return_date=pd.to_datetime(row["actual_return_date"], dayfirst=True) if pd.notna(row["actual_return_date"]) else None,
                body=float(row["body"]),
                percent=float(row["percent"])
            )
            db.merge(item)

        db.commit()
        print("Credits loaded")

        df = read_csv("plans.csv")

        print("PLANS COLUMNS:", df.columns.tolist())

        for _, row in df.iterrows():
            item = models.Plan(
                id=int(row["id"]) if "id" in row else None,
                period=pd.to_datetime(row["period"], dayfirst=True),
                sum=float(row["sum"]),
                category_id=int(row["category_id"])
            )
            db.merge(item)

        db.commit()
        print("Plans loaded")


        df = read_csv("payments.csv")

        print("PAYMENTS COLUMNS:", df.columns.tolist())

        for _, row in df.iterrows():
            item = models.Payment(
                id=int(row["id"]) if "id" in row else None,
                sum=float(row["sum"]),
                payment_date=pd.to_datetime(row["payment_date"], dayfirst=True),
                credit_id=int(row["credit_id"]),
                type_id=int(row["type_id"])
            )
            db.merge(item)

        db.commit()
        print("Payments loaded")

    except Exception as e:
        db.rollback()
        print("ERROR:", e)

    finally:
        db.close()


if __name__ == "__main__":
    load_csv_to_db()