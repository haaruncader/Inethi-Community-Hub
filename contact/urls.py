from django.urls import path
from . import views

urlpatterns = [
    path('', views.contact_view, name='contact_view'),
    path('add/', views.contact_create, name='contact_create'),
    path('<int:pk>/edit/', views.contact_edit, name='contact_edit'),
    path('<int:pk>/delete/', views.contact_delete, name='contact_delete'),
]