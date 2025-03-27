from django.core.exceptions import ObjectDoesNotExist
from drawee.models import Person, Drawee, PreRegister, PersonalDocument
from drawee.services.pre_register_status_service import PreRegisterStatusService
from drawee.services.person_status_service import PersonStatusService
from drawee.services.drawee_status_service import DraweeStatusService
from drawee.services.document_status_service import DocumentStatusService
  

class DraweeRegisterStatusService:
    """Main service to gather all registration status information"""
    
    def __init__(
        self, 
        pre_register_service=None, 
        person_service=None, 
        drawee_service=None, 
        document_service=None
    ):
        self.pre_register_service = pre_register_service or PreRegisterStatusService()
        self.person_service = person_service or PersonStatusService()
        self.drawee_service = drawee_service or DraweeStatusService()
        self.document_service = document_service or DocumentStatusService()
    
    def get_registration_status(self, user_cpf):
        """Get the comprehensive registration status for a user"""
        pre_register_status = self.pre_register_service.get_pre_register_status(user_cpf)
        person_status, person = self.person_service.get_person_status(user_cpf)
        drawee_status, drawee = self.drawee_service.get_drawee_status(person)
        document_status = self.document_service.get_document_status(drawee)
        
        # Calculate if all documents are approved
        is_all_documents_approved = self._check_all_documents_approved(document_status)
        
        response_data = {
            **pre_register_status,
            **person_status,
            **drawee_status,
            "is_all_documents_approved": is_all_documents_approved,
            **document_status
        }
        
        return response_data
    
    def _check_all_documents_approved(self, document_status):
        """Check if all uploaded documents are approved"""
        # Filter for approval fields (those ending with '_approved') 
        approved_statuses = [
            value for key, value in document_status.items()
            if key.endswith('_approved')
        ]
        
        # All approval fields must be True for the overall status to be True
        return all(approved_statuses) if approved_statuses else False