import pandas as pd
import os

data_dir = os.path.join(os.getcwd(), 'data')
os.makedirs(data_dir, exist_ok=True)

# Generate Customer Data
customers = {
    'Customer ID': [1, 2, 3],
    'First Name': ['John', 'Jane', 'Alice'],
    'Last Name': ['Doe', 'Smith', 'Johnson'],
    'Phone Number': ['1234567890', '9876543210', '5555555555'],
    'Monthly Salary': [50000, 75000, 30000],
    'Approved Limit': [0, 0, 0], # Will be calculated
    'Current Debt': [10000.0, 0.0, 5000.0]
}
df_cust = pd.DataFrame(customers)
df_cust.to_excel(os.path.join(data_dir, 'customer_data.xlsx'), index=False)
print("Created customer_data.xlsx")

# Generate Loan Data (dummy)
loans = {
    'Customer ID': [1, 2],
    'Loan ID': [101, 102],
    'Loan Amount': [20000.0, 50000.0],
    'Tenure': [12, 24],
    'Interest Rate': [12.0, 10.0],
    'Monthly payment': [1800.0, 2300.0],
    'EMIs paid on Time': [5, 12],
    'Date of Approval': ['2023-01-15', '2023-06-01'],
    'End Date': ['2024-01-15', '2025-06-01']
}
df_loan = pd.DataFrame(loans)
df_loan.to_excel(os.path.join(data_dir, 'loan_data.xlsx'), index=False)
print("Created loan_data.xlsx")
