from django.urls import path
from .views import FileUploadView, FileListView, FileDownloadView, S3FileSoftDeleteView, DraweeFilesDownloadView


urlpatterns = [
    path('files/upload/', FileUploadView.as_view(), name='file-upload'),
    path('files/list/', FileListView.as_view(), name='file-list'),
    path('files/download/<int:id>/',
         FileDownloadView.as_view(), name='file-download'),
    path('files/<int:id>/',
         S3FileSoftDeleteView.as_view(), name='file-soft-delete'),
    path('files/drawee/<int:drawee_id>/download',
         DraweeFilesDownloadView.as_view(), name='drawee-files-download'),
]
