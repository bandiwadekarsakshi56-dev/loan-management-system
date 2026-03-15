import os
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Loan, KYCDocument


class LoanApplicationForm(forms.ModelForm):
    annual_salary = forms.FloatField(
        label="Annual Salary (₹)",
        min_value=1
    )

    class Meta:
        model = Loan
        fields = [
            # Personal
            'full_name',
            'email',
            'phone_number',
            'alternate_phone',
            'date_of_birth',
            'gender',

            # Address
            'address',
            'city',
            'state',
            'pincode',

            # Employment
            'employment_type',
            'monthly_income',
            'company_name',

            # Loan
            'loan_type',
            'amount',
            'tenure',

            # Nominee
            'nominee_name',
            'nominee_relationship',
            'nominee_contact',
            'nominee_dob',
        ]

        widgets = {
            'loan_type': forms.Select(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'employment_type': forms.Select(attrs={'class': 'form-control'}),
            'tenure': forms.Select(attrs={'class': 'form-control'}),
            'nominee_relationship': forms.Select(attrs={'class': 'form-control'}),
            'state': forms.Select(attrs={'class': 'form-control'}),  # if you added state
        }

class LoanStep1Form(forms.ModelForm):
    class Meta:
        model = Loan
        fields = ['full_name', 'email', 'phone_number', 'alternate_phone', 'date_of_birth', 'gender', 'address', 'state', 'city', 'pincode']
        widgets = {
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'state': forms.Select(attrs={'class': 'form-control'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }

def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['full_name'].required = True
        self.fields['email'].required = True
        self.fields['phone_number'].required = True
        self.fields['date_of_birth'].required = True
        self.fields['gender'].required = True
        self.fields['address'].required = True
        self.fields['state'].required = True
        self.fields['city'].required = True
        self.fields['pincode'].required = True

class LoanStep2Form(forms.ModelForm):
    class Meta:
        model = Loan
        fields = ['employment_type', 'monthly_income', 'company_name']
        widgets = {
            'employment_type': forms.Select(attrs={'class': 'form-control'}),
            'monthly_income': forms.NumberInput(
                attrs={
                    'min': 0,        # no negative values
                    'step': 1        # integers only
                }
            ),
        }

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)

            self.fields['employment_type'].required = True
            self.fields['monthly_income'].required = True
            self.fields['company_name'].required = True

class LoanStep3Form(forms.ModelForm):
    class Meta:
        model = Loan
        fields = ['loan_type', 'amount', 'tenure', 'nominee_name', 'nominee_relationship', 'nominee_contact', 'nominee_dob']
        widgets = {
            'loan_type': forms.Select(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(
                attrs={
                    'min': 0,   # no negative numbers
                    'step': 1   # optional: only integers
                }
            ),
            'tenure': forms.Select(attrs={'class': 'form-control'}),
            'nominee_relationship': forms.Select(attrs={'class': 'form-control'}),
            'nominee_dob': forms.DateInput(attrs={'type': 'date'}),
        }

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            
            self.fields['loan_type'].required = True
            self.fields['amount'].required = True
            self.fields['tenure'].required = True
            self.fields['nominee_name'].required = True
            self.fields['nominee_relationship'].required = True
            self.fields['nominee_contact'].required = True
            self.fields['nominee_dob'].required = True

class KYCForm(forms.ModelForm):
    class Meta:
        model = KYCDocument
        fields = ['pan', 'aadhar']
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            
            self.fields['pan'].required = True
            self.fields['aadhar'].required = True

        def clean_pan(self):
            file = self.cleaned_data.get('pan')
            if file:
                max_size_mb = 5
                if file.size > max_size_mb * 1024 * 1024:
                    raise forms.ValidationError(f"PAN file size should not exceed {max_size_mb} MB.")
                
                ext = os.path.splitext(file.name)[1].lower()
                valid_extensions = ['.pdf', '.jpg', '.jpeg', '.png']
                if ext not in valid_extensions:
                    raise forms.ValidationError("Unsupported file type. Upload PDF or image files only.")

            return file

        def clean_aadhar(self):
            file = self.cleaned_data.get('aadhar')
            if file:
                max_size_mb = 5
                if file.size > max_size_mb * 1024 * 1024:
                    raise forms.ValidationError(f"Aadhar file size should not exceed {max_size_mb} MB.")
                
                ext = os.path.splitext(file.name)[1].lower()
                valid_extensions = ['.pdf', '.jpg', '.jpeg', '.png']
                if ext not in valid_extensions:
                    raise forms.ValidationError("Unsupported file type. Upload PDF or image files only.")

            return file

# ✅ ADD THIS BELOW
class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']