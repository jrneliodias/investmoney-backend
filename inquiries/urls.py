from django.urls import path

from inquiries.views import *

urlpatterns = [
    path(
        'inquiries/big-data-corp/make-inquiry/<str:cpf>/',
        InquiriesConsultationAPIView.as_view(),
        name='inquiries-consultation'
    ),
    path(
        'inquiries/by-cpf/<str:cpf>/',
        InquiriesListByCPFAPIView.as_view(),
        name='inquiries-by-cpf'
    ),
    path(
        'inquiries/advanced-risk-analysis/predict/',
        AdvancedRiskAnalysisView.as_view(),
        name='advanced-risk-analysis'
    ),

    path(
        'inquiries/risk-analysis-data/',
        RiskAnalysisListCreateView.as_view(),
        name='risk-analysis-list-create'
    ),
    path(
        'inquiries/risk-analysis-data/<int:pk>/',
        RiskAnalysisDetailView.as_view(),
        name='risk-analysis-detail'
    ),
    path(
        'inquiries/risk-analysis-config/',
        RiskAnalysisConfigListCreateView.as_view(),
        name='risk-analysis-config-list-create'
    ),
    path(
        'inquiries/risk-analysis-config/<int:pk>/',
        RiskAnalysisConfigDetailView.as_view(),
        name='risk-analysis-config-detail'
    ),
    path(
        'inquiries/risk-analysis-data/upload/',
        ExcelAnalysisRiskUploadView.as_view(),
        name='excel-analysis-risk-upload'
    )

]
