from django.urls import path

from inquiries.views.inquiries_consultation_view import InquiriesConsultationAPIView

urlpatterns = [
    path('make-inquirie/<str:cpf>/', InquiriesConsultationAPIView.as_view(), name='inquire-consultation'),
]
