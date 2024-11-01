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
        categories_ids = ProcedureCategory.objects.values_list(
            'id', flat=True
        )

        for i in range(100):
            Procedure.objects.create(
                name=seeder.faker.bs(),
                description=' '.join(seeder.faker.words(nb=5)),
                price=seeder.faker.pyfloat(
                    min_value=0, max_value=1000, right_digits=2),
                isActive=seeder.faker.boolean(),
                category_id=seeder.faker.random_element(
                    elements=categories_ids),

            )

        # Execute the seeder
        self.stdout.write(f"Seeded records")
