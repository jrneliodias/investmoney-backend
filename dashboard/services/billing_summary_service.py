from contracts.models import DraweeContract
from billing.models import CobexpressCharge
from django.db.models import Count
from collections import Counter

class BillingSummaryService:
    def __init__(self):
        pass

    def get_billing_count_summary(self, user):
        if user.is_superuser or user.groups.filter(name='admin').exists():
            return self.get_admin_billing_count_summary(user)
        return self.get_assignor_billing_count_summary(user)
    
    def get_admin_billing_count_summary(self, user):
        if not user.groups.filter(name='admin').exists():
            return None

        total = CobexpressCharge.objects.count()

        status_counts = [
            {
                'status': status,
                'total': CobexpressCharge.objects.filter(status=status).count()
            }
            for status in ['PENDING', 'PAID', 'CANCELED', 'BLOCKED', 'DOWNLOADED']
        ]


        return {
            'total': total,
            'status_totals': status_counts,
        }
    
    def get_assignor_billing_count_summary(self, user):
        if not user.groups.filter(name='assignor').exists():
            return None

        billing = CobexpressCharge.objects.filter(
        assignor=user.assignor_profile)
        total = billing.count()

        status_counts = [
            {
                'status': status,
                'total': billing.filter(status=status).count()
            }
            for status in ['PENDING', 'PAID', 'CANCELED', 'BLOCKED', 'DOWNLOADED']
        ]

        return {
            'total': total,
            'status_totals': status_counts
        }