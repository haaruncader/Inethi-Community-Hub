"""
URL configuration for comhub project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.views import LogoutView
from django.views.generic import TemplateView
from accounts import views as account_views
from adverts.views import advert_list
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('signup/', account_views.signup, name='signup'),
    path('login/', account_views.EmailLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(next_page='landing'), name='logout'),
    path('apply-researcher/', account_views.apply_researcher, name='apply-researcher'),
    path('home/', account_views.landing_page, name='home'),
    path('adverts/', include('adverts.urls')),
    path('jobs', advert_list, name='jobs'),
    path('', account_views.landing_page, name='landing'),
    path('notifications/', include('notifications.urls')),
    path('surveys/', include('surveys.urls')),
    path('i18n/', include('django.conf.urls.i18n')),
    path('settings/', account_views.settings_view, name='settings'),
    path('workshops/', include('workshops.urls')),
    path('research/', include('research.urls')),
    path('contact/', include('contact.urls')),
    path('review-applications/', account_views.review_applications, name='review_applications'),
    path('review-applications/<int:application_id>/approve/', account_views.approve_researcher_application, name='approve_researcher_application'),
    path('review-applications/<int:application_id>/reject/', account_views.reject_researcher_application, name='reject_researcher_application'),
    path('signup/researcher/', account_views.researcher_signup, name='researcher_signup'),
    path('admin-signup/', account_views.admin_signup, name='admin_signup'),
    path('moderation/', include('moderation.urls')),
    path('audit-logs/', include('auditlog.urls')),
    path('stats/', include('stats.urls')),
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='password_reset.html',
        email_template_name='password_reset_email.html',
        subject_template_name='password_reset_subject.txt',
    ), name='password_reset'),

    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='password_reset_done.html'
    ), name='password_reset_done'),

    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='password_reset_confirm.html'
    ), name='password_reset_confirm'),

    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='password_reset_complete.html'
    ), name='password_reset_complete'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)