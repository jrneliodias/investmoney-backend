from django.urls import path
from . import views

urlpatterns = [
    path('drawee/', views.DraweeCreateListView.as_view(),
         name='drawee-create-list'),
    path('drawee/<int:id>/', views.DraweeUpdateView.as_view(), name='drawee-update'),
    path('constants/', views.ConstantsListView.as_view(), name='constants-list'),
    path('pre-register/', views.PreRegisterView.as_view(),
         name='pre-register-create-list'),
    path('pre-register/<int:id>/', views.PreRegisterUpdateView.as_view(),
         name='pre-register-update'),
    path("pre-register/status-summary/", views.PreRegisterStatusSummaryView.as_view(),
         name="pre-register-status-summary"),
]
