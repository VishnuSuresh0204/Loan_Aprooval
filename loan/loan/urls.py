from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from myapp import views


def dual_path(route, view, name=None):
    """Register both no-slash and trailing-slash variants for a route."""
    if not route:
        return [path('', view, name=name)]
    clean = route.rstrip('/')
    return [
        path(clean, view, name=name),
        path(clean + '/', view),
    ]


urlpatterns = [
    path('admin/', admin.site.urls),

    # Public & Auth
    *dual_path('', views.home, name='home'),
    *dual_path('home', views.home, name='home_alt'),
    *dual_path('login', views.login, name='login'),
    *dual_path('logout', views.logout, name='logout'),
    *dual_path('user_register', views.user_register, name='user_register'),

    # Admin Dashboard
    *dual_path('admin_home', views.admin_home, name='admin_home'),

    # Admin - Banks
    *dual_path('add_bank', views.add_bank, name='add_bank'),
    *dual_path('view_banks', views.view_banks, name='view_banks'),
    *dual_path('edit_bank/<int:id>', views.edit_bank, name='edit_bank'),
    *dual_path('delete_bank/<int:id>', views.delete_bank, name='delete_bank'),
    *dual_path('toggle_bank_status/<int:id>', views.toggle_bank_status, name='toggle_bank_status'),

    # Admin - Bank Accounts
    *dual_path('add_bank_account', views.add_bank_account, name='add_bank_account'),
    *dual_path('view_bank_accounts', views.view_bank_accounts, name='view_bank_accounts'),
    *dual_path('edit_bank_account/<int:id>', views.edit_bank_account, name='edit_bank_account'),
    *dual_path('delete_bank_account/<int:id>', views.delete_bank_account, name='delete_bank_account'),

    # Admin - Loan Officers
    *dual_path('add_loan_officer', views.add_loan_officer, name='add_loan_officer'),
    *dual_path('view_loan_officers', views.view_loan_officers, name='view_loan_officers'),
    *dual_path('edit_loan_officer/<int:id>', views.edit_loan_officer, name='edit_loan_officer'),
    *dual_path('delete_loan_officer/<int:id>', views.delete_loan_officer, name='delete_loan_officer'),
    *dual_path('toggle_officer_status/<int:id>', views.toggle_officer_status, name='toggle_officer_status'),

    # Admin - Officer Assignments
    *dual_path('assign_officer_bank', views.assign_officer_bank, name='assign_officer_bank'),
    *dual_path('view_officer_assignments', views.view_officer_assignments, name='view_officer_assignments'),
    *dual_path('remove_officer_assignment/<int:id>', views.remove_officer_assignment, name='remove_officer_assignment'),

    # Admin - Loan Categories
    *dual_path('add_loan_category', views.add_loan_category, name='add_loan_category'),
    *dual_path('view_loan_categories', views.view_loan_categories, name='view_loan_categories'),
    *dual_path('edit_loan_category/<int:id>', views.edit_loan_category, name='edit_loan_category'),
    *dual_path('delete_loan_category/<int:id>', views.delete_loan_category, name='delete_loan_category'),

    # Admin - Bank Loans & Requirements
    *dual_path('add_bank_loan', views.add_bank_loan, name='add_bank_loan'),
    *dual_path('view_bank_loans', views.view_bank_loans, name='view_bank_loans'),
    *dual_path('edit_bank_loan/<int:id>', views.edit_bank_loan, name='edit_bank_loan'),
    *dual_path('delete_bank_loan/<int:id>', views.delete_bank_loan, name='delete_bank_loan'),

    *dual_path('add_loan_requirement/<int:id>', views.add_loan_requirement, name='add_loan_requirement'),
    *dual_path('view_loan_requirements/<int:id>', views.view_loan_requirements, name='view_loan_requirements'),
    *dual_path('edit_loan_requirement/<int:id>', views.edit_loan_requirement, name='edit_loan_requirement'),
    *dual_path('delete_loan_requirement/<int:id>', views.delete_loan_requirement, name='delete_loan_requirement'),

    *dual_path('add_document_requirement/<int:id>', views.add_document_requirement, name='add_document_requirement'),
    *dual_path('view_document_requirements/<int:id>', views.view_document_requirements, name='view_document_requirements'),
    *dual_path('edit_document_requirement/<int:id>', views.edit_document_requirement, name='edit_document_requirement'),
    *dual_path('delete_document_requirement/<int:id>', views.delete_document_requirement, name='delete_document_requirement'),

    # Admin - Users
    *dual_path('view_users', views.view_users, name='view_users'),
    *dual_path('view_user_details/<int:id>', views.view_user_details, name='view_user_details'),
    *dual_path('block_unblock_user/<int:id>', views.block_unblock_user, name='block_unblock_user'),

    # Admin - Applications & ML
    *dual_path('admin_view_applications', views.admin_view_applications, name='admin_view_applications'),
    *dual_path('admin_application_details/<int:id>', views.admin_application_details, name='admin_application_details'),
    *dual_path('admin_assign_application/<int:id>', views.admin_assign_application, name='admin_assign_application'),
    *dual_path('admin_update_application_status/<int:id>', views.admin_update_application_status, name='admin_update_application_status'),
    *dual_path('admin_ml_activities', views.admin_ml_activities, name='admin_ml_activities'),
    *dual_path('admin_prediction_details/<int:id>', views.admin_prediction_details, name='admin_prediction_details'),

    # Admin - Statistics, Reports, Feedback, Notifications
    *dual_path('admin_statistics', views.admin_statistics, name='admin_statistics'),
    *dual_path('admin_generate_report', views.admin_generate_report, name='admin_generate_report'),
    *dual_path('admin_view_feedback', views.admin_view_feedback, name='admin_view_feedback'),
    *dual_path('admin_view_reports', views.admin_view_reports, name='admin_view_reports'),
    *dual_path('admin_update_report/<int:id>', views.admin_update_report, name='admin_update_report'),
    *dual_path('admin_send_notification', views.admin_send_notification, name='admin_send_notification'),

    # Loan Officer
    *dual_path('officer_home', views.officer_home, name='officer_home'),
    *dual_path('officer_view_applications', views.officer_view_applications, name='officer_view_applications'),
    *dual_path('officer_application_details/<int:id>', views.officer_application_details, name='officer_application_details'),
    *dual_path('officer_verify_document/<int:id>', views.officer_verify_document, name='officer_verify_document'),
    *dual_path('officer_request_document/<int:id>', views.officer_request_document, name='officer_request_document'),
    *dual_path('officer_view_additional_documents/<int:id>', views.officer_view_additional_documents, name='officer_view_additional_documents'),
    *dual_path('officer_update_application_status/<int:id>', views.officer_update_application_status, name='officer_update_application_status'),
    *dual_path('officer_send_message/<int:id>', views.officer_send_message, name='officer_send_message'),
    *dual_path('officer_profile', views.officer_profile, name='officer_profile'),
    *dual_path('officer_notifications', views.officer_notifications, name='officer_notifications'),
    *dual_path('officer_read_notification/<int:id>', views.officer_read_notification, name='officer_read_notification'),

    # User / Applicant
    *dual_path('user_home', views.user_home, name='user_home'),
    *dual_path('user_profile', views.user_profile, name='user_profile'),
    *dual_path('user_financial_details', views.user_financial_details, name='user_financial_details'),
    *dual_path('user_view_loans', views.user_view_loans, name='user_view_loans'),
    *dual_path('user_loan_details/<int:id>', views.user_loan_details, name='user_loan_details'),
    *dual_path('user_apply_loan/<int:id>', views.user_apply_loan, name='user_apply_loan'),
    *dual_path('user_upload_documents/<int:id>', views.user_upload_documents, name='user_upload_documents'),
    *dual_path('user_upload_additional_document/<int:id>', views.user_upload_additional_document, name='user_upload_additional_document'),
    *dual_path('user_application_history', views.user_application_history, name='user_application_history'),
    *dual_path('user_application_details/<int:id>', views.user_application_details, name='user_application_details'),
    *dual_path('user_cancel_application/<int:id>', views.user_cancel_application, name='user_cancel_application'),
    *dual_path('user_add_feedback/<int:id>', views.user_add_feedback, name='user_add_feedback'),
    *dual_path('user_view_feedback', views.user_view_feedback, name='user_view_feedback'),
    *dual_path('user_edit_feedback/<int:id>', views.user_edit_feedback, name='user_edit_feedback'),
    *dual_path('user_delete_feedback/<int:id>', views.user_delete_feedback, name='user_delete_feedback'),
    *dual_path('user_add_report/<int:id>', views.user_add_report, name='user_add_report'),
    *dual_path('user_view_reports', views.user_view_reports, name='user_view_reports'),
    *dual_path('user_edit_report/<int:id>', views.user_edit_report, name='user_edit_report'),
    *dual_path('user_delete_report/<int:id>', views.user_delete_report, name='user_delete_report'),
    *dual_path('user_send_message/<int:id>', views.user_send_message, name='user_send_message'),
    *dual_path('user_notifications', views.user_notifications, name='user_notifications'),
    *dual_path('user_read_notification/<int:id>', views.user_read_notification, name='user_read_notification'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
