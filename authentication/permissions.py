# Location: project/app/permissions.py
from rest_framework import permissions
from assignor.models import Assignor, PreRegisterProcedure, Procedure, ProcedureCategory
from contracts.models.drawee_contract import DraweeContract
from drawee.models import Drawee, PreRegister, Person
from rest_framework.exceptions import PermissionDenied
from file_manager.models import S3File
from contracts.models import DraweeSimulation
from contracts.models import DraweeSelfieContract


class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user.groups.filter(name='admin').exists() or request.user.is_superuser:
            return True

    def has_object_permission(self, request, view, obj):
        return request.user.is_superuser or request.user.groups.filter(name='admin').exists()


class IsAssignor(permissions.BasePermission):

    def check_assignor_access(self, request, assignor_id):
        if not assignor_id:
            return True

        try:
            Assignor.objects.get(
                id=assignor_id,
                user=request.user
            )
        except Assignor.DoesNotExist:
            raise PermissionDenied(
                "You are not allowed to access this assignor's data."
            )

    def check_related_object_access(self, request, model, object_id, assignor_user_field='assignor__user'):
        if not object_id:
            return True
        try:
            model.objects.get(
                id=object_id,
                **{assignor_user_field: request.user}
            )
        except model.DoesNotExist:
            raise PermissionDenied(
                f"You are not allowed to access this {model.__name__}'s data."
            )

    def has_permission(self, request, view):
        viewName = view.__class__.__name__

        if not request.user.is_authenticated or not request.user:
            print("User is not authenticated")
            return False

        if not request.user.groups.filter(name='assignor').exists():
            return False

        if viewName == 'AssignorCreateListView' and request.method in ['POST', 'DELETE']:
            return False

        if viewName == 'AssignorUpdateView' and request.method in ['PUT', 'PATCH']:
            return True

        if viewName in [
            'ProcedureCreateListView',
            'ProcedureUpdateView',
        ]:

            object_id = view.kwargs.get('id')

            self.check_related_object_access(request, Procedure, object_id)

            assignor_id = request.data.get('assignor')

            self.check_assignor_access(request, assignor_id)

        if viewName in [
            'PreRegisterView',
            'PreRegisterUpdateView',
        ]:

            object_id = view.kwargs.get('id')

            self.check_related_object_access(request, PreRegister, object_id)

            assignor_id = request.data.get('assignor')

            self.check_assignor_access(request, assignor_id)

        if viewName in [
            'PersonCreateListView',
            'PersonUpdateView',
        ]:

            object_id = view.kwargs.get('id')

            self.check_related_object_access(
                request,
                Person,
                object_id,
                assignor_user_field='drawee__assignor__user'
            )

            assignor_id = request.data.get('assignor')

            self.check_assignor_access(request, assignor_id)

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

        if isinstance(obj, Person) and obj.drawee.assignor.user == request.user:
            return request.method != 'DELETE'

        if isinstance(obj, DraweeContract) and obj.assignor.user == request.user:
            return request.method != 'DELETE'

        if isinstance(obj, DraweeSelfieContract) and obj.assignor.user == request.user:
            return request.method != 'DELETE'


class IsDrawee(permissions.BasePermission):

    def is_drawee_user(self, user):
        """
        Check if the user is in the 'drawee' group.
        """
        return user.groups.filter(name='drawee').exists()

    def check_related_object_access(self, request, model, object_id, drawee_user_field='drawee__user'):
        if not object_id:
            return True

        try:
            result = model.objects.get(
                id=object_id,
                **{drawee_user_field: request.user}
            )
        except model.DoesNotExist:
            raise PermissionDenied(
                "You are not allowed to access this drawee's data."
            )

    def has_permission(self, request, view):
        if not request.user.is_authenticated or not request.user:
            return False

        if not request.user.groups.filter(name='drawee').exists():
            return False

        viewName = view.__class__.__name__

        if viewName in ['PersonCreateListView', 'PersonUpdateView'] and request.method not in ['DELETE']:
            object_id = view.kwargs.get('id')

            self.check_related_object_access(
                request, Person, object_id)

            return True

        if viewName in ['DraweeCreateListView', 'DraweeUpdateView'] and request.method not in ['DELETE']:
            return True

        if viewName in [
            'FileUploadView',
            'FileListView',
            'FileDownloadView',
            'DraweeFilesDownloadView',
            'ResendSmsVerificationCodeMessageView',
            'DraweeSimulationView',
            'DraweeSimulationDetailView',
            'DraweeSimulationInstallmentView'
        ]:
            return True

        if viewName in ['DraweeSimulationInstallmentView', 'DraweeSimulationDetailView', 'DraweeSimulationView'] and request.method not in ['DELETE']:
            return True

        if viewName in ['DraweeContractListCreateView',
                        'DraweeContractRetrieveByDraweeIdView',
                        'DraweeContractRetrieveByContractIdView',
                        'DraweeContractUpdateView'] and request.method not in ['DELETE']:
            return True

        if viewName in ['DraweeSelfieContractUploadView', 'DraweeSelfieContractListView', 'DraweeSelfieContractUpdateView'] and request.method not in ['DELETE']:
            return True
        
        if viewName in ['CalculateDistanceView'] and request.method not in ['DELETE']:
            return True

        return request.method in permissions.SAFE_METHODS

    def has_object_permission(self, request, view, obj):
        if not request.user.groups.filter(name='drawee').exists():
            return False

        if isinstance(obj, Drawee) and obj.user == request.user:
            return request.method in ['GET', 'PUT', 'PATCH']

        if isinstance(obj, Person) and obj.drawee.user == request.user:
            return request.method in ['GET', 'PUT', 'PATCH']

        if isinstance(obj, PreRegister) and obj.cpf == request.user.username:
            return request.method in ['GET', 'PUT', 'PATCH']

        if isinstance(obj, S3File) and obj.user == request.user:
            return request.method not in ['GET']

        if isinstance(obj, DraweeSimulation):
            try:
                # Get the user's drawee
                user_drawee = Drawee.objects.get(user=request.user)
                # Check if the simulation's drawee matches the user's drawee
                if obj.drawee.id == user_drawee.id:
                    return request.method in ['GET', 'PUT', 'PATCH']
                return False
            except Drawee.DoesNotExist:
                return False

        if isinstance(obj, DraweeContract):
            try:
                if obj.drawee.user == request.user:
                    return request.method in ['GET']
                return False
            except Drawee.DoesNotExist:
                return False


class IsAdminOrAssignorOrDrawee(permissions.BasePermission):

    """
    Custom permission to allow:
    - Admins: Full access
    - Assignors: Read their data and read/edit their drawee's data
    - Drawees: Read-only access to their data
    """

    def has_permission(self, request, view):
        # Admin users have full control
        if not self.is_drawee_user(request.user):
            return False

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
        if not self.is_drawee_user(request.user):
            return False

        if request.user.groups.filter(name='assignor').exists():
            if isinstance(obj, Assignor) and obj.user == request.user:
                return request.method in ['GET', 'PUT', 'PATCH']

            if isinstance(obj, Drawee) and obj.assignor.user == request.user:
                return request.method in ['GET', 'PUT', 'PATCH']

        if request.user.groups.filter(name='drawee').exists():
            if isinstance(obj, Drawee) and obj.user == request.user:
                return request.method in ['GET', 'PUT', 'PATCH']

        return False
