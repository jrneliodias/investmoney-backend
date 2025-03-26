from dashboard.services.assignor_summary_service import AssignorSummaryService
from dashboard.services.drawee_summary_service import DraweeSummaryService
from dashboard.services.pre_register_summary_service import PreRegisterSummaryService


class DashboardSummaryService:
    def __init__(
            self, 
            assignor_summary_service=None, 
            drawee_summary_service=None, 
            pre_register_summary_service=None
                 ):
        self.assignor_summary_service = assignor_summary_service or AssignorSummaryService()
        self.drawee_summary_service = drawee_summary_service or DraweeSummaryService()
        self.pre_register_summary_service = pre_register_summary_service or PreRegisterSummaryService()

    def get_dashboard_summary(self, user):
        assignors = self.assignor_summary_service.get_assignor_count_summary(
            user)
        assignor_drawee_count = self.assignor_summary_service.get_assignor_drawee_count_summary(
            user)
        drawees = self.drawee_summary_service.get_drawee_count_summary(user)
        pre_register_summary = self.pre_register_summary_service.get_pre_register_count_summary(user)
        return {
           "assignors_count": assignors,
            "drawees_count": drawees,
            "assignor_drawee_count": assignor_drawee_count,
            "pre_register_summary": pre_register_summary
        }
