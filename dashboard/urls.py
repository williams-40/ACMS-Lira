from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='home'),
    path('complaints/', views.all_complaints, name='all_complaints'),
    path('complaint/<int:complaint_id>/', views.complaint_detail_admin, name='complaint_detail_admin'),
    path('staff/', views.staff_management, name='staff_management'),
    path('departments/', views.department_list, name='departments'),
    path('categories/', views.category_list, name='categories'),
    path('reports/', views.reports_view, name='reports'),
path('reports/export/', views.export_reports_csv, name='export_reports'),
]