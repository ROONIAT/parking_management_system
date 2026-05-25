from django.urls import path
from . import views

urlpatterns = [
    path("", views.log_in, name="login"),
    
    path("dashboard/owner/", views.owner_dashboard, name="owner_dashboard"),
    path("dashboard/manager/", views.manager_dashboard, name="manager_dashboard"),
    path("dashboard/operator/", views.operator_dashboard, name="operator_dashboard"),
]
