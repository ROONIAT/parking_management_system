from django.urls import path
from . import views

urlpatterns = [
    path("", views.log_in, name="login"),
    
    path("dashboard/owner/", views.owner_dashboard, name="owner_dashboard"),
    path("manager/dashboard/", views.manager_dashboard, name="manager_dashboard"),
    path("manager/tariff/edit", views.edit_tariff, name="edit_tariff"),
    
    path('operator/dashboard/', views.operator_dashboard, name='operator_dashboard'),

    path('operator/exit/', views.operator_exit_search, name='operator_exit_search'),
    path('operator/exit/checkout/<int:record_id>/', views.operator_exit_checkout, name='operator_exit_checkout'),
    
#    path('operator/entry/', views.register_entry, name='register_entry'),
#    path('operator/vehicle/add/', views.register_vehicle, name='register_vehicle'),
#    path('operator/spots/', views.manage_spots, name='manage_spots'),

    
]


