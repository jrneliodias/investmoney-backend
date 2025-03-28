from drawee.models import PreRegister
from assignor.models import Assignor
from django.db.models import Count


class PreRegisterSummaryService:
    def __init__(self):
        pass

    def get_pre_register_count_summary(self, user):
        if user.is_superuser or user.groups.filter(name='admin').exists():
            return self.get_admin_pre_register_count_summary()
        elif user.groups.filter(name='assignor').exists():
            return self.get_assignor_pre_register_count_summary(user)
        return None

    def get_admin_pre_register_count_summary(self, user):
        if not user.groups.filter(name='admin').exists():
            return None

        total = PreRegister.objects.count()

        status_counts = [
            {
                'status': status,
                'total': PreRegister.objects.filter(status=status).count()
            }
            for status in ['pending', 'approved', 'rejected']
        ]

        assignor_counts = (Assignor
                           .objects
                           .annotate(total=Count('pre_register', distinct=True))
                           .values('fantasy_name', 'total')
                           .order_by('fantasy_name'))

        return {
            'total': total,
            'status_totals': status_counts,
            'assignor_totals': assignor_counts
        }

    def get_assignor_pre_register_count_summary(self, user):
        if not user.groups.filter(name='assignor').exists():
            return None

        pre_registers = PreRegister.objects.filter(
            assignor=user.assignor_profile)
        total = pre_registers.count()

        status_counts = [
            {
                'status': status,
                'total': pre_registers.filter(status=status).count()
            }
            for status in ['pending', 'approved', 'rejected']
        ]

        return {
            'total': total,
            'status_totals': status_counts,
            'assignor_totals': None
        }
