from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from .forms import KYCForm
from .models import Loan
from .forms import LoanStep1Form, LoanStep2Form, LoanStep3Form
from django.utils import timezone
from django.db.models import Sum
from django.contrib import messages
from django.contrib.auth import login
from .forms import RegisterForm
from decimal import Decimal
from datetime import date, datetime

def make_session_serializable(data):
    new_data = {}

    for key, value in data.items():
        if isinstance(value, (date, datetime)):
            new_data[key] = value.isoformat()
        elif isinstance(value, Decimal):
            new_data[key] = float(value)
        else:
            new_data[key] = value

    return new_data

@login_required
def apply_loan(request):

    step = int(request.GET.get('step', 1))

    # =========================
    # STEP 1
    # =========================
    if step == 1:
        if request.method == "POST":
            form = LoanStep1Form(request.POST)

            if form.is_valid():
                request.session['step1'] = make_session_serializable(form.cleaned_data)
                return redirect('/apply-loan/?step=2')

            return render(
                request,
                'loans/loan_apply.html',
                {'form': form, 'step': step}
            )

        else:
            form = LoanStep1Form(
                initial=request.session.get('step1', {})
            )

            return render(
                request,
                'loans/loan_apply.html',
                {'form': form, 'step': step}
            )

    # =========================
    # STEP 2
    # =========================
    elif step == 2:

        if request.method == "POST":
            form = LoanStep2Form(request.POST)

            if form.is_valid():
                request.session['step2'] = make_session_serializable(form.cleaned_data)
                return redirect('/apply-loan/?step=3')

            return render(
                request,
                'loans/loan_apply.html',
                {'form': form, 'step': step}
            )

        else:
            form = LoanStep2Form(
                initial=request.session.get('step2', {})
            )

            return render(
                request,
                'loans/loan_apply.html',
                {'form': form, 'step': step}
            )
    # =========================
    # STEP 3 (FINAL STEP)
    # =========================
    else:
        if request.method == "POST":
            form = LoanStep3Form(request.POST)

            if form.is_valid():

                # ✅ Save step3 in session
                request.session['step3'] = make_session_serializable(form.cleaned_data)

                # 🔹 Merge all step data
                step1_data = request.session.get('step1', {})
                step2_data = request.session.get('step2', {})
                step3_data = request.session.get('step3', {})

                data = {**step1_data, **step2_data, **step3_data}

                # 🔹 Annual Salary Calculation
                monthly_income = float(data.get('monthly_income', 0))
                annual_salary = monthly_income * 12
                data['annual_salary'] = annual_salary

                # =========================
                # 🔒 ELIGIBILITY RULES
                # =========================
                YEARLY_LIMIT = 5_000_000
                SALARY_MULTIPLIER = 20

                current_year = timezone.now().year

                total_loan_this_year = Loan.objects.filter(
                    user=request.user,
                    created_at__year=current_year
                ).aggregate(total=Sum('amount'))['total'] or 0

                remaining_yearly_limit = YEARLY_LIMIT - total_loan_this_year
                salary_based_limit = annual_salary * SALARY_MULTIPLIER

                final_allowed_amount = min(
                    remaining_yearly_limit,
                    salary_based_limit
                )

                if final_allowed_amount <= 0:
                    messages.error(
                        request,
                        "You are not eligible for more loans this year."
                    )
                    return redirect('loans:apply_loan')

                if float(data['amount']) > final_allowed_amount:
                    messages.error(
                        request,
                        f"Based on your salary and yearly limit, "
                        f"you can apply for only ₹{final_allowed_amount:,}."
                    )
                    return render(
                        request,
                        'loans/loan_apply.html',
                        {'form': form, 'step': step}
                    )

                # =========================
                # ✅ CREATE LOAN
                # =========================
                loan = Loan.objects.create(
                    user=request.user,
                    status='pending',
                    **data
                )

                # =========================
                # ✅ AUTO INTEREST RATE
                # =========================
                if loan.loan_type == "home":
                    loan.interest_rate = 8.5 if float(loan.amount) <= 2000000 else 8
                elif loan.loan_type == "vehicle":
                    loan.interest_rate = 9.5
                elif loan.loan_type == "personal":
                    loan.interest_rate = 12

                # =========================
                # ✅ EMI CALCULATION
                # =========================
                P = float(loan.amount)
                N = int(loan.tenure)
                R = float(loan.interest_rate) / (12 * 100)

                if R > 0 and N > 0:
                    emi = (P * R * (1 + R) ** N) / ((1 + R) ** N - 1)
                    loan.emi = round(emi, 2)
                else:
                    loan.emi = 0

                loan.save()

                # 🔹 Clear session after final save
                request.session.pop('step1', None)
                request.session.pop('step2', None)
                request.session.pop('step3', None)

                messages.success(
                    request,
                    "Loan application submitted successfully."
                )

                return redirect('loans:loan_success')
            
            return render(
                request,
                'loans/loan_apply.html',
                {'form': form, 'step': step}
            )

        else:
            # ✅ Load Step 3 data when coming back
            form = LoanStep3Form(
                initial=request.session.get('step3', {})
            )

        return render(
            request,
            'loans/loan_apply.html',
            {'form': form, 'step': step}
        )

@login_required
def loan_success(request):
    return render(request, 'loans/loan_success.html')


@login_required
def my_loans(request):
    loans = Loan.objects.filter(user=request.user)
    return render(request, 'loans/my_loans.html', {'loans': loans})


@login_required
def user_dashboard(request):
    loans = Loan.objects.filter(user=request.user)

    context = {
        'total_loans': loans.count(),
        'pending': loans.filter(status='pending').count(),
        'approved': loans.filter(status='approved').count(),
        'rejected': loans.filter(status='rejected').count(),
        'loans': loans,
    }

    return render(request, 'loans/user_dashboard.html', context)


@login_required
def upload_kyc(request):
    if request.method == 'POST':
        form = KYCForm(request.POST, request.FILES)
        if form.is_valid():
            kyc = form.save(commit=False)
            kyc.user = request.user
            kyc.save()
            return redirect('loans:dashboard')
    else:
        form = KYCForm()

    return render(request, 'loans/upload_kyc.html', {'form': form})

def register(request):
    print("REQUEST METHOD:", request.method)

    if request.method == 'POST':
        print("FORM SUBMITTED")  # 👈 add this

        form = RegisterForm(request.POST)
        if form.is_valid():
            print("FORM VALID")
            user = form.save()
            login(request, user)
            return redirect('login')
        else:
            print("FORM ERRORS:", form.errors)

    else:
        form = RegisterForm()

    return render(request, 'loans/register.html', {'form': form})


def home(request):
    total_loans = Loan.objects.count()
    approved_loans = Loan.objects.filter(status='approved').count()

    context = {
    'total_loans': total_loans,
    'approved_loans': approved_loans,
    }

    return render(request, 'loans/home.html', context)