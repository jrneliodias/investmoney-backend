from django.urls import path
from . import views

urlpatterns = [
    path('assignor/', views.AssignorCreateListView.as_view(),
         name='assignor-create-list'),
    path('assignor/<int:id>/', views.AssignorUpdateView.as_view(),
         name='assignor-update'),
]
