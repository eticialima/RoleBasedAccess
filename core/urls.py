from django.urls import path

from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('roles/', views.role_list, name='role_list'),
    path('roles/create/', views.role_create, name='role_create'),
    path('roles/edit/<int:role_id>/', views.role_edit, name='role_edit'),
    path('users/', views.user_role_list, name='user_role_list'),
    path('users/<int:user_id>/edit/', views.user_role_edit, name='user_role_edit'),
    path('modules/', views.module_list, name='module_list'),
    path('modules/create/', views.module_create, name='module_create'),
    path('modules/edit/<int:module_id>/', views.module_edit, name='module_edit'),
    path('permissions/', views.permission_list, name='permission_list'),
    path('permissions/create/', views.permission_create, name='permission_create'),
    path('permissions/edit/<int:permission_id>/', views.permission_edit, name='permission_edit'),
]
