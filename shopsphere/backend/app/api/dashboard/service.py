from datetime import datetime, timezone
from flask import current_app

from app.api.dashboard.repository import DashboardRepository


class DashboardService:
    @staticmethod
    def get_overview() -> dict:
        now = datetime.now(timezone.utc)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        month_start = today_start.replace(day=1)
        default_threshold = current_app.config.get("DEFAULT_LOW_STOCK_THRESHOLD", 5)

        return {
            "todays_sales": DashboardRepository.revenue_since(today_start),
            "monthly_revenue": DashboardRepository.revenue_since(month_start),
            "orders_today": DashboardRepository.order_count_since(today_start),
            "pending_orders": DashboardRepository.pending_orders_count(),
            "total_customers": DashboardRepository.total_customers_count(),
            "products_in_stock": DashboardRepository.products_in_stock_count(),
            "low_stock_products": DashboardRepository.low_stock_count(default_threshold),
            "out_of_stock_products": DashboardRepository.out_of_stock_count(),
            "recent_orders": [o.to_dict(include_items=False) for o in DashboardRepository.recent_orders()],
            "recent_customers": [c.to_dict() for c in DashboardRepository.recent_customers()],
            "best_selling_products": DashboardRepository.best_selling_products(),
            "recent_activity": [a.to_dict() for a in DashboardRepository.recent_activity()],
        }
