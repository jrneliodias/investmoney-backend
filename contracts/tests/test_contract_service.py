import pytest
from django.test import TestCase
from unittest.mock import patch, MagicMock

from drawee.models import PersonalDocument, Person, Drawee, Address
from assignor.models import Assignor
from contracts.models import DraweeContract
from contracts.services.contract_service import ContractService
from django.contrib.auth.models import User


class TestContractService(TestCase):
    def setUp(self):
        # Setup the service
        self.contract_service = ContractService()

    @patch('drawee.models.PersonalDocument.objects.get')
    @patch('contracts.models.DraweeContract.objects.get')
    def test_get_contract_by_cpf_success(self, mock_contract_get, mock_document_get):
        """Test successful retrieval of a contract by CPF"""
        # Mock the document
        mock_person = MagicMock()
        mock_drawee = MagicMock()
        mock_contract = MagicMock()

        # Setup the chain of relationships
        mock_document = MagicMock()
        mock_document.user = mock_person
        mock_person.drawee = mock_drawee

        # Set up return values for the mocks
        mock_document_get.return_value = mock_document
        mock_contract_get.return_value = mock_contract

        # Call the method
        result = self.contract_service.get_contract_by_cpf('12345678900')

        # Assertions
        mock_document_get.assert_called_once_with(
            type_doc=PersonalDocument.CPF,
            identification_number='12345678900'
        )
        mock_contract_get.assert_called_once_with(drawee=mock_drawee)
        self.assertEqual(result, mock_contract)

    @patch('drawee.models.PersonalDocument.objects.get')
    def test_get_contract_by_cpf_no_document(self, mock_document_get):
        """Test handling when the CPF doesn't exist"""
        # Setup mock to raise exception
        mock_document_get.side_effect = PersonalDocument.DoesNotExist

        # Call the method and check for expected exception
        with self.assertRaises(ValueError) as context:
            self.contract_service.get_contract_by_cpf('99999999999')

        self.assertEqual(str(context.exception), "CPF não encontrado")
        mock_document_get.assert_called_once_with(
            type_doc=PersonalDocument.CPF,
            identification_number='99999999999'
        )

    @patch('drawee.models.PersonalDocument.objects.get')
    @patch('contracts.models.DraweeContract.objects.get')
    def test_get_contract_by_cpf_no_contract(self, mock_contract_get, mock_document_get):
        """Test handling when the drawee has no contract"""
        # Mock the document chain
        mock_person = MagicMock()
        mock_drawee = MagicMock()

        mock_document = MagicMock()
        mock_document.user = mock_person
        mock_person.drawee = mock_drawee

        # Set up document return value
        mock_document_get.return_value = mock_document
        # But raise exception for contract
        mock_contract_get.side_effect = DraweeContract.DoesNotExist

        # Call the method and check for expected exception
        with self.assertRaises(ValueError) as context:
            self.contract_service.get_contract_by_cpf('12345678900')

        self.assertEqual(str(context.exception), "Contrato não encontrado")
        mock_contract_get.assert_called_once_with(drawee=mock_drawee)

    @pytest.mark.django_db
    def test_get_contract_by_cpf_integration(self):
        """
        Integration test with actual database objects
        Note: Requires pytest-django and @pytest.mark.django_db
        """
        # Create test objects
        address = Address.objects.create(
            street="Test Street",
            number="123",
            city="Test City",
            state="SP",
            country="BR",
            postal_code="12345-678"
        )

        person = Person.objects.create(
            full_name="Test Person",
            birth_date="1990-01-01",
            birthplace="Test City",
            nationality="BR",
            profession="Developer",
            income=5000.00,
            marital_status="single",
            mother_name="Test Mother",
            phone="1234567890",
            email="test@example.com",
            address=address
        )

        document = PersonalDocument.objects.create(
            type_doc=PersonalDocument.CPF,
            identification_number="12345678900",
            user=person
        )

        # Create user for drawee
        user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpassword"
        )

        # Create assignor
        assignor = Assignor.objects.create(
            name="Test Assignor",
            # Add other required fields
        )

        # Create drawee
        drawee = Drawee.objects.create(
            user=user,
            person=person,
            assignor=assignor,
            status="accepted"
        )

        # Create contract
        contract = DraweeContract.objects.create(
            drawee=drawee,
            operation_code=12345
        )

        # Test the service method
        result = self.contract_service.get_contract_by_cpf("12345678900")

        # Assertions
        self.assertIsNotNone(result)
        self.assertEqual(result.id, contract.id)
        self.assertEqual(result.drawee.id, drawee.id)
