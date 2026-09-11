from django.urls import path
from . import views

urlpatterns = [
    path('report/<str:app_label>/<str:model_name>/<int:object_id>/', views.report_content, name='report_content'),
]