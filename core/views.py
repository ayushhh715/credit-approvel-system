from rest_framework import status, viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Customer, Loan
from .serializers import CustomerSerializer, LoanSerializer, LoanListSerializer
from .services import check_loan_eligibility, calculate_monthly_installment
from django.shortcuts import get_object_or_404
import math
from decimal import Decimal

@api_view(['POST'])
def register(request):
    serializer = CustomerSerializer(data=request.data)
    if serializer.is_valid():
        monthly_salary = serializer.validated_data['monthly_salary']
        # accurate calculation: 36 * monthly_salary, rounded to nearest lakh
        # 1 lakh = 100,000
        limit = 36 * monthly_salary
        # Round logic: round(limit / 100000) * 100000? 
        # "round to nearest lakh". 
        approved_limit = round(limit / 100000) * 100000
        
        serializer.save(approved_limit=approved_limit)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def check_eligibility(request):
    customer_id = request.data.get('customer_id')
    loan_amount = request.data.get('loan_amount')
    interest_rate = request.data.get('interest_rate')
    tenure = request.data.get('tenure')

    if not all([customer_id, loan_amount, interest_rate, tenure]):
        return Response({"error": "Missing required fields"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        loan_amount = float(loan_amount)
        interest_rate = float(interest_rate)
        tenure = int(tenure)
    except ValueError:
        return Response({"error": "Invalid data format"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        customer = Customer.objects.get(customer_id=customer_id)
    except Customer.DoesNotExist:
        return Response({"error": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)

    approved, message, corrected_rate = check_loan_eligibility(customer_id, loan_amount, interest_rate, tenure) # This function needs to return approved, message, corrected_rate
    
    # Wait, my check_loan_eligibility implementation returned (approved, message, rate)
    # But I probably need call it properly.
    
    # Calculate monthly installment
    monthly_installment = calculate_monthly_installment(loan_amount, corrected_rate if corrected_rate else interest_rate, tenure)

    response_data = {
        "customer_id": customer_id,
        "approval": approved,
        "interest_rate": corrected_rate if corrected_rate else interest_rate,
        "corrected_interest_rate": corrected_rate if corrected_rate and corrected_rate != interest_rate else interest_rate,
        "tenure": tenure,
        "monthly_installment": monthly_installment
    }
    
    return Response(response_data, status=status.HTTP_200_OK)

@api_view(['POST'])
def create_loan(request):
    customer_id = request.data.get('customer_id')
    loan_amount = request.data.get('loan_amount')
    interest_rate = request.data.get('interest_rate')
    tenure = request.data.get('tenure')
    
    if not all([customer_id, loan_amount, interest_rate, tenure]):
        return Response({"error": "Missing required fields"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        loan_amount = float(loan_amount)
        interest_rate = float(interest_rate)
        tenure = int(tenure)
    except ValueError:
        return Response({"error": "Invalid data format"}, status=status.HTTP_400_BAD_REQUEST)

    # Re-check eligibility
    # But wait, create-loan should create only if eligible.
    # The prompt says: "create loan only if eligible".
    
    approved, message, corrected_rate = check_loan_eligibility(customer_id, loan_amount, interest_rate, tenure)
    
    if not approved:
        return Response({
            "loan_id": None,
            "customer_id": customer_id,
            "loan_approved": False,
            "message": message,
            "monthly_installment": 0
        }, status=status.HTTP_200_OK) # Or 400? Prompt says: POST /create-loan

    # If approved, create Loan
    try:
        customer = Customer.objects.get(customer_id=customer_id)
        
        # We need a new Loan ID. Can auto-increment or use max + 1.
        # Since ingestion uses explicit IDs, we should probably check max ID.
        last_loan = Loan.objects.order_by('-loan_id').first()
        new_loan_id = (last_loan.loan_id + 1) if last_loan else 1
        
        # Calculate monthly installment
        monthly_installment = calculate_monthly_installment(loan_amount, corrected_rate, tenure)
        
        loan = Loan.objects.create(
            customer=customer,
            loan_id=new_loan_id,
            loan_amount=loan_amount,
            tenure=tenure,
            interest_rate=corrected_rate,
            monthly_repayment=monthly_installment,
            start_date=date.today(),
            end_date=date.today() # Needs calculation: start_date + tenure months
        )
        # Calculate end date properly?
        # end_date = start_date + tenure months. Simple way:
        import datetime
        from dateutil.relativedelta import relativedelta
        loan.end_date = loan.start_date + relativedelta(months=tenure)
        loan.save()

        return Response({
            "loan_id": loan.loan_id,
            "customer_id": customer.customer_id,
            "loan_approved": True,
            "message": "Loan approved",
            "monthly_installment": monthly_installment
        }, status=status.HTTP_201_CREATED)

    except Customer.DoesNotExist:
        return Response({"error": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
def view_loan(request, loan_id):
    loan = get_object_or_404(Loan, loan_id=loan_id)
    serializer = LoanSerializer(loan)
    customer = loan.customer
    customer_serializer = CustomerSerializer(customer)
    
    response_data = serializer.data
    response_data['customer'] = customer_serializer.data
    
    return Response(response_data, status=status.HTTP_200_OK)

@api_view(['GET'])
def view_loans(request, customer_id):
    # List all loans
    loans = Loan.objects.filter(customer__customer_id=customer_id)
    serializer = LoanListSerializer(loans, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
