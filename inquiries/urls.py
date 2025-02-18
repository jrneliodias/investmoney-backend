from django.urls import path

from inquiries.views.inquiries_consultation_view import InquiriesConsultationAPIView

urlpatterns = [
    path('make-inquiry/<str:cpf>/', InquiriesConsultationAPIView.as_view(), name='inquiry-consultation'),
]
