# Location: project/app/permissions.py
from rest_framework import permissions
from assignor.models import Assignor, PreRegisterProcedure, Procedure, ProcedureCategory
from drawee.models import Drawee, PreRegister
from rest_framework.exceptions import PermissionDenied


class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user.groups.filter(name='admin').exists() or request.user.is_superuser:
            return True

    def has_object_permission(self, request, view, obj):
        return request.user.is_superuser or request.user.groups.filter(name='admin').exists()


class IsAssignor(permissions.BasePermission):

    def has_permission(self, request, view):

        if not request.user.groups.filter(name='assignor').exists():
            return False

        if view.__class__.__name__ == 'AssignorCreateListView' and request.method in ['POST', 'DELETE']:
            return False

        if view.__class__.__name__ == 'AssignorUpdateView' and request.method in ['PUT', 'PATCH']:
            return True

        if view.__class__.__name__ in ['ProcedureCreateListView', 'ProcedureUpdateView', 'PreRegisterView', 'PreRegisterUpdateView']:

            procedure_id = view.kwargs.get('pk')

            if procedure_id:
                try:
                    procedure = Procedure.objects.get(
                        id=procedure_id,
                        assignor__user=request.user
                    )
                except Procedure.DoesNotExist:
                    raise PermissionDenied(
                        "You are not allowed to create a procedure for this assignor."
                    )

            pre_register_id = view.kwargs.get('pk')

            if pre_register_id:
                try:
                    pre_register = PreRegister.objects.get(
                        id=pre_register_id,
                        assignor__user=request.user
                    )
                except PreRegister.DoesNotExist:
                    raise PermissionDenied(
                        "You are not allowed to create a Pre Register for this assignor."
                    )

            assignor_id = request.data.get('assignor')

            if not assignor_id:
                return True

            try:
                assignor = Assignor.objects.get(
                    id=assignor_id,
                    user=request.user
                )
            except Assignor.DoesNotExist:
                raise PermissionDenied(
                    "You are not allowed to create a procedure for this assignor."
                )

        return True

    def has_object_permission(self, request, view, obj):

        if not request.user.groups.filter(name='assignor').exists():
            return False

        if isinstance(obj, ProcedureCategory):
            return request.method != 'DELETE'

        if isinstance(obj, PreRegister) and obj.assignor.user == request.user:
            return request.method != 'DELETE'

        if isinstance(obj, Procedure) and obj.assignor.user == request.user:
            return request.method != 'DELETE'

        if isinstance(obj, Assignor) and obj.user == request.user:
            return request.method != 'DELETE'

        if isinstance(obj, Drawee) and obj.assignor.user == request.user:
            return request.method != 'DELETE'


class IsDrawee(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.groups.filter(name='drawee').exists():
            return False

        return request.method in permissions.SAFE_METHODS

    def has_object_permission(self, request, view, obj):
        if not request.user.groups.filter(name='drawee').exists():
            return False

        if isinstance(obj, Drawee) and obj.user == request.user:
            return request.method in ['GET', 'PUT', 'PATCH']


class IsAdminOrAssignorOrDrawee(permissions.BasePermission):
    """
    Custom permission to allow:
    - Admins: Full access
    - Assignors: Read their data and read/edit their drawee's data
    - Drawees: Read-only access to their data
    """

    def has_permission(self, request, view):
        # Admin users have full control
        if request.user.groups.filter(name='admin').exists() or request.user.is_superuser:
            return True

        # Assignors can access their own data and manage their drawees
        if request.user.groups.filter(name='assignor').exists():
            if view.__class__.__name__ == 'AssignorCreateListView' and request.method in ['POST']:
                return False

            return request.method in permissions.SAFE_METHODS or view.__class__.__name__ in ['DraweeListCreateView', 'DraweeUpdateView']

        # Drawees have read-only access to their own data
        if request.user.groups.filter(name='drawee').exists():
            return request.method in permissions.SAFE_METHODS

        return False

    def has_object_permission(self, request, view, obj):
        if request.user.groups.filter(name='admin').exists():
            return True

        if request.user.groups.filter(name='assignor').exists():
            if isinstance(obj, Assignor) and obj.user == request.user:
                return request.method in ['GET', 'PUT', 'PATCH']

            if isinstance(obj, Drawee) and obj.assignor.user == request.user:
                return request.method in ['GET', 'PUT', 'PATCH']

        if request.user.groups.filter(name='drawee').exists():
            if isinstance(obj, Drawee) and obj.user == request.user:
                return request.method in ['GET', 'PUT', 'PATCH']

        return False
