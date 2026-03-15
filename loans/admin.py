from django.contrib import admin
from .models import Loan, Repayment, KYCDocument, FinancialProfile

@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'loan_type', 'amount', 'status', 'application_date')
    list_filter = ('loan_type', 'status')
    search_fields = ('user__username', 'loan_type')

@admin.register(Repayment)
class RepaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'loan', 'payment_date', 'amount_paid', 'remaining_balance')
    search_fields = ('loan__user__username',)

@admin.register(KYCDocument)
class KYCDocumentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'uploaded_at')
    search_fields = ('user__username',)

@admin.register(FinancialProfile)
class FinancialProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'employment_type',
        'monthly_income',
        'monthly_expenses',
        'existing_emi',
    )
    search_fields = ('user__username',)
