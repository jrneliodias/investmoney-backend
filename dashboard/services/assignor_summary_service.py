from assignor.models import Assignor
from django.db.models import Count

class AssignorSummaryService:
    def __init__(self):
        pass

    def get_assignor_count_summary(self,user):
        if user.is_superuser or user.groups.filter(name='admin').exists():
            assignors = Assignor.objects.all().count()
            return assignors
        return None

    def get_assignor_drawee_count_summary(self, user):
        if user.is_superuser or user.groups.filter(name='admin').exists():
            assignors = (
                Assignor.objects
                         .annotate(
            drawee_count=Count('drawee')
            )
            .values('fantasy_name','drawee_count')
            .order_by('-drawee_count'))

            return [
                {
                    'fantasy_name': assignor['fantasy_name'],
                    'total': assignor['drawee_count']
                }
                for assignor in assignors
            ]
        return None