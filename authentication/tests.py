# Location: project/app/tests.py
from rest_framework.test import APITestCase, APIClient
from django.contrib.auth.models import User, Group
from drawee.models import Drawee, Address
from assignor.models import Assignor
from rest_framework_simplejwt.tokens import RefreshToken


class BaseUserSetup(APITestCase):

    def setUp(self):
        # Set up the groups
        self.admin_group = Group.objects.create(name='admin')
        self.assignor_group = Group.objects.create(name='assignor')
        self.drawee_group = Group.objects.create(name='drawee')

        # Create users
        self.admin_user = User.objects.create_user(
            username='admin', password='password')
        self.assignor_user = User.objects.create_user(
            username='assignor', password='password')
        self.drawee_user = User.objects.create_user(
            username='drawee', password='password')

        # Assign users to groups
        self.admin_user.groups.add(self.admin_group)
        self.assignor_user.groups.add(self.assignor_group)
        self.drawee_user.groups.add(self.drawee_group)

        self.address = Address.objects.create(
            street="Test Street",
            number="123",
            city="Test City",
            state="SP",
            country="Test Country",
            postal_code="12345678"
        )

        # Create corresponding Assignor and Drawee instances
        self.assignor = Assignor.objects.create(
            user=self.assignor_user,
            fantasy_name="Invest Money",
            social_reason="Invest Money",
            cnpj="15436940000448",
            address=self.address,
            phone="11987654321",
            email="u2R3M@example.com"
        )
        self.drawee = Drawee.objects.create(
            user=self.drawee_user, assignor=self.assignor)

        # Set up API client
        self.client = APIClient()

    def authenticate(self, user):
        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
