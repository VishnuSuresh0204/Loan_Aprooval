
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator


# ==========================================
# LOGIN
# ==========================================

class Login(AbstractUser):

    user_type = models.CharField(max_length=50, blank=True)

    # Do not store actual passwords in this field.
    view_pass = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.username


# ==========================================
# USER REGISTRATION
# ==========================================

class UserRegistration(models.Model):

    login = models.OneToOneField(Login, on_delete=models.CASCADE, related_name='user_profile')
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    profile_image = models.ImageField(upload_to='user_profiles/', blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=20, blank=True)
    is_blocked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


# ==========================================
# BANK
# ==========================================

class Bank(models.Model):

    bank_name = models.CharField(max_length=150)
    bank_code = models.CharField(max_length=50, unique=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    address = models.TextField()
    branch_name = models.CharField(max_length=150, blank=True)
    branch_code = models.CharField(max_length=50, blank=True)
    ifsc_code = models.CharField(max_length=20, blank=True)
    bank_logo = models.ImageField(upload_to='bank_logos/', blank=True, null=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.bank_name


# ==========================================
# BANK ACCOUNT DETAILS
# ==========================================

class BankAccountDetails(models.Model):

    bank = models.ForeignKey(Bank, on_delete=models.CASCADE, related_name='account_details')
    account_holder_name = models.CharField(max_length=150)
    account_number = models.CharField(max_length=50)
    account_type = models.CharField(max_length=50)
    branch_name = models.CharField(max_length=150)
    ifsc_code = models.CharField(max_length=20)
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.bank.bank_name} - {self.account_type}'


# ==========================================
# LOAN OFFICER REGISTRATION
# ==========================================

class LoanOfficerRegistration(models.Model):

    login = models.OneToOneField(Login, on_delete=models.CASCADE, related_name='officer_profile')
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    employee_id = models.CharField(max_length=50, unique=True)
    designation = models.CharField(max_length=100, blank=True)
    qualification = models.CharField(max_length=150, blank=True)
    profile_image = models.ImageField(upload_to='officer_profiles/', blank=True, null=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

# ==========================================
# LOAN OFFICER BANK ASSIGNMENT
# ==========================================

class OfficerBankAssignment(models.Model):

    officer = models.ForeignKey(LoanOfficerRegistration, on_delete=models.CASCADE, related_name='bank_assignments')
    bank = models.ForeignKey(Bank, on_delete=models.CASCADE, related_name='officer_assignments')
    assigned_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('officer', 'bank')

    def __str__(self):
        return f'{self.officer.name} - {self.bank.bank_name}'


# ==========================================
# LOAN CATEGORY
# ==========================================

class LoanCategory(models.Model):

    category_name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='loan_categories/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.category_name