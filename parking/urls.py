from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.log_in, name="login"),
    path("logout/", views.logout_view, name="logout"),

     path('contact-admin/', views.contact_admin, name='contact_admin'),

    path("manager/dashboard/", views.manager_dashboard, name="manager_dashboard"),
    path("manager/tariff-edit", views.edit_tariff, name="edit_tariff"),
    path("manager/tariff-history", views.tariff_history, name="tariff_history"),
    path('manager/shifts/', views.manage_shifts, name='shifts'),
    path('manager/shifts/<int:shift_id>/cancel/', views.cancel_shift, name='cancel_shift'),
    path('shifts/copy-day/', views.copy_shift_day, name='copy_shift_day'),

    path('operator/dashboard/', views.operator_dashboard, name='operator_dashboard'),
    path('operator/vehicle-entry/', views.vehicle_entry, name='vehicle_entry'),
    path("operator/spots/", views.operator_spots, name="operator_spots"),

    path('api/spots/', views.api_get_spots, name='api_get_spots'),
    path('api/spots/toggle/<int:spot_id>/', views.api_toggle_spot, name='api_toggle_spot'),
    path('api/spots/add/', views.add_spot_api, name='add_spot_api'),


    path('operator/exit/', views.operator_exit_search, name='operator_exit_search'),
    path('operator/exit-checkout/<int:record_id>/', views.operator_exit_checkout, name='operator_exit_checkout'),
    path("operator/traffic-history/", views.operator_traffic_history, name="operator-traffic-history"),
    path('api/spots/delete/<int:spot_id>/', views.delete_spot_api, name='delete_spot_api'),


    path("owner/dashboard/", views.owner_dashboard, name="owner_dashboard"),
    path("owner/traffic/vehicle", views.vehicle_traffic_report, name="vehicle_traffic_report"),
    path("owner/traffic/time", views.time_traffic_report, name="time_traffic_report"),
    path("owner/report/revenue", views.revenue_report, name="revenue_report" ),
    path("owner/report/operator", views.operator_report, name="operator_report" ),
    path("owner/report/ocuppancy", views.occupancy_report, name="occupancy_report" ),
    path("owner/report/entry-exit", views.entry_exit_report, name="entry_exit_report" ),  
]


