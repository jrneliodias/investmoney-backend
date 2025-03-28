from contracts.models import DraweeContract
from billing.models import CobexpressCharge
from django.db.models import Count
from collections import Counter

class ContractSummaryService:
    def __init__(self):
        pass

    def get_contract_count_summary(self, user):
        if user.is_superuser or user.groups.filter(name='admin').exists():
            return self.get_admin_contract_count_summary(user)
        return self.get_assignor_contract_count_summary(user)
    
    def get_admin_contract_count_summary(self, user):
        if not user.groups.filter(name='admin').exists():
            return None

        total = DraweeContract.objects.count()

        status_counts = [
            {
                'status': status,
                'total': DraweeContract.objects.filter(status=status).count()
            }
            for status in ['PENDING', 'APPROVED', 'REPROVED', 'REVIEW']
        ]

        contract_counts = CobexpressCharge.objects.values('contract').annotate(total=Count('id'))

        count_distribution = Counter(entry['total'] for entry in contract_counts)

        billing_counts = [{"quantity": count, "total": total} for total, count in count_distribution.items()]


        return {
            'total': total,
            'status_totals': status_counts,
            'billing_totals': billing_counts
        }
    
    def get_assignor_contract_count_summary(self, user):
        if not user.groups.filter(name='assignor').exists():
            return None

        contract = DraweeContract.objects.filter(
        assignor=user.assignor_profile)
        total = contract.count()

        status_counts = [
            {
                'status': status,
                'total': contract.filter(status=status).count()
            }
            for status in ['PENDING', 'APPROVED', 'REPROVED', 'REVIEW']
        ]

        billing = CobexpressCharge.objects.filter(
            assignor=user.assignor_profile)

        contract_counts = billing.values('contract').annotate(total=Count('id'))

        count_distribution = Counter(entry['total'] for entry in contract_counts)

        billing_counts = [{"quantity": count, "total": total} for total, count in count_distribution.items()]

        return {
            'total': total,
            'status_totals': status_counts,
            'billing_totals': billing_counts
        }