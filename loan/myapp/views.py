
import os
import joblib

from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate
from django.db.models import Count, Sum, Q
from django.utils import timezone

from .models import *


# ==========================================
# PUBLIC HOME
# ==========================================

def home(request):
    categories = LoanCategory.objects.filter(is_active=True).order_by('category_name')
    banks = Bank.objects.filter(is_active=True).order_by('bank_name')[:6]
    total_banks = Bank.objects.filter(is_active=True).count()
    total_loans = BankLoan.objects.filter(is_active=True).count()
    return render(request, 'home.html', {
        'categories': categories,
        'banks': banks,
        'total_banks': total_banks,
        'total_loans': total_loans,
    })


# ==========================================
# LOGIN AND LOGOUT
# ==========================================

def login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:

            if not user.is_active:
                messages.error(request, 'Your account is inactive.')
                return redirect('/login')

            if user.user_type == 'User':
                profile = UserRegistration.objects.filter(login=user).first()

                if not profile or profile.is_blocked:
                    messages.error(request, 'Your account is blocked.')
                    return redirect('/login')

            request.session['userid'] = user.id
            request.session['username'] = user.username
            request.session['usertype'] = user.user_type

            if user.user_type == 'Admin':
                return redirect('/admin_home')

            elif user.user_type == 'Loan Officer':
                return redirect('/officer_home')

            elif user.user_type == 'User':
                return redirect('/user_home')

            else:
                messages.error(request, 'Invalid user role.')
                return redirect('/login')

        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')


def logout(request):

    request.session.flush()
    return redirect('/login')


# ==========================================
# USER REGISTRATION
# ==========================================

def user_register(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        date_of_birth = request.POST.get('date_of_birth')
        gender = request.POST.get('gender')
        profile_image = request.FILES.get('profile_image')

        if Login.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')

        elif UserRegistration.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')

        else:

            user = Login.objects.create_user(
                username=username,
                password=password,
                user_type='User'
            )

            UserRegistration.objects.create(
                login=user,
                name=name,
                email=email,
                phone=phone,
                address=address,
                date_of_birth=date_of_birth or None,
                gender=gender,
                profile_image=profile_image
            )

            messages.success(request, 'Registration completed successfully.')
            return redirect('/login')

    return render(request, 'USER/user_register.html')


# ==========================================
# ADMIN DASHBOARD
# ==========================================

def admin_home(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    total_users = UserRegistration.objects.count()
    total_banks = Bank.objects.count()
    total_officers = LoanOfficerRegistration.objects.count()
    total_loans = BankLoan.objects.count()
    total_applications = LoanApplication.objects.count()

    approved = LoanApplication.objects.filter(application_status='approved').count()
    rejected = LoanApplication.objects.filter(application_status='rejected').count()
    pending = LoanApplication.objects.filter(
        application_status__in=['submitted', 'pending', 'under_review']
    ).count()

    recent_applications = LoanApplication.objects.select_related(
        'user', 'loan', 'loan__bank'
    ).order_by('-submitted_at')[:10]

    context = {
        'total_users': total_users,
        'total_banks': total_banks,
        'total_officers': total_officers,
        'total_loans': total_loans,
        'total_applications': total_applications,
        'approved': approved,
        'rejected': rejected,
        'pending': pending,
        'recent_applications': recent_applications,
    }

    return render(request, 'ADMIN/admin_home.html', context)


# ==========================================
# ADMIN - BANK MANAGEMENT
# ==========================================

def add_bank(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    if request.method == 'POST':

        bank_name = request.POST.get('bank_name')
        bank_code = request.POST.get('bank_code')

        if Bank.objects.filter(bank_code=bank_code).exists():
            messages.error(request, 'Bank code already exists.')

        else:

            Bank.objects.create(
                bank_name=bank_name,
                bank_code=bank_code,
                email=request.POST.get('email'),
                phone=request.POST.get('phone'),
                website=request.POST.get('website'),
                address=request.POST.get('address'),
                branch_name=request.POST.get('branch_name'),
                branch_code=request.POST.get('branch_code'),
                ifsc_code=request.POST.get('ifsc_code'),
                bank_logo=request.FILES.get('bank_logo'),
                description=request.POST.get('description')
            )

            messages.success(request, 'Bank added successfully.')
            return redirect('/view_banks')

    return render(request, 'ADMIN/add_bank.html')


def view_banks(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    banks = Bank.objects.all().order_by('-id')

    return render(request, 'ADMIN/view_banks.html', {'banks': banks})


def edit_bank(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    bank = get_object_or_404(Bank, id=id)

    if request.method == 'POST':

        bank.bank_name = request.POST.get('bank_name')
        bank.bank_code = request.POST.get('bank_code')
        bank.email = request.POST.get('email')
        bank.phone = request.POST.get('phone')
        bank.website = request.POST.get('website')
        bank.address = request.POST.get('address')
        bank.branch_name = request.POST.get('branch_name')
        bank.branch_code = request.POST.get('branch_code')
        bank.ifsc_code = request.POST.get('ifsc_code')
        bank.description = request.POST.get('description')

        if request.FILES.get('bank_logo'):
            bank.bank_logo = request.FILES.get('bank_logo')

        bank.save()

        messages.success(request, 'Bank updated successfully.')
        return redirect('/view_banks')

    return render(request, 'ADMIN/edit_bank.html', {'bank': bank})


def delete_bank(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    bank = get_object_or_404(Bank, id=id)
    bank.delete()

    messages.success(request, 'Bank deleted successfully.')
    return redirect('/view_banks')


def toggle_bank_status(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    bank = get_object_or_404(Bank, id=id)
    bank.is_active = not bank.is_active
    bank.save()

    messages.success(request, 'Bank status updated.')
    return redirect('/view_banks')


# ==========================================
# ADMIN - BANK ACCOUNT DETAILS
# ==========================================

def add_bank_account(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    banks = Bank.objects.filter(is_active=True)

    if request.method == 'POST':

        bank = get_object_or_404(Bank, id=request.POST.get('bank'))

        BankAccountDetails.objects.create(
            bank=bank,
            account_holder_name=request.POST.get('account_holder_name'),
            account_number=request.POST.get('account_number'),
            account_type=request.POST.get('account_type'),
            branch_name=request.POST.get('branch_name'),
            ifsc_code=request.POST.get('ifsc_code'),
            is_primary=request.POST.get('is_primary') == 'on'
        )

        messages.success(request, 'Bank account details added.')
        return redirect('/view_bank_accounts')

    return render(request, 'ADMIN/add_bank_account.html', {'banks': banks})


def view_bank_accounts(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    accounts = BankAccountDetails.objects.select_related('bank').all()

    return render(request, 'ADMIN/view_bank_accounts.html', {'accounts': accounts})


def edit_bank_account(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    account = get_object_or_404(BankAccountDetails, id=id)
    banks = Bank.objects.all()

    if request.method == 'POST':

        account.bank = get_object_or_404(Bank, id=request.POST.get('bank'))
        account.account_holder_name = request.POST.get('account_holder_name')
        account.account_number = request.POST.get('account_number')
        account.account_type = request.POST.get('account_type')
        account.branch_name = request.POST.get('branch_name')
        account.ifsc_code = request.POST.get('ifsc_code')
        account.is_primary = request.POST.get('is_primary') == 'on'
        account.save()

        messages.success(request, 'Bank account updated.')
        return redirect('/view_bank_accounts')

    return render(request, 'ADMIN/edit_bank_account.html', {
        'account': account,
        'banks': banks
    })


def delete_bank_account(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    account = get_object_or_404(BankAccountDetails, id=id)
    account.delete()

    messages.success(request, 'Bank account deleted.')
    return redirect('/view_bank_accounts')


# ==========================================
# ADMIN - LOAN OFFICER MANAGEMENT
# ==========================================

def add_loan_officer(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')

        if Login.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')

        elif LoanOfficerRegistration.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')

        elif LoanOfficerRegistration.objects.filter(
            employee_id=request.POST.get('employee_id')
        ).exists():
            messages.error(request, 'Employee ID already exists.')

        else:

            user = Login.objects.create_user(
                username=username,
                password=password,
                user_type='Loan Officer'
            )

            LoanOfficerRegistration.objects.create(
                login=user,
                name=request.POST.get('name'),
                email=email,
                phone=request.POST.get('phone'),
                employee_id=request.POST.get('employee_id'),
                designation=request.POST.get('designation'),
                qualification=request.POST.get('qualification'),
                profile_image=request.FILES.get('profile_image'),
                address=request.POST.get('address')
            )

            messages.success(request, 'Loan officer added successfully.')
            return redirect('/view_loan_officers')

    return render(request, 'ADMIN/add_loan_officer.html')


def view_loan_officers(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    officers = LoanOfficerRegistration.objects.select_related('login').all()

    return render(request, 'ADMIN/view_loan_officers.html', {
        'officers': officers
    })


def edit_loan_officer(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    officer = get_object_or_404(LoanOfficerRegistration, id=id)

    if request.method == 'POST':

        officer.name = request.POST.get('name')
        officer.email = request.POST.get('email')
        officer.phone = request.POST.get('phone')
        officer.employee_id = request.POST.get('employee_id')
        officer.designation = request.POST.get('designation')
        officer.qualification = request.POST.get('qualification')
        officer.address = request.POST.get('address')

        if request.FILES.get('profile_image'):
            officer.profile_image = request.FILES.get('profile_image')

        officer.save()

        messages.success(request, 'Loan officer updated.')
        return redirect('/view_loan_officers')

    return render(request, 'ADMIN/edit_loan_officer.html', {
        'officer': officer
    })


def delete_loan_officer(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    officer = get_object_or_404(LoanOfficerRegistration, id=id)
    officer.login.delete()

    messages.success(request, 'Loan officer deleted.')
    return redirect('/view_loan_officers')


def toggle_officer_status(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    officer = get_object_or_404(LoanOfficerRegistration, id=id)
    officer.is_active = not officer.is_active
    officer.login.is_active = officer.is_active

    officer.save()
    officer.login.save()

    messages.success(request, 'Officer status updated.')
    return redirect('/view_loan_officers')


# ==========================================
# ADMIN - ASSIGN OFFICER TO BANK
# ==========================================

def assign_officer_bank(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    banks = Bank.objects.filter(is_active=True)
    officers = LoanOfficerRegistration.objects.filter(is_active=True)

    if request.method == 'POST':

        bank = get_object_or_404(Bank, id=request.POST.get('bank'))
        officer = get_object_or_404(
            LoanOfficerRegistration,
            id=request.POST.get('officer'),
            is_active=True
        )

        assignment, created = OfficerBankAssignment.objects.get_or_create(
            bank=bank,
            officer=officer,
            defaults={'is_active': True}
        )

        if not created:
            assignment.is_active = True
            assignment.save()

        messages.success(request, 'Officer assigned to bank.')
        return redirect('/view_officer_assignments')

    return render(request, 'ADMIN/assign_officer_bank.html', {
        'banks': banks,
        'officers': officers
    })


def view_officer_assignments(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    assignments = OfficerBankAssignment.objects.select_related(
        'bank', 'officer'
    ).all()

    return render(request, 'ADMIN/view_officer_assignments.html', {
        'assignments': assignments
    })


def remove_officer_assignment(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    assignment = get_object_or_404(OfficerBankAssignment, id=id)
    assignment.is_active = False
    assignment.save()

    messages.success(request, 'Officer assignment removed.')
    return redirect('/view_officer_assignments')


# ==========================================
# ADMIN - LOAN CATEGORY MANAGEMENT
# ==========================================

def add_loan_category(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    if request.method == 'POST':

        name = request.POST.get('category_name')

        if LoanCategory.objects.filter(category_name=name).exists():
            messages.error(request, 'Category already exists.')

        else:

            LoanCategory.objects.create(
                category_name=name,
                description=request.POST.get('description'),
                image=request.FILES.get('image')
            )

            messages.success(request, 'Loan category added.')
            return redirect('/view_loan_categories')

    return render(request, 'ADMIN/add_loan_category.html')


def view_loan_categories(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    categories = LoanCategory.objects.all()

    return render(request, 'ADMIN/view_loan_categories.html', {
        'categories': categories
    })


def edit_loan_category(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    category = get_object_or_404(LoanCategory, id=id)

    if request.method == 'POST':

        category.category_name = request.POST.get('category_name')
        category.description = request.POST.get('description')

        if request.FILES.get('image'):
            category.image = request.FILES.get('image')

        category.save()

        messages.success(request, 'Category updated.')
        return redirect('/view_loan_categories')

    return render(request, 'ADMIN/edit_loan_category.html', {
        'category': category
    })


def delete_loan_category(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    category = get_object_or_404(LoanCategory, id=id)
    category.delete()

    messages.success(request, 'Category deleted.')
    return redirect('/view_loan_categories')


# ==========================================
# ADMIN - BANK LOAN MANAGEMENT
# ==========================================

def add_bank_loan(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    banks = Bank.objects.filter(is_active=True)
    categories = LoanCategory.objects.filter(is_active=True)

    if request.method == 'POST':

        bank = get_object_or_404(Bank, id=request.POST.get('bank'))
        category = get_object_or_404(
            LoanCategory,
            id=request.POST.get('category')
        )

        minimum_amount = request.POST.get('minimum_amount')
        maximum_amount = request.POST.get('maximum_amount')
        minimum_tenure = request.POST.get('minimum_tenure')
        maximum_tenure = request.POST.get('maximum_tenure')

        if float(minimum_amount) > float(maximum_amount):
            messages.error(request, 'Minimum amount cannot exceed maximum amount.')

        elif int(minimum_tenure) > int(maximum_tenure):
            messages.error(request, 'Minimum tenure cannot exceed maximum tenure.')

        else:

            BankLoan.objects.create(
                bank=bank,
                category=category,
                loan_name=request.POST.get('loan_name'),
                description=request.POST.get('description'),
                minimum_amount=minimum_amount,
                maximum_amount=maximum_amount,
                interest_rate=request.POST.get('interest_rate'),
                minimum_tenure=minimum_tenure,
                maximum_tenure=maximum_tenure,
                processing_fee=request.POST.get('processing_fee') or 0,
                minimum_cibil_score=request.POST.get('minimum_cibil_score') or 0,
                minimum_monthly_income=request.POST.get('minimum_monthly_income') or 0
            )

            messages.success(request, 'Bank loan added successfully.')
            return redirect('/view_bank_loans')

    return render(request, 'ADMIN/add_bank_loan.html', {
        'banks': banks,
        'categories': categories
    })


def view_bank_loans(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    loans = BankLoan.objects.select_related('bank', 'category').all()

    return render(request, 'ADMIN/view_bank_loans.html', {
        'loans': loans
    })


def edit_bank_loan(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    loan = get_object_or_404(BankLoan, id=id)
    banks = Bank.objects.filter(is_active=True)
    categories = LoanCategory.objects.filter(is_active=True)

    if request.method == 'POST':

        loan.bank = get_object_or_404(Bank, id=request.POST.get('bank'))
        loan.category = get_object_or_404(
            LoanCategory,
            id=request.POST.get('category')
        )

        loan.loan_name = request.POST.get('loan_name')
        loan.description = request.POST.get('description')
        loan.minimum_amount = request.POST.get('minimum_amount')
        loan.maximum_amount = request.POST.get('maximum_amount')
        loan.interest_rate = request.POST.get('interest_rate')
        loan.minimum_tenure = request.POST.get('minimum_tenure')
        loan.maximum_tenure = request.POST.get('maximum_tenure')
        loan.processing_fee = request.POST.get('processing_fee') or 0
        loan.minimum_cibil_score = request.POST.get('minimum_cibil_score') or 0
        loan.minimum_monthly_income = request.POST.get('minimum_monthly_income') or 0

        loan.save()

        messages.success(request, 'Bank loan updated.')
        return redirect('/view_bank_loans')

    return render(request, 'ADMIN/edit_bank_loan.html', {
        'loan': loan,
        'banks': banks,
        'categories': categories
    })


def delete_bank_loan(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    loan = get_object_or_404(BankLoan, id=id)
    loan.delete()

    messages.success(request, 'Bank loan deleted.')
    return redirect('/view_bank_loans')


# ==========================================
# ADMIN - LOAN REQUIREMENTS
# ==========================================

def add_loan_requirement(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    loan = get_object_or_404(BankLoan, id=id)

    if request.method == 'POST':

        LoanRequirement.objects.create(
            loan=loan,
            requirement_title=request.POST.get('requirement_title'),
            description=request.POST.get('description'),
            is_mandatory=request.POST.get('is_mandatory') == 'on'
        )

        messages.success(request, 'Loan requirement added.')
        return redirect('/view_loan_requirements/' + str(id))

    return render(request, 'ADMIN/add_loan_requirement.html', {
        'loan': loan
    })


def view_loan_requirements(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    loan = get_object_or_404(BankLoan, id=id)
    requirements = LoanRequirement.objects.filter(loan=loan)

    return render(request, 'ADMIN/view_loan_requirements.html', {
        'loan': loan,
        'requirements': requirements
    })


def edit_loan_requirement(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    requirement = get_object_or_404(LoanRequirement, id=id)

    if request.method == 'POST':

        requirement.requirement_title = request.POST.get('requirement_title')
        requirement.description = request.POST.get('description')
        requirement.is_mandatory = request.POST.get('is_mandatory') == 'on'
        requirement.save()

        messages.success(request, 'Requirement updated.')
        return redirect('/view_loan_requirements/' + str(requirement.loan.id))

    return render(request, 'ADMIN/edit_loan_requirement.html', {
        'requirement': requirement
    })


def delete_loan_requirement(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    requirement = get_object_or_404(LoanRequirement, id=id)
    loan_id = requirement.loan.id
    requirement.delete()

    messages.success(request, 'Requirement deleted.')
    return redirect('/view_loan_requirements/' + str(loan_id))


# ==========================================
# ADMIN - DOCUMENT REQUIREMENTS
# ==========================================

def add_document_requirement(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    loan = get_object_or_404(BankLoan, id=id)

    if request.method == 'POST':

        LoanDocumentRequirement.objects.create(
            loan=loan,
            document_name=request.POST.get('document_name'),
            description=request.POST.get('description'),
            is_mandatory=request.POST.get('is_mandatory') == 'on',
            allowed_file_types=request.POST.get('allowed_file_types') or 'pdf,jpg,jpeg,png'
        )

        messages.success(request, 'Document requirement added.')
        return redirect('/view_document_requirements/' + str(id))

    return render(request, 'ADMIN/add_document_requirement.html', {
        'loan': loan
    })


def view_document_requirements(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    loan = get_object_or_404(BankLoan, id=id)
    documents = LoanDocumentRequirement.objects.filter(loan=loan)

    return render(request, 'ADMIN/view_document_requirements.html', {
        'loan': loan,
        'documents': documents
    })


def edit_document_requirement(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    document = get_object_or_404(LoanDocumentRequirement, id=id)

    if request.method == 'POST':

        document.document_name = request.POST.get('document_name')
        document.description = request.POST.get('description')
        document.is_mandatory = request.POST.get('is_mandatory') == 'on'
        document.allowed_file_types = request.POST.get('allowed_file_types')
        document.save()

        messages.success(request, 'Document requirement updated.')
        return redirect('/view_document_requirements/' + str(document.loan.id))

    return render(request, 'ADMIN/edit_document_requirement.html', {
        'document': document
    })


def delete_document_requirement(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    document = get_object_or_404(LoanDocumentRequirement, id=id)
    loan_id = document.loan.id
    document.delete()

    messages.success(request, 'Document requirement deleted.')
    return redirect('/view_document_requirements/' + str(loan_id))


# ==========================================
# ADMIN - USER MANAGEMENT
# ==========================================

def view_users(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    users = UserRegistration.objects.select_related('login').all()

    return render(request, 'ADMIN/view_users.html', {
        'users': users
    })


def view_user_details(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    user = get_object_or_404(UserRegistration, id=id)
    applications = LoanApplication.objects.filter(user=user).select_related(
        'loan', 'loan__bank'
    ).order_by('-submitted_at')

    financial = UserFinancialDetails.objects.filter(user=user).first()

    return render(request, 'ADMIN/view_user_details.html', {
        'user': user,
        'financial': financial,
        'applications': applications
    })


def block_unblock_user(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    user = get_object_or_404(UserRegistration, id=id)

    user.is_blocked = not user.is_blocked
    user.save()

    messages.success(request, 'User account status updated.')
    return redirect('/view_users')


# ==========================================
# ADMIN - APPLICATION MANAGEMENT
# ==========================================

def admin_view_applications(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    applications = LoanApplication.objects.select_related(
        'user', 'loan', 'loan__bank', 'assigned_officer'
    ).order_by('-submitted_at')

    status = request.GET.get('status')
    bank_id = request.GET.get('bank')

    if status:
        applications = applications.filter(application_status=status)

    if bank_id:
        applications = applications.filter(loan__bank_id=bank_id)

    banks = Bank.objects.all()

    return render(request, 'ADMIN/admin_view_applications.html', {
        'applications': applications,
        'banks': banks,
        'selected_status': status,
        'selected_bank': bank_id
    })


def admin_application_details(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    application = get_object_or_404(
        LoanApplication.objects.select_related(
            'user', 'loan', 'loan__bank', 'assigned_officer'
        ),
        id=id
    )

    documents = application.documents.all()
    predictions = application.predictions.all().order_by('-predicted_at')
    history = application.status_history.all()
    officers = LoanOfficerRegistration.objects.filter(
        bank_assignments__bank=application.loan.bank,
        bank_assignments__is_active=True,
        is_active=True
    ).distinct()

    return render(request, 'ADMIN/admin_application_details.html', {
        'application': application,
        'documents': documents,
        'predictions': predictions,
        'history': history,
        'officers': officers
    })


def admin_assign_application(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    application = get_object_or_404(LoanApplication, id=id)

    officers = LoanOfficerRegistration.objects.filter(
        bank_assignments__bank=application.loan.bank,
        bank_assignments__is_active=True,
        is_active=True
    ).distinct()

    if request.method == 'POST':

        officer = get_object_or_404(
            officers,
            id=request.POST.get('officer')
        )

        application.assigned_officer = officer

        old_status = application.application_status
        application.application_status = 'pending'
        application.save()

        ApplicationStatusHistory.objects.create(
            application=application,
            previous_status=old_status,
            new_status='pending',
            changed_by_id=request.session['userid'],
            remarks='Application assigned to loan officer.'
        )

        Notification.objects.create(
            recipient=officer.login,
            application=application,
            title='New Loan Application Assigned',
            message='Application ' + application.application_number + ' has been assigned to you.'
        )

        messages.success(request, 'Application assigned successfully.')
        return redirect('/admin_application_details/' + str(id))

    return render(request, 'ADMIN/admin_assign_application.html', {
        'application': application,
        'officers': officers
    })


# ==========================================
# ADMIN - MANAGE APPLICATION STATUS
# ==========================================

def admin_update_application_status(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    application = get_object_or_404(LoanApplication, id=id)

    if request.method == 'POST':

        old_status = application.application_status
        new_status = request.POST.get('application_status')
        remarks = request.POST.get('remarks', '')

        valid_statuses = [
            'submitted', 'pending', 'under_review',
            'additional_documents', 'approved',
            'rejected', 'cancelled'
        ]

        if new_status not in valid_statuses:
            messages.error(request, 'Invalid application status.')
            return redirect('/admin_application_details/' + str(id))

        if new_status == 'rejected' and not remarks.strip():
            messages.error(request, 'Rejection reason is required.')
            return redirect('/admin_application_details/' + str(id))

        application.application_status = new_status

        if new_status == 'rejected':
            application.rejection_reason = remarks

        application.officer_remarks = remarks

        if new_status in ['approved', 'rejected']:
            application.decision_at = timezone.now()

        application.save()

        ApplicationStatusHistory.objects.create(
            application=application,
            previous_status=old_status,
            new_status=new_status,
            changed_by_id=request.session['userid'],
            remarks=remarks
        )

        Notification.objects.create(
            recipient=application.user.login,
            application=application,
            title='Loan Application Status Updated',
            message='Your application ' + application.application_number +
                    ' status is now ' + new_status + '. ' + remarks
        )

        messages.success(request, 'Application status updated.')

    return redirect('/admin_application_details/' + str(id))


# ==========================================
# ADMIN - ML ACTIVITY MONITORING
# ==========================================

def admin_ml_activities(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    predictions = LoanPrediction.objects.select_related(
        'application', 'application__user',
        'application__loan', 'application__loan__bank'
    ).order_by('-predicted_at')

    total_predictions = predictions.count()
    eligible = predictions.filter(predicted_result='eligible').count()
    not_eligible = predictions.filter(predicted_result='not_eligible').count()

    latest_prediction = predictions.first()

    return render(request, 'ADMIN/admin_ml_activities.html', {
        'predictions': predictions,
        'total_predictions': total_predictions,
        'eligible': eligible,
        'not_eligible': not_eligible,
        'latest_prediction': latest_prediction
    })


def admin_prediction_details(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    prediction = get_object_or_404(
        LoanPrediction.objects.select_related('application'),
        id=id
    )

    return render(request, 'ADMIN/admin_prediction_details.html', {
        'prediction': prediction
    })


# ==========================================
# ADMIN - STATISTICS AND REPORTS
# ==========================================

def admin_statistics(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    total_applications = LoanApplication.objects.count()

    bank_statistics = Bank.objects.annotate(
        total_applications=Count('loans__applications', distinct=True),
        approved=Count(
            'loans__applications',
            filter=Q(loans__applications__application_status='approved'),
            distinct=True
        ),
        rejected=Count(
            'loans__applications',
            filter=Q(loans__applications__application_status='rejected'),
            distinct=True
        )
    )

    category_statistics = LoanCategory.objects.annotate(
        total_applications=Count('bank_loans__applications', distinct=True)
    )

    status_statistics = LoanApplication.objects.values(
        'application_status'
    ).annotate(total=Count('id'))

    return render(request, 'ADMIN/admin_statistics.html', {
        'total_applications': total_applications,
        'bank_statistics': bank_statistics,
        'category_statistics': category_statistics,
        'status_statistics': status_statistics
    })


def admin_generate_report(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    applications = LoanApplication.objects.select_related(
        'user', 'loan', 'loan__bank', 'loan__category'
    ).order_by('-submitted_at')

    if request.method == 'POST':

        bank_id = request.POST.get('bank')
        status = request.POST.get('status')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')

        if bank_id:
            applications = applications.filter(loan__bank_id=bank_id)

        if status:
            applications = applications.filter(application_status=status)

        if start_date:
            applications = applications.filter(submitted_at__date__gte=start_date)

        if end_date:
            applications = applications.filter(submitted_at__date__lte=end_date)

    banks = Bank.objects.all()

    return render(request, 'ADMIN/admin_generate_report.html', {
        'applications': applications,
        'banks': banks,
        'total': applications.count(),
        'approved': applications.filter(application_status='approved').count(),
        'rejected': applications.filter(application_status='rejected').count(),
        'pending': applications.filter(
            application_status__in=['submitted', 'pending', 'under_review']
        ).count()
    })


# ==========================================
# ADMIN - FEEDBACK AND REPORT MANAGEMENT
# ==========================================

def admin_view_feedback(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    feedbacks = Feedback.objects.select_related(
        'user', 'application', 'application__loan', 'application__loan__bank'
    ).order_by('-created_at')

    return render(request, 'ADMIN/admin_view_feedback.html', {
        'feedbacks': feedbacks
    })


def admin_view_reports(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    reports = Report.objects.select_related(
        'user', 'application', 'application__loan'
    ).order_by('-created_at')

    return render(request, 'ADMIN/admin_view_reports.html', {
        'reports': reports
    })


def admin_update_report(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    report = get_object_or_404(Report, id=id)

    if request.method == 'POST':

        status = request.POST.get('status')

        if status not in ['pending', 'investigating', 'resolved', 'rejected']:
            messages.error(request, 'Invalid report status.')
            return redirect('/admin_view_reports')

        report.status = status
        report.admin_remarks = request.POST.get('admin_remarks')
        report.save()

        Notification.objects.create(
            recipient=report.user.login,
            application=report.application,
            title='Report Updated',
            message='Your report status is now ' + status + '.'
        )

        messages.success(request, 'Report updated.')
        return redirect('/admin_view_reports')

    return render(request, 'ADMIN/admin_update_report.html', {
        'report': report
    })


# ==========================================
# ADMIN - SEND NOTIFICATION
# ==========================================

def admin_send_notification(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    users = Login.objects.filter(user_type__in=['User', 'Loan Officer'])

    if request.method == 'POST':

        recipient_type = request.POST.get('recipient_type')
        title = request.POST.get('title')
        message = request.POST.get('message')

        if recipient_type == 'All':
            recipients = users

        else:
            recipients = users.filter(user_type=recipient_type)

        for recipient in recipients:
            Notification.objects.create(
                recipient=recipient,
                title=title,
                message=message
            )

        messages.success(request, 'Notifications sent successfully.')
        return redirect('/admin_send_notification')

    return render(request, 'ADMIN/admin_send_notification.html')


# ==========================================
# LOAN OFFICER DASHBOARD
# ==========================================

def officer_home(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Loan Officer':
        return redirect('/login')

    officer = get_object_or_404(
        LoanOfficerRegistration,
        login_id=request.session['userid'],
        is_active=True
    )

    applications = LoanApplication.objects.filter(
        assigned_officer=officer
    )

    total_applications = applications.count()
    pending = applications.filter(
        application_status__in=['submitted', 'pending', 'under_review']
    ).count()
    approved = applications.filter(application_status='approved').count()
    rejected = applications.filter(application_status='rejected').count()

    recent_applications = applications.select_related(
        'user', 'loan', 'loan__bank'
    ).order_by('-submitted_at')[:10]

    return render(request, 'OFFICER/officer_home.html', {
        'officer': officer,
        'total_applications': total_applications,
        'pending': pending,
        'approved': approved,
        'rejected': rejected,
        'recent_applications': recent_applications
    })


# ==========================================
# LOAN OFFICER - ASSIGNED APPLICATIONS
# ==========================================

def officer_view_applications(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Loan Officer':
        return redirect('/login')

    officer = get_object_or_404(
        LoanOfficerRegistration,
        login_id=request.session['userid'],
        is_active=True
    )

    applications = LoanApplication.objects.filter(
        assigned_officer=officer
    ).select_related('user', 'loan', 'loan__bank').order_by('-submitted_at')

    status = request.GET.get('status')

    if status:
        applications = applications.filter(application_status=status)

    return render(request, 'OFFICER/officer_view_applications.html', {
        'applications': applications,
        'selected_status': status
    })


def officer_application_details(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Loan Officer':
        return redirect('/login')

    officer = get_object_or_404(
        LoanOfficerRegistration,
        login_id=request.session['userid'],
        is_active=True
    )

    application = get_object_or_404(
        LoanApplication.objects.select_related(
            'user', 'loan', 'loan__bank', 'loan__category'
        ),
        id=id,
        assigned_officer=officer
    )

    documents = application.documents.all()
    predictions = application.predictions.all().order_by('-predicted_at')
    history = application.status_history.all()
    messages_list = application.messages.select_related('sender').all()
    financial = UserFinancialDetails.objects.filter(
        user=application.user
    ).first()

    previous_applications = LoanApplication.objects.filter(
        user=application.user
    ).exclude(id=application.id).select_related(
        'loan', 'loan__bank'
    ).order_by('-submitted_at')

    return render(request, 'OFFICER/officer_application_details.html', {
        'application': application,
        'documents': documents,
        'predictions': predictions,
        'history': history,
        'messages_list': messages_list,
        'financial': financial,
        'previous_applications': previous_applications
    })


# ==========================================
# LOAN OFFICER - DOCUMENT VERIFICATION
# ==========================================

def officer_verify_document(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Loan Officer':
        return redirect('/login')

    officer = get_object_or_404(
        LoanOfficerRegistration,
        login_id=request.session['userid'],
        is_active=True
    )

    document = get_object_or_404(
        ApplicationDocument,
        id=id,
        application__assigned_officer=officer
    )

    if request.method == 'POST':

        status = request.POST.get('verification_status')

        if status not in ['pending', 'verified', 'rejected']:
            messages.error(request, 'Invalid document status.')
            return redirect(
                '/officer_application_details/' + str(document.application.id)
            )

        document.verification_status = status
        document.verification_remarks = request.POST.get('verification_remarks')
        document.save()

        Notification.objects.create(
            recipient=document.application.user.login,
            application=document.application,
            title='Document Verification Updated',
            message=document.document_name + ' verification status: ' + status
        )

        messages.success(request, 'Document verification updated.')

    return redirect(
        '/officer_application_details/' + str(document.application.id)
    )


# ==========================================
# LOAN OFFICER - REQUEST ADDITIONAL DOCUMENT
# ==========================================

def officer_request_document(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Loan Officer':
        return redirect('/login')

    officer = get_object_or_404(
        LoanOfficerRegistration,
        login_id=request.session['userid'],
        is_active=True
    )

    application = get_object_or_404(
        LoanApplication,
        id=id,
        assigned_officer=officer
    )

    if request.method == 'POST':

        document_name = request.POST.get('document_name')
        request_message = request.POST.get('request_message')

        AdditionalDocumentRequest.objects.create(
            application=application,
            officer=officer,
            document_name=document_name,
            request_message=request_message
        )

        old_status = application.application_status
        application.application_status = 'additional_documents'
        application.save()

        ApplicationStatusHistory.objects.create(
            application=application,
            previous_status=old_status,
            new_status='additional_documents',
            changed_by_id=request.session['userid'],
            remarks=request_message
        )

        Notification.objects.create(
            recipient=application.user.login,
            application=application,
            title='Additional Document Required',
            message=document_name + ': ' + request_message
        )

        messages.success(request, 'Additional document request sent.')
        return redirect('/officer_application_details/' + str(id))

    return render(request, 'OFFICER/officer_request_document.html', {
        'application': application
    })


# ==========================================
# LOAN OFFICER - VIEW ADDITIONAL DOCUMENTS
# ==========================================

def officer_view_additional_documents(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Loan Officer':
        return redirect('/login')

    officer = get_object_or_404(
        LoanOfficerRegistration,
        login_id=request.session['userid'],
        is_active=True
    )

    application = get_object_or_404(
        LoanApplication,
        id=id,
        assigned_officer=officer
    )

    documents = AdditionalDocumentRequest.objects.filter(
        application=application,
        officer=officer
    ).select_related('uploaded_document')

    return render(request, 'OFFICER/officer_view_additional_documents.html', {
        'application': application,
        'documents': documents
    })


# ==========================================
# LOAN OFFICER - UPDATE LOAN STATUS
# ==========================================

def officer_update_application_status(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Loan Officer':
        return redirect('/login')

    officer = get_object_or_404(
        LoanOfficerRegistration,
        login_id=request.session['userid'],
        is_active=True
    )

    application = get_object_or_404(
        LoanApplication,
        id=id,
        assigned_officer=officer
    )

    if request.method == 'POST':

        new_status = request.POST.get('application_status')
        remarks = request.POST.get('officer_remarks', '')

        valid_statuses = [
            'pending', 'under_review',
            'approved', 'rejected'
        ]

        if new_status not in valid_statuses:
            messages.error(request, 'Invalid status.')
            return redirect('/officer_application_details/' + str(id))

        if new_status == 'rejected' and not remarks.strip():
            messages.error(request, 'Rejection reason is required.')
            return redirect('/officer_application_details/' + str(id))

        old_status = application.application_status

        application.application_status = new_status
        application.officer_remarks = remarks

        if new_status == 'rejected':
            application.rejection_reason = remarks

        if new_status in ['approved', 'rejected']:
            application.decision_at = timezone.now()

        application.save()

        ApplicationStatusHistory.objects.create(
            application=application,
            previous_status=old_status,
            new_status=new_status,
            changed_by_id=request.session['userid'],
            remarks=remarks
        )

        Notification.objects.create(
            recipient=application.user.login,
            application=application,
            title='Loan Application Status Updated',
            message='Your loan application status is ' + new_status +
                    '. Reason/remarks: ' + remarks
        )

        messages.success(request, 'Application status updated.')

    return redirect('/officer_application_details/' + str(id))


# ==========================================
# LOAN OFFICER - SEND MESSAGE
# ==========================================

def officer_send_message(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Loan Officer':
        return redirect('/login')

    officer = get_object_or_404(
        LoanOfficerRegistration,
        login_id=request.session['userid'],
        is_active=True
    )

    application = get_object_or_404(
        LoanApplication,
        id=id,
        assigned_officer=officer
    )

    if request.method == 'POST':

        message = request.POST.get('message')
        attachment = request.FILES.get('attachment')

        ApplicationMessage.objects.create(
            application=application,
            sender_id=request.session['userid'],
            message=message,
            attachment=attachment
        )

        Notification.objects.create(
            recipient=application.user.login,
            application=application,
            title='New Message from Loan Officer',
            message='You have received a new message regarding your loan application.'
        )

        messages.success(request, 'Message sent successfully.')

    return redirect('/officer_application_details/' + str(id))


# ==========================================
# LOAN OFFICER - PROFILE
# ==========================================

def officer_profile(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Loan Officer':
        return redirect('/login')

    officer = get_object_or_404(
        LoanOfficerRegistration,
        login_id=request.session['userid']
    )

    if request.method == 'POST':

        officer.name = request.POST.get('name')
        officer.email = request.POST.get('email')
        officer.phone = request.POST.get('phone')
        officer.designation = request.POST.get('designation')
        officer.qualification = request.POST.get('qualification')
        officer.address = request.POST.get('address')

        if request.FILES.get('profile_image'):
            officer.profile_image = request.FILES.get('profile_image')

        officer.save()

        messages.success(request, 'Profile updated.')
        return redirect('/officer_profile')

    return render(request, 'OFFICER/officer_profile.html', {
        'officer': officer
    })


# ==========================================
# USER DASHBOARD
# ==========================================

def user_home(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    applications = LoanApplication.objects.filter(user=user)

    total_applications = applications.count()
    approved = applications.filter(application_status='approved').count()
    rejected = applications.filter(application_status='rejected').count()
    pending = applications.filter(
        application_status__in=[
            'submitted', 'pending', 'under_review', 'additional_documents'
        ]
    ).count()

    recent_applications = applications.select_related(
        'loan', 'loan__bank'
    ).order_by('-submitted_at')[:10]

    notifications = Notification.objects.filter(
        recipient=user.login,
        is_read=False
    ).order_by('-created_at')[:5]

    return render(request, 'USER/user_home.html', {
        'user': user,
        'total_applications': total_applications,
        'approved': approved,
        'rejected': rejected,
        'pending': pending,
        'recent_applications': recent_applications,
        'notifications': notifications
    })


# ==========================================
# USER - PROFILE
# ==========================================

def user_profile(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    if request.method == 'POST':

        user.name = request.POST.get('name')
        user.email = request.POST.get('email')
        user.phone = request.POST.get('phone')
        user.address = request.POST.get('address')
        user.date_of_birth = request.POST.get('date_of_birth') or None
        user.gender = request.POST.get('gender')

        if request.FILES.get('profile_image'):
            user.profile_image = request.FILES.get('profile_image')

        user.save()

        messages.success(request, 'Profile updated successfully.')
        return redirect('/user_profile')

    return render(request, 'USER/user_profile.html', {
        'user': user
    })


# ==========================================
# USER - FINANCIAL DETAILS
# ==========================================

def user_financial_details(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    financial = UserFinancialDetails.objects.filter(user=user).first()

    if request.method == 'POST':

        data = {
            'cibil_score': request.POST.get('cibil_score'),
            'monthly_income': request.POST.get('monthly_income'),
            'employment_type': request.POST.get('employment_type'),
            'company_name': request.POST.get('company_name'),
            'job_designation': request.POST.get('job_designation'),
            'work_experience': request.POST.get('work_experience') or 0,
            'existing_loan_amount': request.POST.get('existing_loan_amount') or 0,
            'monthly_emi': request.POST.get('monthly_emi') or 0,
            'other_monthly_expenses': request.POST.get('other_monthly_expenses') or 0
        }

        try:

            if financial:
                for field, value in data.items():
                    setattr(financial, field, value)

                financial.save()

            else:
                UserFinancialDetails.objects.create(
                    user=user,
                    **data
                )

            messages.success(request, 'Financial details saved successfully.')
            return redirect('/user_financial_details')

        except Exception:
            messages.error(request, 'Please enter valid financial details.')

    return render(request, 'USER/user_financial_details.html', {
        'financial': financial
    })


# ==========================================
# USER - VIEW AVAILABLE BANK LOANS
# ==========================================

def user_view_loans(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    loans = BankLoan.objects.filter(
        is_active=True,
        bank__is_active=True,
        category__is_active=True
    ).select_related('bank', 'category')

    categories = LoanCategory.objects.filter(is_active=True)

    category_id = request.GET.get('category')
    bank_id = request.GET.get('bank')

    if category_id:
        loans = loans.filter(category_id=category_id)

    if bank_id:
        loans = loans.filter(bank_id=bank_id)

    active_loan_ids = set(
        LoanApplication.objects.filter(
            user=user,
            application_status__in=[
                'submitted', 'pending', 'under_review',
                'additional_documents', 'approved'
            ]
        ).values_list('loan_id', flat=True)
    )
    rejected_loan_ids = set(
        LoanApplication.objects.filter(
            user=user,
            application_status='rejected'
        ).values_list('loan_id', flat=True)
    ) - active_loan_ids

    return render(request, 'USER/user_view_loans.html', {
        'loans': loans,
        'categories': categories,
        'banks': Bank.objects.filter(is_active=True),
        'active_loan_ids': active_loan_ids,
        'rejected_loan_ids': rejected_loan_ids,
    })


def user_loan_details(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    loan = get_object_or_404(
        BankLoan.objects.select_related('bank', 'category'),
        id=id,
        is_active=True,
        bank__is_active=True
    )

    requirements = loan.requirements.all()
    documents = loan.document_requirements.all()

    financial = UserFinancialDetails.objects.filter(user=user).first()

    active_application = LoanApplication.objects.filter(
        user=user,
        loan=loan,
        application_status__in=[
            'submitted', 'pending', 'under_review',
            'additional_documents', 'approved'
        ]
    ).order_by('-submitted_at').first()

    rejected_application = None
    if not active_application:
        rejected_application = LoanApplication.objects.filter(
            user=user,
            loan=loan,
            application_status='rejected'
        ).order_by('-submitted_at').first()

    return render(request, 'USER/user_loan_details.html', {
        'loan': loan,
        'requirements': requirements,
        'documents': documents,
        'financial': financial,
        'active_application': active_application,
        'rejected_application': rejected_application,
    })


# ==========================================
# USER - APPLY FOR LOAN
# ==========================================

def _calculate_monthly_emi(principal, annual_rate_pct, tenure_months):
    """Calculate standard reducing-balance monthly EMI."""
    if tenure_months <= 0:
        return 0.0
    monthly_rate = float(annual_rate_pct) / (12.0 * 100.0)
    if monthly_rate <= 0:
        return float(principal) / tenure_months
    factor = (1.0 + monthly_rate) ** tenure_months
    return float(principal) * monthly_rate * factor / (factor - 1.0)


def _run_loan_prediction(application, loan, financial, no_of_dependents=0, education=1, total_assets=0.0):
    """Run Hugging Face ML prediction combined with bank policy & DTI guardrails."""
    model_path = os.path.join(settings.BASE_DIR, 'model.pkl')
    scaler_path = os.path.join(settings.BASE_DIR, 'scaler.pkl')
    if not (os.path.exists(model_path) and os.path.exists(scaler_path)):
        return None

    import pickle
    import pandas as pd

    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    with open(scaler_path, 'rb') as f:
        scaler = pickle.load(f)

    monthly_income = float(financial.monthly_income)
    cibil_score_val = float(financial.cibil_score)
    loan_amount = float(application.requested_amount)
    tenure_months = int(application.requested_tenure)
    loan_term_years = round(tenure_months / 12.0, 2)
    self_employed = 1 if financial.employment_type in ('self_employed', 'business') else 0

    feature_dict = {
        'no_of_dependents': int(no_of_dependents),
        'education': int(education),
        'self_employed': self_employed,
        'income_annum': monthly_income * 12.0,
        'loan_amount': loan_amount,
        'loan_term': loan_term_years,
        'cibil_score': cibil_score_val,
        'Assets': float(total_assets),
    }

    input_df = pd.DataFrame([feature_dict])
    scaled_input = scaler.transform(input_df)

    ml_pred = int(model.predict(scaled_input)[0])
    ml_prob = float(model.predict_proba(scaled_input)[0][1]) * 100.0 if hasattr(model, 'predict_proba') else (100.0 if ml_pred == 1 else 0.0)

    new_emi = _calculate_monthly_emi(loan_amount, loan.interest_rate, tenure_months)
    total_emi = float(financial.monthly_emi) + new_emi
    dti_ratio = (total_emi / monthly_income) if monthly_income > 0 else 1.0

    failures = []
    if cibil_score_val < float(loan.minimum_cibil_score):
        failures.append(f'CIBIL score ({int(cibil_score_val)}) is below bank minimum ({loan.minimum_cibil_score})')
    if monthly_income < float(loan.minimum_monthly_income):
        failures.append(f'Monthly income ({monthly_income:.0f}) is below bank minimum ({float(loan.minimum_monthly_income):.0f})')
    if financial.employment_type == 'unemployed':
        failures.append('Applicant employment status is Unemployed')
    if dti_ratio > 0.65:
        failures.append(f'Total EMI-to-income ratio ({dti_ratio * 100:.1f}%) exceeds 65% affordability limit')

    if failures:
        final_prob = min(ml_prob, 38.0)
        result = 'not_eligible'
        risk = 'high'
        reason_text = 'Policy/Affordability flags: ' + '; '.join(failures) + f'. (Raw ML score: {ml_prob:.2f}%)'
    else:
        adjusted_prob = ml_prob
        if dti_ratio > 0.50:
            adjusted_prob = max(0.0, ml_prob - 8.0)
        elif dti_ratio <= 0.35 and cibil_score_val >= 720:
            adjusted_prob = min(99.5, ml_prob + 3.0)

        final_prob = round(adjusted_prob, 2)
        result = 'eligible' if final_prob >= 50.0 else 'not_eligible'
        if result == 'eligible':
            risk = 'low' if (final_prob >= 75.0 and dti_ratio <= 0.45) else 'medium'
        else:
            risk = 'high' if final_prob < 40.0 else 'medium'

        reason_text = (
            f'Passed bank policy (CIBIL {int(cibil_score_val)} >= {loan.minimum_cibil_score}, '
            f'Est. EMI {new_emi:,.0f}, DTI {dti_ratio * 100:.1f}%). '
            f'ML model score: {ml_prob:.2f}%.'
        )

    contributions = {}
    if hasattr(model, 'coef_'):
        raw_abs = sum(abs(float(c * s)) for c, s in zip(model.coef_[0], scaled_input[0])) or 1.0
        for col, coef_val, scaled_val in zip(input_df.columns, model.coef_[0], scaled_input[0]):
            contributions[col] = round(float(coef_val * scaled_val) / raw_abs * 100.0, 2)

    LoanPrediction.objects.filter(application=application, is_latest=True).update(is_latest=False)

    return LoanPrediction.objects.create(
        application=application,
        predicted_result=result,
        approval_probability=round(final_prob, 2),
        risk_level=risk,
        prediction_reason=reason_text,
        feature_importance=contributions,
        input_data={
            **feature_dict,
            'estimated_new_emi': round(new_emi, 2),
            'total_emi': round(total_emi, 2),
            'dti_ratio_pct': round(dti_ratio * 100.0, 2),
        },
        model_version='waelGabsi01/loan-approval-prediction + Policy Engine',
        model_accuracy=91.50,
        is_latest=True,
    )


def user_apply_loan(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    loan = get_object_or_404(
        BankLoan,
        id=id,
        is_active=True,
        bank__is_active=True
    )

    financial = UserFinancialDetails.objects.filter(user=user).first()

    if not financial:
        messages.error(request, 'Please complete your financial details first.')
        return redirect('/user_financial_details')

    existing_active = LoanApplication.objects.filter(
        user=user,
        loan=loan,
        application_status__in=[
            'submitted', 'pending', 'under_review',
            'additional_documents', 'approved'
        ]
    ).order_by('-submitted_at').first()

    if existing_active:
        messages.error(
            request,
            'You already have an active or approved application for this loan. You can only re-apply if your application is rejected.'
        )
        return redirect('/user_application_details/' + str(existing_active.id))

    if request.method == 'POST':

        requested_amount = request.POST.get('requested_amount')
        requested_tenure = request.POST.get('requested_tenure')

        try:

            if float(requested_amount) < float(loan.minimum_amount) or \
               float(requested_amount) > float(loan.maximum_amount):

                messages.error(request, 'Requested amount is outside the loan limits.')
                return redirect('/user_apply_loan/' + str(id))

            if int(requested_tenure) < loan.minimum_tenure or \
               int(requested_tenure) > loan.maximum_tenure:

                messages.error(request, 'Requested tenure is outside the loan limits.')
                return redirect('/user_apply_loan/' + str(id))

            import uuid

            application_number = 'LOAN-' + uuid.uuid4().hex[:10].upper()

            application = LoanApplication.objects.create(
                user=user,
                loan=loan,
                application_number=application_number,
                requested_amount=requested_amount,
                requested_tenure=requested_tenure,
                cibil_score=financial.cibil_score,
                monthly_income=financial.monthly_income,
                employment_type=financial.employment_type,
                company_name=financial.company_name,
                job_designation=financial.job_designation,
                work_experience=financial.work_experience,
                existing_loan_amount=financial.existing_loan_amount,
                monthly_emi=financial.monthly_emi,
                application_status='submitted'
            )

            ApplicationStatusHistory.objects.create(
                application=application,
                previous_status='',
                new_status='submitted',
                changed_by_id=request.session['userid'],
                remarks='Loan application submitted by user.'
            )

            # ==================================
            # ML PREDICTION (waelGabsi01/loan-approval-prediction)
            # ==================================
            try:
                _run_loan_prediction(
                    application=application,
                    loan=loan,
                    financial=financial,
                    no_of_dependents=int(request.POST.get('no_of_dependents') or 0),
                    education=int(request.POST.get('education') or 1),
                    total_assets=float(request.POST.get('total_assets') or 0),
                )
            except Exception as e:
                print('ML prediction error:', e)

            # ==================================

            messages.success(request, 'Loan application submitted successfully.')
            return redirect('/user_upload_documents/' + str(application.id))

        except (ValueError, TypeError):
            messages.error(request, 'Please enter valid loan details.')

    return render(request, 'USER/user_apply_loan.html', {
        'loan': loan,
        'financial': financial
    })


# ==========================================
# USER - UPLOAD APPLICATION DOCUMENTS
# ==========================================

def user_upload_documents(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    application = get_object_or_404(
        LoanApplication,
        id=id,
        user=user
    )

    document_requirements = application.loan.document_requirements.all()

    if request.method == 'POST':

        document_requirement_id = request.POST.get('document_requirement')
        document_file = request.FILES.get('document_file')

        if not document_file:
            messages.error(request, 'Please select a document.')
            return redirect('/user_upload_documents/' + str(id))

        requirement = None

        if document_requirement_id:
            requirement = get_object_or_404(
                LoanDocumentRequirement,
                id=document_requirement_id,
                loan=application.loan
            )

        ApplicationDocument.objects.create(
            application=application,
            document_requirement=requirement,
            document_name=request.POST.get('document_name') or (
                requirement.document_name if requirement else document_file.name
            ),
            document_file=document_file,
            uploaded_by_id=request.session['userid']
        )

        messages.success(request, 'Document uploaded successfully.')

    return render(request, 'USER/user_upload_documents.html', {
        'application': application,
        'document_requirements': document_requirements,
        'uploaded_documents': application.documents.all()
    })


# ==========================================
# USER - UPLOAD ADDITIONAL DOCUMENTS
# ==========================================

def user_upload_additional_document(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    document_request = get_object_or_404(
        AdditionalDocumentRequest,
        id=id,
        application__user=user,
        status='requested'
    )

    if request.method == 'POST':

        document_file = request.FILES.get('document_file')

        if not document_file:
            messages.error(request, 'Please select a document.')
            return redirect('/user_upload_additional_document/' + str(id))

        document = ApplicationDocument.objects.create(
            application=document_request.application,
            document_name=document_request.document_name,
            document_file=document_file,
            uploaded_by_id=request.session['userid']
        )

        document_request.uploaded_document = document
        document_request.status = 'uploaded'
        document_request.save()

        Notification.objects.create(
            recipient=document_request.officer.login,
            application=document_request.application,
            title='Additional Document Uploaded',
            message='User uploaded the requested document: ' + document_request.document_name
        )

        messages.success(request, 'Additional document uploaded.')

        return redirect('/user_application_details/' + str(document_request.application.id))

    return render(request, 'USER/user_upload_additional_document.html', {
        'document_request': document_request
    })


# ==========================================
# USER - APPLICATION HISTORY
# ==========================================

def user_application_history(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    applications = LoanApplication.objects.filter(
        user=user
    ).select_related(
        'loan', 'loan__bank', 'loan__category', 'assigned_officer'
    ).order_by('-submitted_at')

    return render(request, 'USER/user_application_history.html', {
        'applications': applications
    })


def user_application_details(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    application = get_object_or_404(
        LoanApplication.objects.select_related(
            'loan', 'loan__bank', 'assigned_officer'
        ),
        id=id,
        user=user
    )

    documents = application.documents.all()
    predictions = application.predictions.all().order_by('-predicted_at')
    history = application.status_history.all()
    document_requests = application.additional_document_requests.all()
    messages_list = application.messages.select_related('sender').all()
    user_feedback = Feedback.objects.filter(application=application, user=user).first()
    user_report = Report.objects.filter(application=application, user=user).first()

    return render(request, 'USER/user_application_details.html', {
        'application': application,
        'documents': documents,
        'predictions': predictions,
        'history': history,
        'document_requests': document_requests,
        'messages_list': messages_list,
        'user_feedback': user_feedback,
        'user_report': user_report,
    })


# ==========================================
# USER - CANCEL APPLICATION
# ==========================================

def user_cancel_application(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    application = get_object_or_404(
        LoanApplication,
        id=id,
        user=user
    )

    if application.application_status not in [
        'submitted', 'pending', 'under_review', 'additional_documents'
    ]:
        messages.error(request, 'This application cannot be cancelled.')
        return redirect('/user_application_details/' + str(id))

    old_status = application.application_status
    application.application_status = 'cancelled'
    application.save()

    ApplicationStatusHistory.objects.create(
        application=application,
        previous_status=old_status,
        new_status='cancelled',
        changed_by_id=request.session['userid'],
        remarks='Application cancelled by user.'
    )

    messages.success(request, 'Application cancelled successfully.')
    return redirect('/user_application_history')


# ==========================================
# USER - FEEDBACK MANAGEMENT
# ==========================================

def user_add_feedback(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    application = get_object_or_404(
        LoanApplication,
        id=id,
        user=user
    )

    existing_feedback = Feedback.objects.filter(application=application, user=user).first()
    if existing_feedback:
        messages.info(request, 'You have already submitted feedback for this loan application. You can edit or delete it here.')
        return redirect('/user_edit_feedback/' + str(existing_feedback.id))

    if request.method == 'POST':

        rating = request.POST.get('rating')
        comment = request.POST.get('comment')

        try:

            rating = int(rating)

            if rating < 1 or rating > 5:
                messages.error(request, 'Rating must be between 1 and 5.')

            else:

                Feedback.objects.create(
                    application=application,
                    user=user,
                    rating=rating,
                    subject=request.POST.get('subject'),
                    comment=comment
                )

                messages.success(request, 'Feedback submitted successfully.')
                return redirect('/user_application_details/' + str(id))

        except (ValueError, TypeError):
            messages.error(request, 'Please provide a valid rating.')

    return render(request, 'USER/user_add_feedback.html', {
        'application': application
    })


def user_view_feedback(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    feedbacks = Feedback.objects.filter(
        user=user
    ).select_related('application', 'application__loan')

    return render(request, 'USER/user_view_feedback.html', {
        'feedbacks': feedbacks
    })


def user_edit_feedback(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    feedback = get_object_or_404(Feedback, id=id, user=user)

    if request.method == 'POST':

        try:

            rating = int(request.POST.get('rating'))

            if rating < 1 or rating > 5:
                messages.error(request, 'Rating must be between 1 and 5.')

            else:

                feedback.rating = rating
                feedback.subject = request.POST.get('subject')
                feedback.comment = request.POST.get('comment')
                feedback.save()

                messages.success(request, 'Feedback updated.')
                return redirect('/user_view_feedback')

        except (ValueError, TypeError):
            messages.error(request, 'Invalid rating.')

    return render(request, 'USER/user_edit_feedback.html', {
        'feedback': feedback
    })


def user_delete_feedback(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    feedback = get_object_or_404(Feedback, id=id, user=user)
    feedback.delete()

    messages.success(request, 'Feedback deleted.')
    return redirect('/user_view_feedback')


# ==========================================
# USER - REPORT APPLICATION
# ==========================================

def user_add_report(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    application = get_object_or_404(
        LoanApplication,
        id=id,
        user=user
    )

    existing_report = Report.objects.filter(application=application, user=user).first()
    if existing_report:
        messages.info(request, 'You have already submitted a report for this loan application. You can edit or delete it here.')
        return redirect('/user_edit_report/' + str(existing_report.id))

    if request.method == 'POST':

        Report.objects.create(
            application=application,
            user=user,
            report_type=request.POST.get('report_type'),
            subject=request.POST.get('subject'),
            description=request.POST.get('description')
        )

        messages.success(request, 'Report submitted successfully.')
        return redirect('/user_view_reports')

    return render(request, 'USER/user_add_report.html', {
        'application': application
    })


def user_view_reports(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    reports = Report.objects.filter(
        user=user
    ).select_related('application', 'application__loan')

    return render(request, 'USER/user_view_reports.html', {
        'reports': reports
    })


def user_edit_report(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    report = get_object_or_404(Report, id=id, user=user)

    if request.method == 'POST':
        report.report_type = request.POST.get('report_type')
        report.subject = request.POST.get('subject')
        report.description = request.POST.get('description')
        report.save()

        messages.success(request, 'Report updated successfully.')
        return redirect('/user_view_reports')

    return render(request, 'USER/user_edit_report.html', {
        'report': report
    })


def user_delete_report(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    report = get_object_or_404(Report, id=id, user=user)
    report.delete()

    messages.success(request, 'Report deleted successfully.')
    return redirect('/user_view_reports')


# ==========================================
# USER - APPLICATION MESSAGES
# ==========================================

def user_send_message(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    application = get_object_or_404(
        LoanApplication,
        id=id,
        user=user
    )

    if request.method == 'POST':

        message = request.POST.get('message')
        attachment = request.FILES.get('attachment')

        ApplicationMessage.objects.create(
            application=application,
            sender_id=request.session['userid'],
            message=message,
            attachment=attachment
        )

        if application.assigned_officer:
            Notification.objects.create(
                recipient=application.assigned_officer.login,
                application=application,
                title='New Message from User',
                message='A new message has been received for application ' +
                        application.application_number
            )

        messages.success(request, 'Message sent.')

    return redirect('/user_application_details/' + str(id))


# ==========================================
# USER - NOTIFICATIONS
# ==========================================

def user_notifications(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    notifications = Notification.objects.filter(
        recipient=user.login
    ).order_by('-created_at')

    return render(request, 'USER/user_notifications.html', {
        'notifications': notifications
    })


def user_read_notification(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid'],
        is_blocked=False
    )

    notification = get_object_or_404(
        Notification,
        id=id,
        recipient=user.login
    )

    notification.is_read = True
    notification.save()

    if notification.application:
        return redirect(
            '/user_application_details/' + str(notification.application.id)
        )

    return redirect('/user_notifications')


# ==========================================
# LOAN OFFICER - NOTIFICATIONS
# ==========================================

def officer_notifications(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Loan Officer':
        return redirect('/login')

    notifications = Notification.objects.filter(
        recipient_id=request.session['userid']
    ).order_by('-created_at')

    return render(request, 'OFFICER/officer_notifications.html', {
        'notifications': notifications
    })


def officer_read_notification(request, id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Loan Officer':
        return redirect('/login')

    notification = get_object_or_404(
        Notification,
        id=id,
        recipient_id=request.session['userid']
    )

    notification.is_read = True
    notification.save()

    if notification.application:
        return redirect(
            '/officer_application_details/' + str(notification.application.id)
        )

    return redirect('/officer_notifications')
