from django.urls import path
from .views.dashboard_summary_view import DashboardSummaryView

urlpatterns = [
    path('dashboard/summary/', DashboardSummaryView.as_view(), name='dashboard-summary'),
]
