from django.urls import path
from . import views

urlpatterns = [
    path('', views.advert_list, name='advert_list'),
    path('create/', views.advert_create, name='advert_create'),
    path('profile/', views.profile_view, name='profile'),
    path('<int:pk>/', views.advert_detail, name='advert_detail'),
    path('<int:pk>/delete/', views.advert_delete, name='advert_delete'),
]