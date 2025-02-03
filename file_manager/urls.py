from django.urls import path
from .views import *


urlpatterns = [
    path('files/upload/', FileUploadView.as_view(), name='file-upload'),
    path('files/list/', FileListView.as_view(), name='file-list'),
    path('files/download/<int:id>/',
         FileDownloadView.as_view(), name='file-download'),
    path('files/<int:id>/',
         FileSoftDeleteView.as_view(), name='file-soft-delete'),
    path('files/drawee/<int:drawee_id>/download/',
         DraweeFilesDownloadView.as_view(), name='drawee-files-download'),
    path('files/<int:id>/update/', FileUpdateView.as_view(), name='file-update'),
    path('files/assignor/upload/', AssignorFileUploadView.as_view(),
         name='assignor-file-upload'),
    path('files/assignor/<str:assignor_cnpj>/download/',
         AssignorFilesDownloadView.as_view(), name='assignor-files-download'),
    path('files/assignor/<int:id>/update/',
         AssignorFileUpdateView.as_view(), name='assignor-file-update'),
    path('files/assignor/<int:id>/delete/',
         AssignorFileDeleteView.as_view(), name='assignor-file-delete'),
]
