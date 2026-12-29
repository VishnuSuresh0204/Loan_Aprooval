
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


# ==========================================
# BANK LOAN MANAGEMENT
# ==========================================

class BankLoan(models.Model):

    bank = models.ForeignKey(Bank, on_delete=models.CASCADE, related_name='loans')
    category = models.ForeignKey(LoanCategory, on_delete=models.CASCADE, related_name='bank_loans')
    loan_name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    minimum_amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    maximum_amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0)])
    minimum_tenure = models.PositiveIntegerField()
    maximum_tenure = models.PositiveIntegerField()
    processing_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    minimum_cibil_score = models.PositiveIntegerField(default=0)
    minimum_monthly_income = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.bank.bank_name} - {self.loan_name}'


# ==========================================
# LOAN REQUIREMENTS
# ==========================================

class LoanRequirement(models.Model):

    loan = models.ForeignKey(BankLoan, on_delete=models.CASCADE, related_name='requirements')
    requirement_title = models.CharField(max_length=150)
    description = models.TextField()
    is_mandatory = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.requirement_title

# ==========================================
# LOAN DOCUMENT REQUIREMENTS
# ==========================================

class LoanDocumentRequirement(models.Model):

    loan = models.ForeignKey(BankLoan, on_delete=models.CASCADE, related_name='document_requirements')
    document_name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    is_mandatory = models.BooleanField(default=True)
    allowed_file_types = models.CharField(max_length=200, default='pdf,jpg,jpeg,png')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.document_name

# ==========================================
# USER FINANCIAL DETAILS
# ==========================================

class UserFinancialDetails(models.Model):

    EMPLOYMENT_CHOICES = [
        ('salaried', 'Salaried'),
        ('self_employed', 'Self Employed'),
        ('business', 'Business'),
        ('unemployed', 'Unemployed'),
        ('retired', 'Retired'),
    ]

    user = models.OneToOneField(UserRegistration, on_delete=models.CASCADE, related_name='financial_details')
    cibil_score = models.PositiveIntegerField(
        validators=[MinValueValidator(300), MaxValueValidator(900)]
    )
    monthly_income = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    employment_type = models.CharField(max_length=30, choices=EMPLOYMENT_CHOICES)
    company_name = models.CharField(max_length=150, blank=True)
    job_designation = models.CharField(max_length=100, blank=True)
    work_experience = models.DecimalField(max_digits=5, decimal_places=1, default=0)
    existing_loan_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    monthly_emi = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    other_monthly_expenses = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user.name} - Financial Details'

# ==========================================
# LOAN APPLICATION
# ==========================================

class LoanApplication(models.Model):

    STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('pending', 'Pending'),
        ('under_review', 'Under Review'),
        ('additional_documents', 'Additional Documents Required'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(UserRegistration, on_delete=models.CASCADE, related_name='loan_applications')
    loan = models.ForeignKey(BankLoan, on_delete=models.CASCADE, related_name='applications')
    assigned_officer = models.ForeignKey(
        LoanOfficerRegistration,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_applications'
    )

    application_number = models.CharField(max_length=50, unique=True)
    requested_amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    requested_tenure = models.PositiveIntegerField()

    # Financial details captured at application time
    cibil_score = models.PositiveIntegerField(
        validators=[MinValueValidator(300), MaxValueValidator(900)]
    )
    monthly_income = models.DecimalField(max_digits=12, decimal_places=2)
    employment_type = models.CharField(max_length=30)
    company_name = models.CharField(max_length=150, blank=True)
    job_designation = models.CharField(max_length=100, blank=True)
    work_experience = models.DecimalField(max_digits=5, decimal_places=1, default=0)
    existing_loan_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    monthly_emi = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    application_status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='submitted')
    rejection_reason = models.TextField(blank=True)
    officer_remarks = models.TextField(blank=True)

    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    decision_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.application_number

# ==========================================
# APPLICATION DOCUMENTS
# ==========================================

class ApplicationDocument(models.Model):

    application = models.ForeignKey(LoanApplication, on_delete=models.CASCADE, related_name='documents')
    document_requirement = models.ForeignKey(
        LoanDocumentRequirement,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='uploaded_documents'
    )
    document_name = models.CharField(max_length=150)
    document_file = models.FileField(upload_to='loan_documents/')
    uploaded_by = models.ForeignKey(Login, on_delete=models.SET_NULL, null=True, blank=True)
    verification_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('verified', 'Verified'),
            ('rejected', 'Rejected'),
        ],
        default='pending'
    )
    verification_remarks = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.document_name} - {self.application.application_number}'



# ==========================================
# ML LOAN PREDICTION
# ==========================================

class LoanPrediction(models.Model):

    PREDICTION_CHOICES = [
        ('eligible', 'Eligible'),
        ('not_eligible', 'Not Eligible'),
    ]

    RISK_CHOICES = [
        ('low', 'Low Risk'),
        ('medium', 'Medium Risk'),
        ('high', 'High Risk'),
    ]

    application = models.ForeignKey(LoanApplication, on_delete=models.CASCADE, related_name='predictions')
    predicted_result = models.CharField(max_length=20, choices=PREDICTION_CHOICES)
    approval_probability = models.DecimalField(max_digits=5, decimal_places=2)
    risk_level = models.CharField(max_length=20, choices=RISK_CHOICES)
    prediction_reason = models.TextField(blank=True)
    feature_importance = models.JSONField(default=dict, blank=True)
    input_data = models.JSONField(default=dict, blank=True)
    model_version = models.CharField(max_length=100, blank=True)
    model_accuracy = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    is_latest = models.BooleanField(default=True)
    predicted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.application.application_number} - {self.predicted_result}'


# ==========================================
# ADDITIONAL DOCUMENT REQUEST
# ==========================================

class AdditionalDocumentRequest(models.Model):

    STATUS_CHOICES = [
        ('requested', 'Requested'),
        ('uploaded', 'Uploaded'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
        ('closed', 'Closed'),
    ]

    application = models.ForeignKey(LoanApplication, on_delete=models.CASCADE, related_name='additional_document_requests')
    officer = models.ForeignKey(LoanOfficerRegistration, on_delete=models.CASCADE, related_name='document_requests')
    document_name = models.CharField(max_length=150)
    request_message = models.TextField()
    uploaded_document = models.ForeignKey(
        ApplicationDocument,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='document_requests'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='requested')
    requested_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.document_name} - {self.application.application_number}'


# ==========================================
# APPLICATION MESSAGES
# ==========================================

class ApplicationMessage(models.Model):

    application = models.ForeignKey(LoanApplication, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(Login, on_delete=models.CASCADE, related_name='application_messages')
    message = models.TextField()
    attachment = models.FileField(upload_to='application_messages/', blank=True, null=True)
    is_read = models.BooleanField(default=False)
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['sent_at']

    def __str__(self):
        return f'{self.sender.username} - {self.application.application_number}'


# ==========================================
# APPLICATION STATUS HISTORY
# ==========================================

class ApplicationStatusHistory(models.Model):

    application = models.ForeignKey(LoanApplication, on_delete=models.CASCADE, related_name='status_history')
    previous_status = models.CharField(max_length=30, blank=True)
    new_status = models.CharField(max_length=30)
    changed_by = models.ForeignKey(Login, on_delete=models.SET_NULL, null=True, blank=True)
    remarks = models.TextField(blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-changed_at']

    def __str__(self):
        return f'{self.application.application_number} - {self.new_status}'


# ==========================================
# FEEDBACK
# ==========================================

class Feedback(models.Model):

    application = models.ForeignKey(LoanApplication, on_delete=models.CASCADE, related_name='feedbacks')
    user = models.ForeignKey(UserRegistration, on_delete=models.CASCADE, related_name='feedbacks')
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    subject = models.CharField(max_length=200, blank=True)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user.name} - {self.application.application_number}'


# ==========================================
# USER REPORTS
# ==========================================

class Report(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('investigating', 'Investigating'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    ]

    application = models.ForeignKey(LoanApplication, on_delete=models.CASCADE, related_name='reports')
    user = models.ForeignKey(UserRegistration, on_delete=models.CASCADE, related_name='reports')
    report_type = models.CharField(max_length=100)
    subject = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.subject


# ==========================================
# NOTIFICATION
# ==========================================

class Notification(models.Model):

    recipient = models.ForeignKey(Login, on_delete=models.CASCADE, related_name='notifications')
    application = models.ForeignKey(
        LoanApplication,
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
