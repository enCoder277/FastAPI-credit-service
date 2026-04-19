# Credit Service API

REST API service for managing credits, payments and plans. Built with FastAPI + MySQL.

## Stack

- Python 3.11
- FastAPI
- SQLAlchemy
- MySQL 8.0
- Docker / Docker Compose

## Running with Docker

```bash
docker-compose up --build
```

API will be available at: http://localhost:8000

Swagger documentation: http://localhost:8000/docs

## Loading Test Data

Once the containers are running, execute:

```bash
docker exec credit_api python load_data.py
```

## Environment Variables

| Variable | Default value |
|---|---|
| `DATABASE_URL` | `mysql+pymysql://root:password@db:3306/credit_db` |

## API Endpoints

### GET `/user_credits/{user_id}`
Returns a list of credits for a given client.

For **closed** credits:
- Issuance and return date
- Credit body and accrued interest
- Total payments sum

For **open** credits:
- Issuance date and due date
- Number of overdue days
- Credit body and accrued interest
- Body payments sum and interest payments sum

**Example:**
```
GET /user_credits/1
```

---

### POST `/plans_insert`
Uploads plans for a new month from an Excel or CSV file.

File must contain columns: `period`, `sum`, `category` (or `category_id`).

Validations:
- `period` must be the first day of the month
- `sum` cannot be empty
- a plan with the same month and category must not already exist in the DB

**Example request:**
```
POST /plans_insert
Content-Type: multipart/form-data
file: plans.xlsx
```

---

### GET `/plans_performance?date=YYYY-MM-DD`
Returns plan performance information as of the given date.

Response includes: plan month, category, planned sum, actual sum and performance %.

**Example:**
```
GET /plans_performance?date=2021-06-15
```

---

### GET `/year_performance?year=YYYY`
Returns summary information grouped by month for a given year.

Response includes per month:
- Credit count and sum, issuance plan, performance %
- Payment count and sum, collection plan, performance %
- Credit sum as % of annual credit sum
- Payment sum as % of annual payment sum

**Example:**
```
GET /year_performance?year=2021
```