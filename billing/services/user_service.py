from typing import Tuple, Any
from django.core.exceptions import ValidationError
from assignor.models import Assignor
from drawee.models import Drawee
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
        elif user.groups.filter(name='drawee').exists():
            return UserService._handle_drawee_user(user, request_data)
        raise ValidationError("Invalid user group")

    @staticmethod
    def _handle_admin_user(request_data: dict) -> Tuple[Assignor, Drawee]:
        assignor_id = request_data.get('assignor_id')
        if not assignor_id:
            raise ValidationError('Assignor ID is required for admin users')

        assignor = Assignor.objects.get(id=assignor_id)
        drawee = Drawee.objects.get(id=request_data.get('drawee_id'))
        return assignor, drawee

    @staticmethod
    def _handle_assignor_user(user: User, request_data: dict) -> Tuple[Assignor, Drawee]:
        assignor = Assignor.objects.get(user=user)
        drawee = Drawee.objects.get(id=request_data.get('drawee_id'))
        return assignor, drawee

    @staticmethod
    def _handle_drawee_user(user: User, request_data: dict) -> Tuple[Assignor, Drawee]:
        drawee = Drawee.objects.get(user=user)
        assignor = Assignor.objects.get(id=request_data.get('assignor_id'))
        return assignor, drawee
