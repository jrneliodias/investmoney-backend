from django.urls import path
from assignor.views.assignor_views import AssignorCreateListView, AssignorUpdateView
from assignor.views.procedure_category_views import ProcedureCategoryCreateListView, ProcedureCategoryUpdateView
from assignor.views.procedures_views import ProcedureUpdateView, ProcedureCreateListView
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

]
