from assignor.models import Procedure, Assignor
from django.db.models import Count


class ProcedureSummaryService:

    def get_admin_procedure_by_assignor_summary(self, user):
        if not user.is_superuser and not user.groups.filter(name='admin').exists():
            return None

        procedures_by_assignor = (
            Assignor.objects
            .annotate(count=Count('procedures'))
            .values('fantasy_name', 'count')
            .order_by('-count')
        )

        return {
            'procedures_by_assignor': procedures_by_assignor
        }

    def get_assignor_procedure_count_summary(self, user):

        if user.is_superuser or user.groups.filter(name='admin').exists():
            procedures = Procedure.objects.all().count()
        elif user.groups.filter(name='assignor').exists():
            procedures = Procedure.objects.filter(
                assignor=user.assignor_profile).count()
        return procedures
