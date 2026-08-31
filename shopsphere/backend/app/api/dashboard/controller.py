from app.utils.response import success_response
from app.api.dashboard.service import DashboardService


def get_overview():
    return success_response(DashboardService.get_overview())
