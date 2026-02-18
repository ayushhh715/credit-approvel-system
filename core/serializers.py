from rest_framework import serializers
from .models import Customer, Loan

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ['customer_id', 'first_name', 'last_name', 'phone_number', 'monthly_salary', 'approved_limit', 'current_debt']
        read_only_fields = ['customer_id', 'approved_limit', 'current_debt']

class LoanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Loan
        fields = ['loan_id', 'customer', 'loan_amount', 'tenure', 'interest_rate', 'monthly_repayment', 'emis_paid_on_time', 'start_date', 'end_date']
        read_only_fields = ['loan_id', 'monthly_repayment', 'start_date', 'end_date', 'emis_paid_on_time']

class LoanListSerializer(serializers.ModelSerializer):
    repayments_left = serializers.SerializerMethodField()
    
    class Meta:
        model = Loan
        fields = ['loan_id', 'loan_amount', 'interest_rate', 'monthly_repayment', 'repayments_left']

    def get_repayments_left(self, obj):
        # Calculate remaining EMIs based on start date and tenure - emis_paid
        # Or simpler: total EMIs (tenure) - emis_paid_on_time (assuming all paid on time so far? Or just tenure - months passed?)
        # "list all loans with remaining EMIs"
        # Since we don't track individual payments, we'll assume remaining = tenure - emis_paid_on_time?
        # Or maybe it's simplistic: tenure - months_since_start?
        # Let's assume remaining = tenure - specific field if available, or just tenure.
        # But 'emis_paid_on_time' is a specific field.
        # Let's just return tenure - emis_paid_on_time and let frontend handle logic if needed.
        return obj.tenure - obj.emis_paid_on_time
