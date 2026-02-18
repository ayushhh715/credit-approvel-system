# Credit Approval System

Backend for a Credit Approval System using Django, Django Rest Framework, PostgreSQL, Celery, and Redis.

## Setup

1. **Clone the repository.**
2. **Environment Configuration**:
   Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
   Modify `.env` if necessary (e.g. `DATA_DIR` path).

3. **Data Files**:
   Place `customer_data.xlsx` and `loan_data.xlsx` in the `data/` directory.
   The directory `data` is mounted to `/data` in the container.

4. **Build and Run**:
   ```bash
   docker-compose up --build
   ```
   This command will:
   - Build docker images for web, celery worker, celery beat.
   - Start PostgreSQL and Redis.
   - Apply database migrations.
   - Trigger the data ingestion task (reads Excel files from `data/` and populates the database).
   - Start the Django development server on port 8000.

   **Note**: The ingestion task runs asynchronously via Celery. Check celery worker logs to see progress.

## API Documentation

### 1. Register Customer
Registers a new customer. `approved_limit` is automatically calculated based on salary.

**Endpoint**: `POST /register`

**Request Body**:
```json
{
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "1234567890",
    "monthly_salary": 50000
}
```

**Curl**:
```bash
curl -X POST http://localhost:8000/register \
     -H "Content-Type: application/json" \
     -d '{"first_name": "John", "last_name": "Doe", "phone_number": "1234567890", "monthly_salary": 50000}'
```

### 2. Check Loan Eligibility
Checks if a customer is eligible for a loan based on credit score.

**Endpoint**: `POST /check-eligibility`

**Request Body**:
```json
{
    "customer_id": 1,
    "loan_amount": 50000,
    "interest_rate": 12,
    "tenure": 12
}
```

**Curl**:
```bash
curl -X POST http://localhost:8000/check-eligibility \
     -H "Content-Type: application/json" \
     -d '{"customer_id": 1, "loan_amount": 50000, "interest_rate": 12, "tenure": 12}'
```

### 3. Create Loan
Creates a loan for a customer if eligible.

**Endpoint**: `POST /create-loan`

**Request Body**:
```json
{
    "customer_id": 1,
    "loan_amount": 50000,
    "interest_rate": 12,
    "tenure": 12
}
```

**Curl**:
```bash
curl -X POST http://localhost:8000/create-loan \
     -H "Content-Type: application/json" \
     -d '{"customer_id": 1, "loan_amount": 50000, "interest_rate": 12, "tenure": 12}'
```

### 4. View Loan Details
Retrieve details of a specific loan and its associated customer.

**Endpoint**: `GET /view-loan/{loan_id}`

**Curl**:
```bash
curl http://localhost:8000/view-loan/1
```

### 5. View Loans by Customer
List all loans for a specific customer.

**Endpoint**: `GET /view-loans/{customer_id}`

**Curl**:
```bash
curl http://localhost:8000/view-loans/1
```

## Testing

To run the application and test APIs:
1. Ensure docker containers are running.
2. Use `curl` or Postman to hit the endpoints above.
3. Verify data ingestion by checking logs or querying the database.

## Notes
- **Ingestion**: The system automatically ingests data from Excel files on startup. To re-run manually, you can execute:
  ```bash
  docker-compose exec web python manage.py ingest_data
  ```
- **Credit Score**: Calculated dynamically based on loan history, repayment behavior, and current debt.
