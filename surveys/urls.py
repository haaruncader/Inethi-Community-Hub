from django.urls import path
from . import views

urlpatterns = [
    path('', views.survey_list, name='survey_list'),
    path('create/', views.survey_create, name='survey_create'),
    path('dashboard/', views.survey_dashboard, name='survey_dashboard'),
    path('<int:pk>/edit/', views.survey_edit, name='survey_edit'),
    path('<int:pk>/close/', views.survey_close, name='survey_close'),
    path('<int:pk>/admin-delete/', views.survey_admin_delete, name='survey_admin_delete'),
    path('<int:pk>/', views.survey_detail, name='survey_detail'),
    path('<int:pk>/delete/', views.survey_delete, name='survey_delete'),
]
