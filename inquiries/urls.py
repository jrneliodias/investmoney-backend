from django.urls import path

from inquiries.views.inquiries_consultation_view import InquiriesConsultationAPIView, InquiriesListByCPFAPIView

urlpatterns = [
    path('make-inquiry/<str:cpf>/', InquiriesConsultationAPIView.as_view(), name='inquiry-consultation'),
    path('inquiries/by-cpf/<str:cpf>/', InquiriesListByCPFAPIView.as_view(), name='inquiries-by-cpf'),
]
