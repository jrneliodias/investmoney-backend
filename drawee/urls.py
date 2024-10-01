from django.urls import path
from . import views

urlpatterns = [
    path('drawee/', views.DraweeCreateListView.as_view(),
         name='drawee-create-list'),
    path('drawee/<int:id>/', views.DraweeUpdateView.as_view(), name='drawee-update'),
    path('constants/', views.ConstantsListView.as_view(), name='constants-list'),
]
