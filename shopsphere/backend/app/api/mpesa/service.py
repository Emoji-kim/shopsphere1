import base64
from datetime import datetime

import requests
from flask import current_app

from app.utils.exceptions import PaymentError

SANDBOX_BASE_URL = "https://sandbox.safaricom.co.ke"
PRODUCTION_BASE_URL = "https://api.safaricom.co.ke"


class MpesaService:
    """
    Thin wrapper around Safaricom's Daraja API — isolated here so swapping
    to a payment aggregator (IntaSend/Pesapal) later, if direct Paybill
    approval is slow, only means replacing this file, not order logic.
    """

    @staticmethod
    def _base_url() -> str:
        env = current_app.config.get("MPESA_ENV", "sandbox")
        return PRODUCTION_BASE_URL if env == "production" else SANDBOX_BASE_URL

    @staticmethod
    def _configured() -> bool:
        return bool(current_app.config.get("MPESA_CONSUMER_KEY") and current_app.config.get("MPESA_CONSUMER_SECRET"))

    @staticmethod
    def _get_access_token() -> str:
        consumer_key = current_app.config["MPESA_CONSUMER_KEY"]
        consumer_secret = current_app.config["MPESA_CONSUMER_SECRET"]

        url = f"{MpesaService._base_url()}/oauth/v1/generate?grant_type=client_credentials"
        response = requests.get(url, auth=(consumer_key, consumer_secret), timeout=15)

        if response.status_code != 200:
            current_app.logger.error("M-Pesa OAuth failed: %s", response.text)
            raise PaymentError("Could not authenticate with M-Pesa.")

        return response.json()["access_token"]

    @staticmethod
    def _generate_password(timestamp: str) -> str:
        shortcode = current_app.config["MPESA_SHORTCODE"]
        passkey = current_app.config["MPESA_PASSKEY"]
        raw = f"{shortcode}{passkey}{timestamp}"
        return base64.b64encode(raw.encode()).decode()

    @staticmethod
    def initiate_stk_push(phone_number: str, amount, order_number: str) -> dict:
        """
        phone_number must be 2547XXXXXXXX format. Returns Daraja's response
        containing CheckoutRequestID, which the caller stores so the
        callback (or query_stk_status) can be matched back to this order.

        If M-Pesa isn't configured (no sandbox/production credentials in
        .env), returns a stub "pending" response instead of raising — same
        log-only-until-configured pattern as Email/Cloudinary — so checkout
        with M-Pesa selected is testable before you have real Daraja keys.
        """
        if not MpesaService._configured():
            current_app.logger.info(
                "[MpesaService] (not configured, stub STK push) order=%s amount=%s", order_number, amount
            )
            return {"CheckoutRequestID": f"stub-{order_number}", "ResponseCode": "0", "_stub": True}

        access_token = MpesaService._get_access_token()
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        shortcode = current_app.config["MPESA_SHORTCODE"]
        callback_url = current_app.config["MPESA_CALLBACK_URL"]

        payload = {
            "BusinessShortCode": shortcode,
            "Password": MpesaService._generate_password(timestamp),
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": int(round(float(amount))),
            "PartyA": phone_number,
            "PartyB": shortcode,
            "PhoneNumber": phone_number,
            "CallBackURL": callback_url,
            "AccountReference": order_number,
            "TransactionDesc": f"ShopSphere order {order_number}",
        }
        headers = {"Authorization": f"Bearer {access_token}"}
        url = f"{MpesaService._base_url()}/mpesa/stkpush/v1/processrequest"

        response = requests.post(url, json=payload, headers=headers, timeout=15)
        body = response.json()

        if response.status_code != 200 or body.get("ResponseCode") != "0":
            current_app.logger.error("STK push failed: %s", body)
            raise PaymentError(body.get("errorMessage", "Failed to initiate M-Pesa payment."))

        return body

    @staticmethod
    def query_stk_status(checkout_request_id: str) -> dict:
        """
        Direct status query (Daraja's "STK Push Query" endpoint) — used for
        reconciliation when a callback never arrives. Returns the raw Daraja
        response; caller interprets ResultCode the same way as a callback.
        """
        if not MpesaService._configured() or checkout_request_id.startswith("stub-"):
            return {"ResultCode": "1032", "ResultDesc": "Stub — no real Daraja query available.", "_stub": True}

        access_token = MpesaService._get_access_token()
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        shortcode = current_app.config["MPESA_SHORTCODE"]

        payload = {
            "BusinessShortCode": shortcode,
            "Password": MpesaService._generate_password(timestamp),
            "Timestamp": timestamp,
            "CheckoutRequestID": checkout_request_id,
        }
        headers = {"Authorization": f"Bearer {access_token}"}
        url = f"{MpesaService._base_url()}/mpesa/stkpushquery/v1/query"

        response = requests.post(url, json=payload, headers=headers, timeout=15)
        return response.json()

    @staticmethod
    def parse_callback(payload: dict) -> dict:
        """Normalizes Safaricom's nested callback shape into a flat dict."""
        stk_callback = payload.get("Body", {}).get("stkCallback", {})
        checkout_request_id = stk_callback.get("CheckoutRequestID")
        result_code = stk_callback.get("ResultCode")
        result_desc = stk_callback.get("ResultDesc")

        parsed = {
            "checkout_request_id": checkout_request_id,
            "success": result_code == 0,
            "result_desc": result_desc,
            "amount": None,
            "receipt_number": None,
            "phone_number": None,
        }

        if parsed["success"]:
            items = stk_callback.get("CallbackMetadata", {}).get("Item", [])
            metadata = {item.get("Name"): item.get("Value") for item in items}
            parsed["amount"] = metadata.get("Amount")
            parsed["receipt_number"] = metadata.get("MpesaReceiptNumber")
            parsed["phone_number"] = metadata.get("PhoneNumber")

        return parsed
