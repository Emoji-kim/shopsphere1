from flask import current_app


class AnalyticsService:
    """
    Scoped deliberately narrow: this backend hands the frontend a GA4
    measurement ID so it can initialize Google Analytics client-side —
    the actual analytics computation happens on Google's platform.

    Self-hosted "store analytics" (visitor/session tracking, most-viewed
    products) is NOT implemented here: it would need a new event/page-view
    model, and the agreed model list for this build
    (see shopsphere-build-prompt.md) doesn't include one. Rather than fake
    it with data derived from unrelated tables, this is left as a real gap —
    add a PageView-style model first if this is needed later. "Best-selling
    products" (a different signal — purchases, not views) already exists
    in the dashboard module.
    """

    @staticmethod
    def get_config() -> dict:
        return {
            "ga_measurement_id": current_app.config.get("GA_MEASUREMENT_ID") or None,
            "ga_enabled": bool(current_app.config.get("GA_MEASUREMENT_ID")),
        }
