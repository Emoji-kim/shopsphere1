from flask import request, current_app, jsonify

from app.api.mpesa.service import MpesaService


def mpesa_callback():
    """
    Public webhook — Safaricom calls this directly, so there's no JWT.
    Always return ResultCode 0 regardless of internal outcome, or Safaricom
    will retry the callback repeatedly.

    Safaricom doesn't sign Daraja callbacks, so without MPESA_CALLBACK_SECRET
    configured this endpoint trusts the request body outright — anyone who
    can guess/observe a real CheckoutRequestID could POST a fake "success"
    and mark an order paid. See MPESA_CALLBACK_SECRET in config.py.
    """
    configured_secret = current_app.config.get("MPESA_CALLBACK_SECRET")
    if configured_secret:
        if request.args.get("key") != configured_secret:
            # 404, not 401/403 — don't confirm to a prober that this path
            # exists and is just guarded, since that itself is information.
            return jsonify({"error": "Not found"}), 404
    else:
        current_app.logger.warning(
            "M-Pesa callback received with no MPESA_CALLBACK_SECRET configured — "
            "this endpoint is currently unauthenticated. Set it before going live."
        )

    payload = request.get_json(silent=True) or {}
    current_app.logger.info("M-Pesa callback received: %s", payload)

    try:
        parsed = MpesaService.parse_callback(payload)
        if parsed.get("checkout_request_id"):
            from app.api.payments.service import PaymentService

            PaymentService.apply_mpesa_result(parsed)
    except Exception:
        current_app.logger.exception("Failed to process M-Pesa callback")

    return jsonify({"ResultCode": 0, "ResultDesc": "Accepted"}), 200
