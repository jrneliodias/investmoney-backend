from dashboard.services.assignor_summary_service import AssignorSummaryService
from dashboard.services.drawee_summary_service import DraweeSummaryService


class DashboardSummaryService:
    def __init__(self, assignor_summary_service=None, drawee_summary_service=None):
        self.assignor_summary_service = assignor_summary_service or AssignorSummaryService()
        self.drawee_summary_service = drawee_summary_service or DraweeSummaryService()

    def get_dashboard_summary(self, user):
        assignors = self.assignor_summary_service.get_assignor_count_summary(
            user)
        assignor_drawee_count = self.assignor_summary_service.get_assignor_drawee_count_summary(
            user)
        drawees = self.drawee_summary_service.get_drawee_count_summary(user)
        return {
            "admin": {
                "assignors_count": assignors,
                "assignor_drawee_count": assignor_drawee_count
            },
            "assignor": {
                "drawees_count": drawees,
            }
        }
