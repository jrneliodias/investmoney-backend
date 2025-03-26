from drawee.models import Drawee
from django.db.models import Count


class DraweeSummaryService:
    def __init__(self):
        pass

    def get_drawee_count_summary(self, user):
        drawees = None
        if user.is_superuser or user.groups.filter(name='admin').exists():
            drawees = Drawee.objects.all().count()
        elif user.groups.filter(name='assignor').exists():
            drawees = Drawee.objects.filter(
                assignor=user.assignor_profile).count()
        return drawees
