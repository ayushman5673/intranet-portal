from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # Dashboard Home
    path('', views.home, name='home'),
    path('disclaimer/', views.disclaimer, name='disclaimer'),
    path('quicklinks/<int:pk>/', views.quicklink_detail, name='quicklink_detail'),
    
    # Notices & Circulars
    path('notices/', views.notice_list, name='notice_list'),
    path('notices/<int:pk>/', views.notice_detail, name='notice_detail'),
    
    # Resources (Forms, Policies, etc.)
    path('resources/', views.resource_list, name='resource_list'),
    path('resources/download/<int:pk>/', views.download_resource, name='download_resource'),
    path('resources/archive-item/<int:pk>/', views.archive_resource, name='archive_resource'),
    
    # Global Autocomplete Search API
    path('api/search/', views.global_search_api, name='search_api'),
    
    # Custom Logout Redirect
    path('logout/', views.logout_view, name='logout'),
]