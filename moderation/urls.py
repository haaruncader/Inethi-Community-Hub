from django.urls import path
from . import views

urlpatterns = [
    path('report/<str:app_label>/<str:model_name>/<int:object_id>/', views.report_content, name='report_content'),
    path('my-job-reports/', views.my_job_reports, name='my_job_reports'),
    path('job-reports/', views.job_reports_admin, name='job_reports_admin'),
    path('job-reports/<int:report_id>/dismiss/', views.dismiss_report, name='dismiss_report'),
    path('job-reports/<int:report_id>/review/', views.resolve_report, name='resolve_report'),
    path('job-reports/<int:report_id>/delete-content/', views.delete_reported_content, name='delete_reported_content'),
]
