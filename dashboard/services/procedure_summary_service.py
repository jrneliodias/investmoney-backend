from assignor.models import Procedure, Assignor
from django.db.models import Count


class ProcedureSummaryService:

    def get_admin_procedure_count_summary(self, user):
        if not user.is_superuser and not user.groups.filter(name='admin').exists():
            return None

        procedures_total = Procedure.objects.all().count()
        procedures_by_assignor = (
            Assignor.objects
            .annotate(count=Count('procedures'))
            .values('fantasy_name', 'count')
            .order_by('-count')
        )

        return {
            'procedures_total': procedures_total,
            'procedures_by_assignor': procedures_by_assignor
        }

    def get_assignor_procedure_count_summary(self, user):
        if not user.groups.filter(name='assignor').exists():
            return None

        procedures_total = Procedure.objects.filter(
            assignor=user.assignor_profile).count()
        return {
            'procedures_total': procedures_total
        }
