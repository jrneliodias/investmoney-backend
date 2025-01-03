from django.urls import path
from drawee.views.drawee_view import DraweeUpdateView, DraweeCreateListView
from drawee.views.pre_register_view import PreRegisterStatusSummaryView, PreRegisterUpdateView, PreRegisterView
from drawee.views.constants_view import ConstantsListView
from drawee.views.drawee_person_view import PersonCreateListView, PersonUpdateView, PersonByIdentificationNumberView
from drawee.views.verification_code_view import VerifyPhoneCodeView
from drawee.views.drawee_register_status_view import DraweeRegisterStatusView
from drawee.views.drawee_enterprise_view import DraweeEnterpriseView

urlpatterns = [
    path(
        'drawee/',
        DraweeCreateListView.as_view(),
        name='drawee-create-list'
    ),
    path(
        'drawee/<int:id>/',
        DraweeUpdateView.as_view(),
        name='drawee-update'
    ),
    path(
        'drawee/person/',
        PersonCreateListView.as_view(),
        name='drawee-person-create-list'
    ),
    path(
        'drawee/person/<int:id>/',
        PersonUpdateView.as_view(),
        name='drawee-person-update'
    ),
    path(
        'drawee/person/cpf/<str:identification_number>/',
        PersonByIdentificationNumberView.as_view(),
        name='person-by-identification-number'
    ),
    path(
        'messages/sms/verify-phone-code/',
        VerifyPhoneCodeView.as_view(),
        name='drawee-verify-phone-code'
    ),
    path(
        'constants/',
        ConstantsListView.as_view(),
        name='constants-list'
    ),
    path(
        'pre-register/',
        PreRegisterView.as_view(),
        name='pre-register-create-list'
    ),
    path(
        'pre-register/<int:id>/',
        PreRegisterUpdateView.as_view(),
        name='pre-register-update'
    ),
    path(
        "pre-register/status-summary/",
        PreRegisterStatusSummaryView.as_view(),
        name="pre-register-status-summary"
    ),
    path(
        "drawee/register-status/<str:user_cpf>/",
        DraweeRegisterStatusView.as_view(),
        name="drawee-register-status"
    ),
    path(
        "drawee/enterprises/",
        DraweeEnterpriseView.as_view(),
        name="drawee-enterprise"
    ),


]
