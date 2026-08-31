from app.utils.response import success_response
from app.api.analytics.service import AnalyticsService


def get_config():
    return success_response(AnalyticsService.get_config())
