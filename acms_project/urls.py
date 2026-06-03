"""
URL configuration for acms_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from accounts.views import (
    home_view, about_view, complaint_categories_view,
    explore_lira_view, check_status_view, faq_view,
    dashboard_view, submit_complaint_view
)
from django.conf import settings               # <-- add this import
from django.conf.urls.static import static  

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),
    path('about/', about_view, name='about'),
    path('categories/', complaint_categories_view, name='complaint_categories'),
    path('explore/', explore_lira_view, name='explore_lira'),
    path('check-status/', check_status_view, name='check_status'),
    path('faq/', faq_view, name='faq'),
    path('submit/', submit_complaint_view, name='submit_complaint'),
    path('accounts/', include('accounts.urls')),
    path('dashboard/', include('dashboard.urls')),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)