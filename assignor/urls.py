from django.urls import path
from assignor.views import (
    AssignorUpdateView,
    AssignorCreateListView,
    ProcedureUpdateView,
    ProcedureCreateListView,
    ProcedureCategoryUpdateView,
    ProcedureCategorySummaryView,
    ProcedureCategoryCreateListView,
    PublicAssignorCreateView,
    AssignorUploadedDocumentStatusView
)

urlpatterns = [
    path('assignor/',
         AssignorCreateListView.as_view(),
         name='assignor-create-list'
         ),
    path('assignor/<int:id>/',
         AssignorUpdateView.as_view(),
         name='assignor-update'
         ),
    path('assignor/procedure-category/',
         ProcedureCategoryCreateListView.as_view(),
         name='procedure-category-create-list'
         ),
    path('assignor/procedure-category/<int:id>/',
         ProcedureCategoryUpdateView.as_view(),
         name='procedure-category-update'
         ),
    path('assignor/procedure/',
         ProcedureCreateListView.as_view(),
         name='procedure-create-list'
         ),
    path('assignor/procedure/<int:id>/',
         ProcedureUpdateView.as_view(),
         name='procedure-update'
         ),
    path('assignor/procedure-category/summary/',
         ProcedureCategorySummaryView.as_view(),
         name='procedure-category-summary'
         ),
    path('public/assignor/', PublicAssignorCreateView.as_view(),
         name='public-assignor-create'
         ),
    path('assignor/uploaded-documents-status/<str:cnpj>/',
         AssignorUploadedDocumentStatusView.as_view(),
         name='assignor-uploaded-documents-status')
]
