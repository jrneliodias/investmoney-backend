from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from drawee.models import Drawee, Address, Person, Spouse, Business, Enterprise, PersonalDocument
from assignor.models import Assignor, ProcedureCategory, Procedure


class Command(BaseCommand):
    help = 'Seeds the database with initial data for development and testing'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')
        
        # Create groups if they don't exist
        admin_group, _ = Group.objects.get_or_create(name='admin')
        assignor_group, _ = Group.objects.get_or_create(name='assignor')
        drawee_group, _ = Group.objects.get_or_create(name='drawee')
        
        self.stdout.write(self.style.SUCCESS('Groups created successfully'))
        
        # Create users
        admin_user, admin_created = User.objects.get_or_create(
            username='admin',
            defaults={'password': 'password'}
        )
        
        if admin_created:
            admin_user.set_password('password')
            admin_user.save()
            admin_user.groups.add(admin_group)
        
        assignor_user, assignor_created = User.objects.get_or_create(
            username='assignor',
            defaults={'password': 'password'}
        )
        
        if assignor_created:
            assignor_user.set_password('password')
            assignor_user.save()
            assignor_user.groups.add(assignor_group)
        
        assignor_user_2, assignor_2_created = User.objects.get_or_create(
            username='assignor2',
            defaults={'password': 'password'}
        )
        
        if assignor_2_created:
            assignor_user_2.set_password('password')
            assignor_user_2.save()
            assignor_user_2.groups.add(assignor_group)
        
        assignor_user_3, assignor_3_created = User.objects.get_or_create(
            username='assignor3',
            defaults={'password': 'password'}
        )
        
        if assignor_3_created:
            assignor_user_3.set_password('password')
            assignor_user_3.save()
            assignor_user_3.groups.add(assignor_group)
        
        assignor_user_4, assignor_4_created = User.objects.get_or_create(
            username='assignor4',
            defaults={'password': 'password'}
        )
        
        if assignor_4_created:
            assignor_user_4.set_password('password')
            assignor_user_4.save()
            assignor_user_4.groups.add(assignor_group)
        
        drawee_user, drawee_created = User.objects.get_or_create(
            username='drawee',
            defaults={'password': 'password'}
        )
        
        if drawee_created:
            drawee_user.set_password('password')
            drawee_user.save()
            drawee_user.groups.add(drawee_group)
        
        drawee_user_2, drawee_2_created = User.objects.get_or_create(
            username='drawee2',
            defaults={'password': 'password'}
        )
        
        if drawee_2_created:
            drawee_user_2.set_password('password')
            drawee_user_2.save()
            drawee_user_2.groups.add(drawee_group)
        
        self.stdout.write(self.style.SUCCESS('Users created successfully'))
        
        # Create address
        address, _ = Address.objects.get_or_create(
            street="Test Street",
            number="123",
            city="Test City",
            state="SP",
            country="Test Country",
            postal_code="12345678"
        )
        
        # Create Assignors
        assignor, _ = Assignor.objects.get_or_create(
            user=assignor_user,
            defaults={
                'fantasy_name': "Invest Money",
                'social_reason': "Invest Money",
                'cnpj': "15436940000448",
                'address': address,
                'phone': "11987654321",
                'email': "u2R3M@example.com"
            }
        )
        
        assignor_2, _ = Assignor.objects.get_or_create(
            user=assignor_user_2,
            defaults={
                'fantasy_name': "Invest Money 2",
                'social_reason': "Invest Money 2",
                'cnpj': "17868408000182",
                'address': address,
                'phone': "11987654321",
                'email': "u2R3M@example.com"
            }
        )
        
        assignor_3, _ = Assignor.objects.get_or_create(
            user=assignor_user_3,
            defaults={
                'fantasy_name': "Invest Money 3",
                'social_reason': "Invest Money 3",
                'cnpj': "12345678901234",
                'address': address,
            }
        )
        
        assignor_4, _ = Assignor.objects.get_or_create(
            user=assignor_user_4,
            defaults={
                'fantasy_name': "Invest Money 4",
                'social_reason': "Invest Money 4",
                'cnpj': "12121212121212",
                'address': address,
            }
        )

        category, _ = ProcedureCategory.objects.get_or_create(
            name="Test Category"
        )

        procedure, _ = Procedure.objects.get_or_create(
            assignor=assignor,
            name="Test Procedure",
            category=category,
            price=100.00
        )

        procedure_2, _ = Procedure.objects.get_or_create(
            assignor=assignor,
            name="Test Procedure 2",
            category=category,
            price=200.00
        )

        
        self.stdout.write(self.style.SUCCESS('Assignors created successfully'))
        
        # Create another address for drawees
        address_street, _ = Address.objects.get_or_create(
            street="Street",
            city="City",
            state="SP",
            country="BR",
            postal_code="12345678",
            number="123"
        )
        
        # Create person
        person, _ = Person.objects.get_or_create(
            full_name="John Doe",
            email="john@example.com",
            defaults={
                'phone': "5551234567",
                'birth_date': "1990-01-01",
                'birthplace': "City",
                'nationality': "BR",
                'profession': "Engineer",
                'income': "75000.00",
                'marital_status': "married",
                'mother_name': "Jane Doe",
                'father_name': "Robert Doe",
                'email_confirmation_code': "CODE123",
                'phone_confirmation_code': "CODE456",
                'additional_phone': "5559876543",
                'address_id': address_street.id
            }
        )
        
        # Create spouse
        spouse, _ = Spouse.objects.get_or_create(
            user=person,
            defaults={
                'name': "Jane Doe",
                'nationality': "BR",
                'birthplace': "City",
            }
        )
        
        # Create documents
        document1, _ = PersonalDocument.objects.get_or_create(
            user=person,
            type_doc="CPF",
            defaults={
                'identification_number': "01409862003",
            }
        )
        
        document2, _ = PersonalDocument.objects.get_or_create(
            user=person,
            type_doc="RG",
            defaults={
                'identification_number': "987654321",
                'issuer_date': "2010-06-30",
                'issuer_state': "SP",
                'issuing_institution': "SSP",
            }
        )
        
        spouse_document, _ = PersonalDocument.objects.get_or_create(
            spouse=spouse,
            type_doc="RG",
            defaults={
                'identification_number': "123456789",
            }
        )
        
        # Create enterprise and business
        enterprise_data = {
            "name": "My Company",
            "cnpj": "16287067000199",
            "phone": "99995559876",
            "email": "enterprise@business.com",
        }
        
        enterprise, _ = Enterprise.objects.get_or_create(
            cnpj=enterprise_data["cnpj"],
            defaults=enterprise_data
        )
        
        business, _ = Business.objects.get_or_create(
            enterprise=enterprise,
            defaults={
                'admission_date': "2010-02-15",
                'housing_type': "Owned"
            }
        )
        
        # Create new drawee users
        new_drawee_user, new_drawee_created = User.objects.get_or_create(
            username='new_drawee',
            defaults={'password': document1.identification_number}
        )
        
        if new_drawee_created:
            new_drawee_user.set_password(document1.identification_number)
            new_drawee_user.save()
            new_drawee_user.groups.add(drawee_group)
        
        # Create drawee
        drawee, _ = Drawee.objects.get_or_create(
            user=new_drawee_user,
            defaults={
                'person': person,
                'assignor': assignor
            }
        )
        
        # Create another address
        address2, _ = Address.objects.get_or_create(
            street="Avenue",
            city="New City",
            state="RJ",
            country="BR",
            postal_code="87654321",
            number="456"
        )
        
        # Create another person
        person2, _ = Person.objects.get_or_create(
            full_name="Alice Doe",
            email="alice.smith@example.com",
            defaults={
                'phone': "5559876543",
                'birth_date': "1985-05-15",
                'birthplace': "New City",
                'nationality': "BR",
                'profession': "Doctor",
                'income': "120000.00",
                'marital_status': "single",
                'mother_name': "Sarah Smith",
                'father_name': "David Smith",
                'email_confirmation_code': "CONFIRM123",
                'phone_confirmation_code': "CONFIRM789",
                'additional_phone': "5556543210",
                'address_id': address2.id,
                'business': business
            }
        )
        
        person3, _ = Person.objects.get_or_create(
            full_name="Bob Doe",
            email="bob.smith@example.com",
            defaults={
                'phone': "5559876543",
                'birth_date': "1985-05-15",
                'birthplace': "New City",
                'nationality': "BR",
                'profession': "Doctor",
                'income': "120000.00",
                'marital_status': "single",
                'mother_name': "Sarah Smith",
                'father_name': "David Smith",
                'email_confirmation_code': "CONFIRM123",
                'phone_confirmation_code': "CONFIRM789",
                'additional_phone': "5556543210",
                'address_id': address2.id,
                'business': business
            }
        )
        
        # Create spouse for person2
        spouse2, _ = Spouse.objects.get_or_create(
            user=person2,
            defaults={
                'name': "Michael Smith",
                'nationality': "BR",
                'birthplace': "New City",
            }
        )
        
        # Create documents for person2
        document3, _ = PersonalDocument.objects.get_or_create(
            user=person2,
            type_doc="CPF",
            defaults={
                'identification_number': "11223344556",
            }
        )
        
        document4, _ = PersonalDocument.objects.get_or_create(
            user=person2,
            type_doc="RG",
            defaults={
                'identification_number': "876543210",
                'issuer_date': "2008-04-15",
                'issuer_state': "RJ",
                'issuing_institution': "SSP",
            }
        )
        
        # Create new drawee user 2
        new_drawee_user_2, new_drawee_2_created = User.objects.get_or_create(
            username='new_drawee_2',
            defaults={'password': document3.identification_number}
        )
        
        if new_drawee_2_created:
            new_drawee_user_2.set_password(document3.identification_number)
            new_drawee_user_2.save()
            new_drawee_user_2.groups.add(drawee_group)
        
        # Create drawee 2
        drawee_2, _ = Drawee.objects.get_or_create(
            user=new_drawee_user_2,
            defaults={
                'person': person2,
                'assignor': assignor
            }
        )
        
        self.stdout.write(self.style.SUCCESS('All seed data created successfully!')) 