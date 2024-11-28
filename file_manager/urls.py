from django.urls import path
from .views import FileUploadView, FileListView, FileDownloadView


urlpatterns = [
    path('files/upload/', FileUploadView.as_view(), name='file-upload'),
    path('files/list/', FileListView.as_view(), name='file-list'),
    path('files/download/<int:pk>/',
         FileDownloadView.as_view(), name='file-download'),
]
