# Location: project/app/management/commands/setup_roles.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from drawee.models import Drawee
from assignor.models import Assignor


class Command(BaseCommand):
    help = 'Setup roles and permissions for Assignor, Drawee, and Admin'

    def handle(self, *args, **kwargs):
        admin_group, _ = Group.objects.get_or_create(name='admin')
        assignor_group, _ = Group.objects.get_or_create(name='assignor')
        drawee_group, _ = Group.objects.get_or_create(name='drawee')

        # Assign permissions to each group
        content_type = ContentType.objects.get_for_model(Drawee)

        # Admin permissions
        admin_permissions = Permission.objects.filter(
            content_type=content_type)
        admin_group.permissions.set(admin_permissions)

        # Assignor permissions
        assignor_permissions = Permission.objects.filter(
            content_type=content_type, codename__in=[
                'view_drawee', 'change_drawee']
        )
        assignor_group.permissions.set(assignor_permissions)

        # Drawee permissions
        drawee_permissions = Permission.objects.filter(
            content_type=content_type, codename__in=[
                'view_drawee', 'change_drawee']
        )
        drawee_group.permissions.set(drawee_permissions)

        self.stdout.write(self.style.SUCCESS(
            'Roles and permissions have been set up successfully'))
