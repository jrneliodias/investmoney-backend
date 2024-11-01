from django.core.management.base import BaseCommand
from django_seed import Seed
from assignor.models import ProcedureCategory, Procedure


class Command(BaseCommand):
    help = 'Seed database with pre-register models'

    def handle(self, *args, **kwargs):
        self.seed_data()

    def seed_data(self):
        seeder = Seed.seeder()

        # Then, create Assignor instances and link them to the Address instances

        for i in range(100):
            ProcedureCategory.objects.create(name=seeder.faker.bs())

        # Execute the seeder
        self.stdout.write(f"Seeded records")
