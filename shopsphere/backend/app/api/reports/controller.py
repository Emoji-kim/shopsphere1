from datetime import datetime, timezone

from flask import request

from app.utils.exceptions import ValidationError
from app.utils.response import success_response
from app.api.reports.service import ReportsService


def _parse_date_param(name: str):
    raw = request.args.get(name)
    if not raw:
        return None
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        raise ValidationError(f"'{name}' must be an ISO date, e.g. 2026-07-01.")
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def sales_report():
    period = request.args.get("period", "daily")
    start = _parse_date_param("start")
    end = _parse_date_param("end")
    data = ReportsService.sales_report(period=period, start=start, end=end)
    return success_response(data)


def payment_methods_report():
    start = _parse_date_param("start")
    end = _parse_date_param("end")
    data = ReportsService.payment_methods_breakdown(start=start, end=end)
    return success_response(data)
