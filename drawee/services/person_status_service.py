from drawee.models import Person, PersonalDocument


class PersonStatusService:
    """Service for fetching person status"""
    
    def get_person_status(self, user_cpf):
        """Get person status for a user based on CPF"""
        try:
            person = (
                PersonalDocument.objects
                .get(identification_number=user_cpf)
                .user
            )

            return {
                "is_personal_document_number_registered": True,
                "is_person_created": True,
                "is_phone_confirmed": person.is_phone_confirmed,
                "is_email_confirmed": person.is_email_confirmed
            }, person
        except PersonalDocument.DoesNotExist:
            return {
                "is_personal_document_number_registered": False,
                "is_person_created": False,
                "is_phone_confirmed": False,
                "is_email_confirmed": False
            }, None

        except Person.DoesNotExist:
            return {"is_personal_document_number_registered": True, "is_person_created": False}, None

