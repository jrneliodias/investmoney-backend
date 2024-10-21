from django.core.management.base import BaseCommand
from django_seed import Seed
from drawee.models import PreRegister


class Command(BaseCommand):
    help = 'Seed database with pre-register models'

    def handle(self, *args, **kwargs):
        self.seed_data()

    def seed_data(self):
        seeder = Seed.seeder()

        # Then, create Assignor instances and link them to the Address instances
        seeder.add_entity(PreRegister, 10, {
            'name': lambda x: seeder.faker.name(),
            'cpf': lambda x: seeder.faker.ssn(),
            'phone': lambda x: seeder.faker.phone_number(),
            'email': lambda x: seeder.faker.email(),
            'register_link': lambda x: seeder.faker.url(),
            'status': lambda x: seeder.faker.random_element(elements=('pending', 'registred', 'rejected')),
        })

        # Execute the seeder
        inserted_pks = seeder.execute()
        self.stdout.write(f"Seeded records: {inserted_pks}")
