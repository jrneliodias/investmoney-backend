# Location: project/app/tests.py
from rest_framework.test import APITestCase, APIClient
from django.contrib.auth.models import User, Group
from drawee.models import Drawee, Address, Person, Spouse, Business, Enterprise, PersonalDocument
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
        self.assignor_user_2 = User.objects.create_user(
            username='assignor2', password='password'
        )
        self.assignor_user_3 = User.objects.create_user(
            username='assignor3', password='password'
        )
        self.assignor_user_4 = User.objects.create_user(
            username='assignor4', password='password'
        )

        self.drawee_user = User.objects.create_user(
            username='drawee', password='password')

        self.drawee_user_2 = User.objects.create_user(
            username='drawee2', password='password')

        # Assign users to groups
        self.admin_user.groups.add(self.admin_group)
        self.assignor_user.groups.add(self.assignor_group)
        self.assignor_user_2.groups.add(self.assignor_group)
        self.assignor_user_3.groups.add(self.assignor_group)
        self.assignor_user_4.groups.add(self.assignor_group)
        self.drawee_user.groups.add(self.drawee_group)
        self.drawee_user_2.groups.add(self.drawee_group)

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

        self.assignor_2 = Assignor.objects.create(
            user=self.assignor_user_2,
            fantasy_name="Invest Money 2",
            social_reason="Invest Money 2",
            cnpj="17868408000182",
            address=self.address,
            phone="11987654321",
            email="u2R3M@example.com"
        )
        self.assignor_3 = Assignor.objects.create(
            user=self.assignor_user_3,
            fantasy_name="Invest Money 3",
            social_reason="Invest Money 3",
            cnpj="12345678901234",
            address=self.address,
        )
        self.assignor_4 = Assignor.objects.create(
            user=self.assignor_user_4,
            fantasy_name="Invest Money 4",
            social_reason="Invest Money 4",
            cnpj="12121212121212",
            address=self.address,
        )

        # self.drawee = Drawee.objects.create(
        #     user=self.drawee_user, assignor=self.assignor)

        self.address = Address.objects.create(
            street="Street",
            city="City",
            state="SP",
            country="BR",
            postal_code="12345678",
            number="123"
        )
        # Create a person instance
        self.person = Person.objects.create(
            full_name="John Doe",
            email="john@example.com",
            phone="5551234567",
            birth_date="1990-01-01",
            birthplace="City",
            nationality="BR",
            profession="Engineer",
            income="75000.00",
            marital_status="married",
            mother_name="Jane Doe",
            father_name="Robert Doe",
            email_confirmation_code="CODE123",
            phone_confirmation_code="CODE456",
            additional_phone="5559876543",
            address_id=self.address.id
        )

        # Create a spouse for the person
        self.spouse = Spouse.objects.create(
            user=self.person,
            name="Jane Doe",
            nationality="BR",
            birthplace="City",
        )

        # Create initial personal documents for the person
        self.document1 = PersonalDocument.objects.create(
            user=self.person,
            type_doc="CPF",
            identification_number="01409862003",
        )

        self.document2 = PersonalDocument.objects.create(
            user=self.person,
            type_doc="RG",
            identification_number="987654321",
            issuer_date="2010-06-30",
            issuer_state="SP",
            issuing_institution="SSP",

        )
        self.spouse_document = PersonalDocument.objects.create(
            spouse=self.spouse,
            type_doc="RG",
            identification_number="123456789",
        )
        self.enterprise_data = {
            "name": "My Company",
            "cnpj": "16287067000199",
            "phone": "99995559876",
            "email": "enterprise@business.com",
        }

        self.enterprise = Enterprise.objects.create(
            **self.enterprise_data
        )

        self.business = Business.objects.create(
            enterprise=self.enterprise,
            admission_date="2010-02-15",
            housing_type="Owned"
        )
        self.new_drawee_user = User.objects.create_user(
            username='new_drawee',
            password=self.document1.identification_number
        )
        self.new_drawee_user.groups.add(self.drawee_group)

        self.drawee = Drawee.objects.create(
            user=self.new_drawee_user,
            person=self.person,
            assignor=self.assignor
        )

        self.address2 = Address.objects.create(
            street="Avenue",
            city="New City",
            state="RJ",
            country="BR",
            postal_code="87654321",
            number="456"
        )

        # Create another person instance
        self.person2 = Person.objects.create(
            full_name="Alice Doe",
            email="alice.smith@example.com",
            phone="5559876543",
            birth_date="1985-05-15",
            birthplace="New City",
            nationality="BR",
            profession="Doctor",
            income="120000.00",
            marital_status="single",
            mother_name="Sarah Smith",
            father_name="David Smith",
            email_confirmation_code="CONFIRM123",
            phone_confirmation_code="CONFIRM789",
            additional_phone="5556543210",
            address_id=self.address2.id,
            business=self.business
        )

        self.person3 = Person.objects.create(
            full_name="Bob Doe",
            email="bob.smith@example.com",
            phone="5559876543",
            birth_date="1985-05-15",
            birthplace="New City",
            nationality="BR",
            profession="Doctor",
            income="120000.00",
            marital_status="single",
            mother_name="Sarah Smith",
            father_name="David Smith",
            email_confirmation_code="CONFIRM123",
            phone_confirmation_code="CONFIRM789",
            additional_phone="5556543210",
            address_id=self.address2.id,
            business=self.business
        )

        # Create a spouse for the new person
        self.spouse2 = Spouse.objects.create(
            user=self.person2,
            name="Michael Smith",
            nationality="BR",
            birthplace="New City",
        )

        # Create initial personal documents for the new person
        self.document3 = PersonalDocument.objects.create(
            user=self.person2,
            type_doc="CPF",
            identification_number="11223344556",
        )

        self.document4 = PersonalDocument.objects.create(
            user=self.person2,
            type_doc="RG",
            identification_number="876543210",
            issuer_date="2008-04-15",
            issuer_state="RJ",
            issuing_institution="SSP",
        )

        self.new_drawee_user_2 = User.objects.create_user(
            username='new_drawee_2',
            password=self.document3.identification_number
        )
        self.new_drawee_user_2.groups.add(self.drawee_group)

        self.drawee_2 = Drawee.objects.create(
            user=self.new_drawee_user_2,
            person=self.person2,
            assignor=self.assignor
        )

        # Set up API client
        self.client = APIClient()

    def authenticate(self, user):
        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    def display_assignor_permissions(self):
        permissions = self.assignor_group.permissions.all()
        if permissions.exists():
            print("Assignor Group Permissions:")
            for permission in permissions:
                print(f"- {permission.name} (codename: {permission.codename})")
        else:
            print("Assignor Group has no permissions assigned.")
