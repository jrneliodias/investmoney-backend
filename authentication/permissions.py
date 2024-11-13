# Location: project/app/permissions.py
from rest_framework import permissions
from assignor.models import Assignor
from drawee.models import Drawee


class IsAdminOrAssignorOrDrawee(permissions.BasePermission):
    """
    Custom permission to allow:
    - Admins: Full access
    - Assignors: Read their data and read/edit their drawee's data
    - Drawees: Read-only access to their data
    """

    def has_object_permission(self, request, view, obj):
        # Admin users have full control
        if request.user.groups.filter(name='admin').exists():
            return True

        # Assignors can access their own data and manage their drawees
        if request.user.groups.filter(name='assignor').exists():
            if isinstance(obj, Assignor) and obj.user == request.user:
                return request.method in permissions.SAFE_METHODS
            if isinstance(obj, Drawee) and obj.assignor.user == request.user:
                return request.method in ['GET', 'PUT', 'PATCH']

        # Drawees have read-only access to their own data
        if request.user.groups.filter(name='drawee').exists():
            if isinstance(obj, Drawee) and obj.user == request.user:
                return request.method in permissions.SAFE_METHODS

        return False
