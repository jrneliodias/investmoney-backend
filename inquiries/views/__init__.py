from .excel_upload_view import ExcelAnalysisRiskUploadView
from .risk_analysis_view import AdvancedRiskAnalysisView
from .risk_analysis_crud_view import RiskAnalysisListCreateView, RiskAnalysisDetailView
from .risk_analysis_config_view import RiskAnalysisConfigListCreateView, RiskAnalysisConfigDetailView
from .inquiries_consultation_view import InquiriesConsultationAPIView, InquiriesListByCPFAPIView

__all__ = [
    'ExcelAnalysisRiskUploadView',
    'AdvancedRiskAnalysisView',
    'RiskAnalysisListCreateView', 'RiskAnalysisDetailView', 'RiskAnalysisConfigListCreateView', 'RiskAnalysisConfigDetailView',
    'InquiriesConsultationAPIView', 'InquiriesListByCPFAPIView'
]
