from django.urls import path
from . import views

urlpatterns = [
    path('', views.workshop_list, name='workshop_list'),
    path('create/', views.workshop_create, name='workshop_create'),
    path('<int:pk>/', views.workshop_detail, name='workshop_detail'),
    path('<int:pk>/signup/', views.signup_for_workshop, name='workshop_signup'),
    path('<int:pk>/cancel/', views.workshop_cancel_signup, name='workshop_cancel_signup'),
    path('<int:pk>/attendees/', views.workshop_attendees, name='workshop_attendees'),
    path('<int:pk>/delete/', views.workshop_delete, name='workshop_delete'),
    path('<int:pk>/edit/', views.workshop_edit, name='workshop_edit'),
]