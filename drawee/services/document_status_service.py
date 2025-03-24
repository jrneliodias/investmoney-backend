from file_manager.models import S3File
from utils.enums.drawee_document_types import DraweeDocumentUploadType


class DocumentStatusService:
    """Service for fetching document upload and approval status"""
    
    def get_document_status(self, drawee_id):
        """Get document status for a drawee"""
        if not drawee_id:
            return {"is_documents_uploaded": False}
        try:
            upload_document = S3File.objects.filter(drawee=drawee_id, is_deleted=False).values('type', 'status')

            document_statuses = {}
            document_statuses.update(self._get_front_rg_status(upload_document))
            document_statuses.update(self._get_back_rg_status(upload_document))
            document_statuses.update(self._get_front_cnh_status(upload_document))
            document_statuses.update(self._get_back_cnh_status(upload_document))
            document_statuses.update(self._get_front_selfie_status(upload_document))
            document_statuses.update(self._get_document_selfie_status(upload_document))
            document_statuses.update(self._get_income_proof_status(upload_document))
            document_statuses.update(self._get_residence_proof_status(upload_document))

            return document_statuses
        except S3File.DoesNotExist:
            return self._get_empty_document_status()

    def _get_front_rg_status(self, files):
        for file in files:
            if file["type"] in DraweeDocumentUploadType.FRONT_RG_DOCUMENT.value:
                return {
                    "is_front_rg_uploaded": True,
                    "is_front_rg_approved": file["status"] == "approved"
                }
        return {
            "is_front_rg_uploaded": False,
            "is_front_rg_approved": False
        }
    
    def _get_back_rg_status(self, files):
        for file in files:
            if file["type"] in DraweeDocumentUploadType.BACK_RG_DOCUMENT.value:
                return {
                    "is_back_rg_uploaded": True,
                    "is_back_rg_approved": file["status"] == "approved"
                }
        return {
            "is_back_rg_uploaded": False,
            "is_back_rg_approved": False
        }
    
    def _get_front_cnh_status(self, files):
        for file in files:
            if file["type"] in DraweeDocumentUploadType.FRONT_CNH.value:
                return {
                    "is_front_cnh_uploaded": True,
                    "is_front_cnh_approved": file["status"] == "approved"
                }
        return {
            "is_front_cnh_uploaded": False,
            "is_front_cnh_approved": False
        }
    
    def _get_back_cnh_status(self, files):
        for file in files:
            if file["type"] in DraweeDocumentUploadType.BACK_CNH.value:
                return {
                    "is_back_cnh_uploaded": True,
                    "is_back_cnh_approved": file["status"] == "approved"
                }
        return {
            "is_back_cnh_uploaded": False,
            "is_back_cnh_approved": False
        }
    
    def _get_front_selfie_status(self, files):
        for file in files:
            if file["type"] in DraweeDocumentUploadType.FRONT_SELFIE.value:
                return {
                    "is_front_selfie_uploaded": True,
                    "is_front_selfie_approved": file["status"] == "approved"
                }
        return {
            "is_front_selfie_uploaded": False,
            "is_front_selfie_approved": False
        }
    
    def _get_document_selfie_status(self, files):
        for file in files:
            if file["type"] in DraweeDocumentUploadType.DOCUMENT_SELFIE.value:
                return {
                    "is_document_selfie_uploaded": True,
                    "is_document_selfie_approved": file["status"] == "approved"
                }
        return {
            "is_document_selfie_uploaded": False,
            "is_document_selfie_approved": False
        }
    
    def _get_income_proof_status(self, files):
        for file in files:
            if file["type"] in DraweeDocumentUploadType.INCOME_PROOF.value:
                return {
                    "is_income_proof_uploaded": True,
                    "is_income_proof_approved": file["status"] == "approved"
                }
        return {
            "is_income_proof_uploaded": False,
            "is_income_proof_approved": False
        }
    
    def _get_residence_proof_status(self, files):
        for file in files:
            if file["type"] in DraweeDocumentUploadType.RESIDENCE_PROOF.value:
                return {
                    "is_residence_proof_uploaded": True,
                    "is_residence_proof_approved": file["status"] == "approved"
                }
        return {
            "is_residence_proof_uploaded": False,
            "is_residence_proof_approved": False
        }
    
    def _get_empty_document_status(self):
        return {
            "is_front_rg_uploaded": False,
            "is_front_rg_approved": False,
            "is_back_rg_uploaded": False,
            "is_back_rg_approved": False,
            "is_front_cnh_uploaded": False,
            "is_front_cnh_approved": False,
            "is_back_cnh_uploaded": False,
            "is_back_cnh_approved": False,
            "is_front_selfie_uploaded": False,
            "is_front_selfie_approved": False,
            "is_document_selfie_uploaded": False,
            "is_document_selfie_approved": False,
            "is_income_proof_uploaded": False,
            "is_income_proof_approved": False,
            "is_residence_proof_uploaded": False,
            "is_residence_proof_approved": False
        }

