from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from unittest.mock import patch, Mock
from django.contrib.auth import get_user_model
from authentication.tests import BaseUserSetup

class DraweeRegisterStatusViewTest(BaseUserSetup):
    """Test suite for DraweeRegisterStatusView"""

    def setUp(self):
        super().setUp()
        
        # Test data
        self.user_cpf = self.document1.identification_number
        self.endpoint = reverse('drawee-register-status', args=[self.user_cpf])
        
        # Mock response for successful status retrieval
        self.mock_success_response = {
            "is_pre_register_created": True,
            "is_pre_registered": True,
            "is_personal_document_number_registered": True,
            "is_person_created": True,
            "is_phone_confirmed": True,
            "is_email_confirmed": True,
            "is_drawee_created": True,
            "drawee_status": "active",
            "is_all_documents_approved": True,
            "is_front_rg_uploaded": True,
            "is_front_rg_approved": True,
            "is_back_rg_uploaded": True,
            "is_back_rg_approved": True,
            "is_front_cnh_uploaded": False,
            "is_front_cnh_approved": False,
            "is_back_cnh_uploaded": False,
            "is_back_cnh_approved": False,
            "is_front_selfie_uploaded": True,
            "is_front_selfie_approved": True,
            "is_document_selfie_uploaded": True,
            "is_document_selfie_approved": True,
            "is_income_proof_uploaded": True,
            "is_income_proof_approved": True,
            "is_residence_proof_uploaded": True,
            "is_residence_proof_approved": True
        }

    @patch('drawee.views.drawee_register_status_view.DraweeRegisterStatusService')
    def test_get_register_status_success(self, MockService):
        """Test successful retrieval of registration status"""
        # Setup the mock
        mock_service_instance = MockService.return_value
        mock_service_instance.get_registration_status.return_value = self.mock_success_response

        self.authenticate(self.drawee_user)
        
        # Make the request
        response = self.client.get(self.endpoint)
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_service_instance.get_registration_status.assert_called_once_with(self.user_cpf)
        self.assertEqual(response.data, self.mock_success_response)

    @patch('drawee.views.drawee_register_status_view.DraweeRegisterStatusService')
    def test_get_register_status_service_exception(self, MockService):
        """Test handling of service exceptions"""
        # Setup the mock to raise an exception
        self.authenticate(self.drawee_user)
        mock_service_instance = MockService.return_value
        mock_service_instance.get_registration_status.side_effect = Exception("Service error")
        
        # Make the request
        response = self.client.get(self.endpoint)
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(response.data, {"detail": "Service error"})

    def test_get_register_status_unauthenticated(self):
        """Test that unauthenticated requests are rejected"""
        # Clear authentication
        self.client.force_authenticate(user=None)
        
        # Make the request
        response = self.client.get(self.endpoint)
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class DraweeRegisterStatusServiceTest(TestCase):
    """Test suite for DraweeRegisterStatusService"""

    @patch('drawee.services.drawee_register_status_service.PreRegisterStatusService')
    @patch('drawee.services.drawee_register_status_service.PersonStatusService')
    @patch('drawee.services.drawee_register_status_service.DraweeStatusService')
    @patch('drawee.services.drawee_register_status_service.DocumentStatusService')
    def test_get_registration_status_integration(
        self, 
        MockDocumentService, 
        MockDraweeService, 
        MockPersonService, 
        MockPreRegisterService
    ):
        """Test the integration of all services in DraweeRegisterStatusService"""
        from drawee.services.drawee_register_status_service import DraweeRegisterStatusService
        
        # Set up our mocks
        mock_pre_register = MockPreRegisterService.return_value
        mock_pre_register.get_pre_register_status.return_value = {
            "is_pre_register_created": True,
            "is_pre_registered": True
        }
        
        mock_person = MockPersonService.return_value
        mock_person.get_person_status.return_value = (
            {
                "is_personal_document_number_registered": True,
                "is_person_created": True,
                "is_phone_confirmed": True,
                "is_email_confirmed": True
            },
            "mock_person_object"  # Mock person object
        )
        
        mock_drawee = MockDraweeService.return_value
        mock_drawee.get_drawee_status.return_value = (
            {
                "is_drawee_created": True,
                "drawee_status": "active"
            },
            "mock_drawee_object"  # Mock drawee object
        )
        
        mock_document = MockDocumentService.return_value
        mock_document.get_document_status.return_value = {
            "is_front_rg_uploaded": True,
            "is_front_rg_approved": True,
            "is_back_rg_uploaded": True,
            "is_back_rg_approved": True
        }
        
        # Instantiate our service
        service = DraweeRegisterStatusService(
            pre_register_service=mock_pre_register,
            person_service=mock_person,
            drawee_service=mock_drawee,
            document_service=mock_document
        )
        
        # Call the method under test
        result = service.get_registration_status("12345678900")
        
        # Verify all dependencies were called correctly
        mock_pre_register.get_pre_register_status.assert_called_once_with("12345678900")
        mock_person.get_person_status.assert_called_once_with("12345678900")
        mock_drawee.get_drawee_status.assert_called_once_with("mock_person_object")
        mock_document.get_document_status.assert_called_once_with("mock_drawee_object")
        
        # Verify the result contains all expected data
        expected_keys = [
            "is_pre_register_created", "is_pre_registered",
            "is_personal_document_number_registered", "is_person_created",
            "is_phone_confirmed", "is_email_confirmed",
            "is_drawee_created", "drawee_status",
            "is_all_documents_approved",
            "is_front_rg_uploaded", "is_front_rg_approved",
            "is_back_rg_uploaded", "is_back_rg_approved"
        ]
        
        for key in expected_keys:
            self.assertIn(key, result)
            
        # Verify the all_documents_approved calculation
        self.assertTrue(result["is_all_documents_approved"])

    def test_check_all_documents_approved(self):
        """Test the _check_all_documents_approved method"""
        from drawee.services.drawee_register_status_service import DraweeRegisterStatusService
        
        service = DraweeRegisterStatusService()
        
        # Test case 1: All documents approved
        document_status = {
            "is_front_rg_uploaded": True,
            "is_front_rg_approved": True,
            "is_back_rg_uploaded": True,
            "is_back_rg_approved": True
        }
        self.assertTrue(service._check_all_documents_approved(document_status))
        
        # Test case 2: Some documents not approved
        document_status = {
            "is_front_rg_uploaded": True,
            "is_front_rg_approved": True,
            "is_back_rg_uploaded": True,
            "is_back_rg_approved": False
        }
        self.assertFalse(service._check_all_documents_approved(document_status))
        
        # Test case 3: Empty document status
        document_status = {}
        self.assertFalse(service._check_all_documents_approved(document_status))


class DocumentStatusServiceTest(TestCase):
    """Test suite for DocumentStatusService"""
    
    @patch('drawee.services.document_status_service.S3File.objects.filter')
    def test_get_document_status_with_files(self, mock_filter):
        """Test document status retrieval with files"""
        from drawee.services.document_status_service import DocumentStatusService
        
        # Mock the query result
        mock_files = [
            {"type": "front_rg_document", "status": "approved"},
            {"type": "back_rg_document", "status": "pending"},
            {"type": "front_selfie", "status": "approved"}
        ]
        mock_filter.return_value.values.return_value = mock_files
        
        service = DocumentStatusService()
        result = service.get_document_status("mock_drawee_id")
        
        # Verify the filter was called
        mock_filter.assert_called_once_with(drawee="mock_drawee_id", is_deleted=False)
        
        # Verify expected results
        self.assertTrue(result["is_front_rg_uploaded"])
        self.assertTrue(result["is_front_rg_approved"])
        self.assertTrue(result["is_back_rg_uploaded"])
        self.assertFalse(result["is_back_rg_approved"])
        self.assertTrue(result["is_front_selfie_uploaded"])
        self.assertTrue(result["is_front_selfie_approved"])
        self.assertFalse(result["is_front_cnh_uploaded"])
        
    def test_get_document_status_no_drawee(self):
        """Test document status when no drawee is provided"""
        from drawee.services.document_status_service import DocumentStatusService
        
        service = DocumentStatusService()
        result = service.get_document_status(None)
        
        self.assertEqual(result, {"is_documents_uploaded": False})
        
    @patch('drawee.services.document_status_service.S3File.objects.filter')
    def test_empty_document_status(self, mock_filter):
        """Test the empty document status result"""
        from drawee.services.document_status_service import DocumentStatusService
        
        # Mock empty query result
        mock_filter.return_value.values.return_value = []
        
        service = DocumentStatusService()
        result = service.get_document_status("mock_drawee_id")
        
        # Verify all fields are False
        for key, value in result.items():
            self.assertFalse(value)