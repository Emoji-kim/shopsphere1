import time
import logging

from flask import request, g

request_logger = logging.getLogger("shopsphere.requests")


def register_request_logging(app):
    @app.before_request
    def start_timer():
        g.request_start_time = time.time()

    @app.after_request
    def log_request(response):
        duration_ms = int((time.time() - g.get("request_start_time", time.time())) * 1000)
        request_logger.info(
            "%s %s -> %s (%sms)",
            request.method,
            request.path,
            response.status_code,
            duration_ms,
        )
        return response
