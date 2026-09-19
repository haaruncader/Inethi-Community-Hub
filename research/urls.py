from django.urls import path
from . import views
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('', views.topic_list, name='topic_list'),
    path('create/', views.topic_create, name='topic_create'),
    path('<int:pk>/', views.topic_detail, name='topic_detail'),
    path('<int:pk>/delete/', views.topic_delete, name='topic_delete'),
    path('comment/<int:pk>/delete/', views.comment_delete, name='comment_delete'),
    path('comment/<int:pk>/edit/', views.comment_edit, name='comment_edit'),
    path('<int:pk>/edit/', views.topic_edit, name='topic_edit'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)