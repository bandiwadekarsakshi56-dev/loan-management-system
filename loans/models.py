from django.db import models
from django.contrib.auth.models import User

class Loan(models.Model):
    LOAN_TYPES = [
        ('personal', 'Personal Loan'),
        ('home', 'Home Loan'),
        ('vehicle', 'Vehicle Loan'),
    ]

    STATUS = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('closed', 'Closed'),
    ]

    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]

    EMPLOYMENT_TYPES = [
        ('salaried', 'Salaried'),
        ('self_employed', 'Self Employed'),
        ('business', 'Business Owner'),
        ('student', 'Student'),
    ]

    RELATIONSHIP_CHOICES = [
        ('father', 'Father'),
        ('mother', 'Mother'),
        ('spouse', 'Spouse'),
        ('brother', 'Brother'),
        ('sister', 'Sister'),
        ('other', 'Other'),
    ]

    TENURE_CHOICES = [
        (12, '1 Year'),
        (24, '2 Years'),
        (36, '3 Years'),
        (60, '5 Years'),
        (120, '10 Years'),
    ]

    STATE_CHOICES = [
        ('andhra_pradesh', 'Andhra Pradesh'),
        ('arunachal_pradesh', 'Arunachal Pradesh'),
        ('assam', 'Assam'),
        ('bihar', 'Bihar'),
        ('chhattisgarh', 'Chhattisgarh'),
        ('goa', 'Goa'),
        ('gujarat', 'Gujarat'),
        ('haryana', 'Haryana'),
        ('himachal_pradesh', 'Himachal Pradesh'),
        ('jharkhand', 'Jharkhand'),
        ('karnataka', 'Karnataka'),
        ('kerala', 'Kerala'),
        ('madhya_pradesh', 'Madhya Pradesh'),
        ('maharashtra', 'Maharashtra'),
        ('manipur', 'Manipur'),
        ('meghalaya', 'Meghalaya'),
        ('mizoram', 'Mizoram'),
        ('nagaland', 'Nagaland'),
        ('odisha', 'Odisha'),
        ('punjab', 'Punjab'),
        ('rajasthan', 'Rajasthan'),
        ('sikkim', 'Sikkim'),
        ('tamil_nadu', 'Tamil Nadu'),
        ('telangana', 'Telangana'),
        ('tripura', 'Tripura'),
        ('uttar_pradesh', 'Uttar Pradesh'),
        ('uttarakhand', 'Uttarakhand'),
        ('west_bengal', 'West Bengal'),
        ('delhi', 'Delhi'),
        ('jammu_kashmir', 'Jammu & Kashmir'),
        ('ladakh', 'Ladakh'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    loan_type = models.CharField(max_length=20, choices=LOAN_TYPES)
    amount = models.FloatField()
    annual_salary = models.FloatField()   # ✅ ADD THIS LINE
    interest_rate = models.FloatField(
        help_text="Annual interest rate (%)",
        null=True,
        blank=True
    )   
    tenure = models.IntegerField(
        choices=TENURE_CHOICES,
        help_text='Tenure in months'
    )

    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    application_date = models.DateField(auto_now_add=True)
    approved_date = models.DateField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def get_interest_rate(self):
        if self.interest_rate:
            return f"{self.interest_rate}%"
        return "Not assigned"

    def __str__(self):
        return f"{self.user.username} - {self.loan_type} - {self.id}"

    def monthly_rate(self):
        if not self.interest_rate:
            return 0
        return (self.interest_rate / 100) / 12

    def emi(self):
        if not self.amount or not self.tenure or not self.interest_rate:
            return 0

        r = self.monthly_rate()
        n = self.tenure
        p = self.amount

        if r == 0:
            return p / n

        emi = (p * r * (1 + r)**n) / ((1 + r)**n - 1)
        return round(emi, 2)
    
    # 👤 Personal Details
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone_number = models.CharField(max_length=15)
    alternate_phone = models.CharField(max_length=15, null=True, blank=True)
    date_of_birth = models.DateField()
    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
    )

    # 🏠 Address Details
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(
        max_length=30,
        choices=STATE_CHOICES,
    )
    pincode = models.CharField(max_length=10)

    # 💼 Employment Details
    employment_type = models.CharField(
        max_length=20,
        choices=EMPLOYMENT_TYPES,
    )
    monthly_income = models.DecimalField(max_digits=12, decimal_places=2)
    company_name = models.CharField(max_length=150)

    # 👨‍👩‍👧 Nominee Details
    nominee_name = models.CharField(max_length=100)
    nominee_relationship = models.CharField(
        max_length=20,
        choices=RELATIONSHIP_CHOICES,
    )
    nominee_contact = models.CharField(max_length=15)
    nominee_dob = models.DateField()

class Repayment(models.Model):
    loan = models.ForeignKey(Loan, related_name='repayments', on_delete=models.CASCADE)
    payment_date = models.DateField()
    amount_paid = models.FloatField()
    remaining_balance = models.FloatField()

    def __str__(self):
        return f"Repayment {self.id} for Loan {self.loan.id}"

class KYCDocument(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    pan = models.ImageField(upload_to='kyc/pan/')
    aadhar = models.ImageField(upload_to='kyc/aadhar/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"KYC for {self.user.username}"
    
class FinancialProfile(models.Model):
    EMPLOYMENT_TYPES = [
        ('salaried', 'Salaried'),
        ('self_employed', 'Self Employed'),
        ('student', 'Student'),
        ('retired', 'Retired'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    employment_type = models.CharField(max_length=20, choices=EMPLOYMENT_TYPES)
    monthly_income = models.PositiveIntegerField()
    monthly_expenses = models.PositiveIntegerField()
    existing_emi = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def disposable_income(self):
        return self.monthly_income - self.monthly_expenses - self.existing_emi

    def __str__(self):
        return f"{self.user.username} Financial Profile"
