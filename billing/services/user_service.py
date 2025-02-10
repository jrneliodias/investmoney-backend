from typing import Tuple, Any
from django.core.exceptions import ValidationError
from assignor.models import Assignor
from drawee.models import Drawee
from contracts.models import DraweeContract
from django.contrib.auth.models import User


class UserService:
    """Service responsible for user-related operations"""

    @staticmethod
    def get_assignor_and_drawee(user: User, request_data: dict) -> Tuple[Any, Any]:
        """Get assignor and drawee based on user group"""
        if user.groups.filter(name='admin').exists() or user.is_superuser:
            return UserService._handle_admin_user(request_data)
        elif user.groups.filter(name='assignor').exists():
            return UserService._handle_assignor_user(user, request_data)
        raise ValidationError("Invalid user group")

    @staticmethod
    def _handle_admin_user(request_data: dict) -> Tuple[Assignor, Drawee, DraweeContract]:
        assignor_id, drawee_id, contract_id = UserService._validate_request_data(
            request_data)

        assignor = Assignor.objects.get(id=assignor_id)
        drawee = Drawee.objects.get(id=drawee_id)
        contract = DraweeContract.objects.get(id=contract_id)
        return assignor, drawee, contract

    @staticmethod
    def _handle_assignor_user(user: User, request_data: dict) -> Tuple[Assignor, Drawee]:
        assignor = Assignor.objects.get(user=user)
        drawee = Drawee.objects.get(id=request_data.get('drawee_id'))
        return assignor, drawee

    @staticmethod
    def _validate_request_data(request_data: dict) -> None:

        assignor_id = request_data.pop('assignor_id', None)
        drawee_id = request_data.pop('drawee_id', None)
        contract_id = request_data.pop('contract_id', None)

        if not assignor_id:
            raise ValidationError('Assignor ID is required')
        if not drawee_id:
            raise ValidationError('Drawee ID is required')
        if not contract_id:
            raise ValidationError('Contract ID is required')
        return assignor_id, drawee_id, contract_id
