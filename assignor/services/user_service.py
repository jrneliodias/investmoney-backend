from django.contrib.auth.models import User, Group
from rest_framework import status
from rest_framework.exceptions import ValidationError


class UserService:
    @staticmethod
    def get_or_create_user(data: dict) -> User:
        """Get existing user or create a new one based on provided data."""
        if user_id := data.get('user'):
            return UserService._get_existing_user(user_id)
        return UserService._create_new_user(data)

    @staticmethod
    def _get_existing_user(user_id: int) -> User:
        """Retrieve and validate existing user."""
        try:
            user = User.objects.get(id=user_id)
            if hasattr(user, 'assignor_profile'):
                raise ValidationError(
                    {"detail": "This user already has an assignor profile."},
                    code=status.HTTP_400_BAD_REQUEST
                )
            return user
        except User.DoesNotExist:
            raise ValidationError(
                {"detail": "User not found."},
                code=status.HTTP_404_NOT_FOUND
            )

    @staticmethod
    def _create_new_user(data: dict) -> User:
        """Create new user with assignor group."""
        required_fields = ['username', 'password', 'email']
        if not all(data.get(field) for field in required_fields):
            raise ValidationError(
                {"detail": "Username, password and email are required to create a new user."},
                code=status.HTTP_400_BAD_REQUEST
            )

        user = User.objects.create_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            first_name=data.get('fantasy_name', '')
        )

        assignor_group = Group.objects.get(name='assignor')
        user.groups.add(assignor_group)

        return user
