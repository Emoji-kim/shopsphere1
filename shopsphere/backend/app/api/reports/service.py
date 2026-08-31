from datetime import datetime

from app.utils.exceptions import ValidationError
from app.api.reports.repository import ReportsRepository

VALID_PERIODS = ("daily", "weekly", "monthly", "yearly")


def _bucket_key(dt: datetime, period: str) -> str:
    if period == "daily":
        return dt.date().isoformat()
    if period == "weekly":
        iso_year, iso_week, _ = dt.isocalendar()
        return f"{iso_year}-W{iso_week:02d}"
    if period == "monthly":
        return f"{dt.year}-{dt.month:02d}"
    return str(dt.year)  # yearly


class ReportsService:
    @staticmethod
    def sales_report(period: str = "daily", start: datetime = None, end: datetime = None) -> list:
        """
        Bucketing is done in Python rather than with a dialect-specific SQL
        date-trunc function, so this runs identically on the SQLite test
        suite and production Postgres — same reasoning as the portable
        JSONB type used for product attributes.
        """
        if period not in VALID_PERIODS:
            raise ValidationError(f"period must be one of {VALID_PERIODS}.")

        orders = ReportsRepository.list_paid_orders(start=start, end=end)

        buckets = {}
        for order in orders:
            key = _bucket_key(order.created_at, period)
            bucket = buckets.setdefault(key, {"period": key, "order_count": 0, "revenue": 0.0})
            bucket["order_count"] += 1
            bucket["revenue"] += float(order.total_amount)

        return sorted(buckets.values(), key=lambda b: b["period"])

    @staticmethod
    def payment_methods_breakdown(start: datetime = None, end: datetime = None) -> list:
        orders = ReportsRepository.list_paid_orders(start=start, end=end)

        buckets = {}
        for order in orders:
            method = order.payment_method.value
            bucket = buckets.setdefault(method, {"method": method, "order_count": 0, "revenue": 0.0})
            bucket["order_count"] += 1
            bucket["revenue"] += float(order.total_amount)

        return list(buckets.values())
