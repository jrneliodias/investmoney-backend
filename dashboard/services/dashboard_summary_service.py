from dashboard.services.assignor_summary_service import AssignorSummaryService


class DashboardSummaryService:
    def __init__(self, assignor_summary_service=None):
        self.assignor_summary_service = assignor_summary_service or AssignorSummaryService()

    def get_dashboard_summary(self, user):
        assignors = self.assignor_summary_service.get_assignor_count_summary()
        assignor_drawee_count = self.assignor_summary_service.get_assignor_drawee_count_summary()

        return {
            "admin":{
                "assignors": assignors,
                "assignor_drawee_count": assignor_drawee_count
            },
            "assignor":{
                "assignors": assignors,
                "assignor_drawee_count": assignor_drawee_count
            }
        }
