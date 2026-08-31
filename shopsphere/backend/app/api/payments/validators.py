from app.utils.exceptions import ValidationError


def validate_can_mark_paid(payment):
    if payment.status == "success":
        raise ValidationError("This payment is already marked as paid.")
    if payment.method != "cod":
        raise ValidationError("Only Cash on Delivery payments can be manually marked as paid.")


def validate_can_refund(payment):
    if payment.status != "success":
        raise ValidationError("Only a successfully paid payment can be refunded.")
