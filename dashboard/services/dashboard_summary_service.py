from dashboard.services.assignor_summary_service import AssignorSummaryService
from dashboard.services.drawee_summary_service import DraweeSummaryService
from dashboard.services.pre_register_summary_service import PreRegisterSummaryService
from dashboard.services.procedure_summary_service import ProcedureSummaryService
from dashboard.services.contract_summary_service import ContractSummaryService
from dashboard.services.billing_summary_service import BillingSummaryService


class DashboardSummaryService:
    def __init__(
        self,
        assignor_summary_service=None,
        drawee_summary_service=None,
        pre_register_summary_service=None,
        procedure_summary_service=None,
        contract_summary_service=None,
        billing_summary_service=None
    ):
        self.assignor_summary_service = assignor_summary_service or AssignorSummaryService()
        self.drawee_summary_service = drawee_summary_service or DraweeSummaryService()
        self.pre_register_summary_service = pre_register_summary_service or PreRegisterSummaryService()
        self.procedure_summary_service = procedure_summary_service or ProcedureSummaryService()
        self.contract_summary_service = contract_summary_service or ContractSummaryService()
        self.billing_summary_service = billing_summary_service or BillingSummaryService()

    def get_dashboard_summary(self, user):
        assignors = (
            self.assignor_summary_service
            .get_assignor_count_summary(user)
        )
        assignor_drawee_count = (
            self.assignor_summary_service
            .get_assignor_drawee_count_summary(user)
        )
        drawees = self.drawee_summary_service.get_drawee_count_summary(user)
        admin_pre_register_summary = (
            self.pre_register_summary_service
            .get_admin_pre_register_count_summary(user)
        )
        assignor_pre_register_summary = (
            self.pre_register_summary_service
            .get_assignor_pre_register_count_summary(user)
        )
        procedure_summary = (
            self.procedure_summary_service
            .get_admin_procedure_by_assignor_summary(user)
        )
        assignor_procedure_summary = (
            self.procedure_summary_service
            .get_assignor_procedure_count_summary(user)
        )
        contract_summary = (
            self.contract_summary_service
            .get_contract_count_summary(user)
        )
        billing_summary = (
            self.billing_summary_service
            .get_billing_count_summary(user)
        )
        return {
            "admin_summary": {
                "assignors_total": assignors,
                "assignor_drawee_totals": assignor_drawee_count,
                "pre_register_summary": admin_pre_register_summary,
                "procedure_summary": procedure_summary
            },
            "drawees_total": drawees,
            "assignor_pre_register_summary": assignor_pre_register_summary,
            "assignor_procedure_totals": assignor_procedure_summary,
            "contract_summary": contract_summary,
            "billing_summary": billing_summary
        }
