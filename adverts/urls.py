from django.urls import path
from . import views

urlpatterns = [
    path('', views.advert_list, name='advert_list'),
    path('create/', views.advert_create, name='advert_create'),
    path('profile/', views.profile_view, name='profile'),
    path('<int:pk>/', views.advert_detail, name='advert_detail'),
    path('<int:pk>/delete/', views.advert_delete, name='advert_delete'),
    path('<int:pk>/close/', views.advert_close, name='advert_close'),
    path('<int:pk>/interview-slots/', views.manage_interview_slots, name='manage_interview_slots'),
    path('<int:pk>/available-slots/', views.view_available_slots, name='view_available_slots'),
    path('book-slot/<int:slot_id>/', views.book_slot, name='book_slot'),
    path('my-interviews/', views.my_interviews, name='my_interviews'),
    path('application/<int:application_id>/accept/', views.accept_application, name='accept_application'),
    path('application/<int:application_id>/reject/', views.reject_application, name='reject_application'),
    path('slot/<int:slot_id>/cancel/', views.cancel_slot, name='cancel_slot'),
    path('slot/<int:slot_id>/delete/', views.delete_slot, name='delete_slot'),
    path('slot/<int:slot_id>/reschedule/', views.reschedule_booking, name='reschedule_booking'),
    path('<int:pk>/edit/', views.advert_edit, name='advert_edit'),
]