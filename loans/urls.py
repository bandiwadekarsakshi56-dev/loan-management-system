from django.urls import path
from . import views

app_name = 'loans'   # 🔥 THIS LINE FIXES THE ERROR

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('apply-loan/', views.apply_loan, name='apply_loan'),
    path('loan-success/', views.loan_success, name='loan_success'),
    path('my-loans/', views.my_loans, name='my_loans'),
    path('dashboard/', views.user_dashboard, name='dashboard'),
    path('upload-kyc/', views.upload_kyc, name='upload_kyc'),
]