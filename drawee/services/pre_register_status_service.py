from drawee.models import PreRegister


class PreRegisterStatusService:
    """Service for fetching pre-registration status"""
    
    def get_pre_register_status(self, user_cpf):
        """Get pre-registration status for a user based on CPF"""
        try:
            pre_register = PreRegister.objects.get(cpf=user_cpf)
            return {
                "is_pre_register_created": True,
                "is_pre_registered": pre_register.status == 'registered'
            }
        except PreRegister.DoesNotExist:
            return {"is_pre_register_created": False, "is_pre_registered": False}
