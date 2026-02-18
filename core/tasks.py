import pandas as pd
from celery import shared_task
from django.conf import settings
import os
from .models import Customer, Loan
from django.db import transaction

@shared_task
def ingest_data_task():
    data_dir = getattr(settings, 'DATA_DIR', '/data')
    customer_file = os.path.join(data_dir, 'customer_data.xlsx')
    loan_file = os.path.join(data_dir, 'loan_data.xlsx')

    print(f"Starting ingestion from {data_dir}...")

    # Process Customer Data
    if os.path.exists(customer_file):
        try:
            df_cust = pd.read_excel(customer_file)
            print(f"Found {len(df_cust)} customers to process.")
            
            customers_to_create = []
            customers_to_update = [] # If using bulk_update
            
            # Using update_or_create inside a transaction for safety
            with transaction.atomic():
                for _, row in df_cust.iterrows():
                    # Handle potential float/string issues
                    customer_id = int(row['Customer ID']) if 'Customer ID' in row else int(row.get('customer_id', 0))
                    
                    defaults = {
                        'first_name': row.get('First Name', row.get('first_name')),
                        'last_name': row.get('Last Name', row.get('last_name')),
                        'phone_number': str(row.get('Phone Number', row.get('phone_number'))),
                        'monthly_salary': int(row.get('Monthly Salary', row.get('monthly_salary'))),
                        'approved_limit': int(row.get('Approved Limit', row.get('approved_limit'))),
                        'current_debt': float(row.get('Current Debt', row.get('current_debt', 0))),
                    }
                    
                    Customer.objects.update_or_create(
                        customer_id=customer_id,
                        defaults=defaults
                    )
            print("Customer data ingestion completed.")

        except Exception as e:
            print(f"Error processing customer file: {e}")
    else:
        print(f"File not found: {customer_file}")

    # Process Loan Data
    if os.path.exists(loan_file):
        try:
            df_loan = pd.read_excel(loan_file)
            print(f"Found {len(df_loan)} loans to process.")
            
            with transaction.atomic():
                for _, row in df_loan.iterrows():
                    customer_id = int(row.get('Customer ID', row.get('customer_id')))
                    loan_id = int(row.get('Loan ID', row.get('loan_id')))
                    
                    # Ensure customer exists (should be handled by previous step mostly)
                    try:
                        customer = Customer.objects.get(customer_id=customer_id)
                    except Customer.DoesNotExist:
                        print(f"Customer {customer_id} not found for loan {loan_id}, skipping.")
                        continue

                    defaults = {
                        'customer': customer,
                        'loan_amount': float(row.get('Loan Amount', row.get('loan_amount'))),
                        'tenure': int(row.get('Tenure', row.get('tenure'))),
                        'interest_rate': float(row.get('Interest Rate', row.get('interest_rate'))),
                        'monthly_repayment': float(row.get('Monthly payment', row.get('monthly_repayment', 0))), # Column name might vary
                        'emis_paid_on_time': int(row.get('EMIs paid on Time', row.get('emis_paid_on_time', 0))),
                        'start_date': pd.to_datetime(row.get('Date of Approval', row.get('start_date'))).date(), # Assuming 'Date of Approval' is start_date
                        'end_date': pd.to_datetime(row.get('End Date', row.get('end_date'))).date(),
                    }
                    
                    Loan.objects.update_or_create(
                        loan_id=loan_id,
                        defaults=defaults
                    )
            print("Loan data ingestion completed.")

        except Exception as e:
            print(f"Error processing loan file: {e}")
    else:
        print(f"File not found: {loan_file}")
