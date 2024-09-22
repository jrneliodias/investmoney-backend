from django.urls import path
from . import views

urlpatterns = [
   path('drawee/', views.DraweeCreateListView.as_view(), name='drawee-create-list'),
]
