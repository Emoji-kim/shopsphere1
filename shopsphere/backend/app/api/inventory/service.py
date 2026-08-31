from app.extensions import db
from app.utils.exceptions import NotFoundError, InsufficientStockError, ValidationError
from app.models.inventory import InventoryChangeReason
from app.api.inventory.repository import InventoryLogRepository
from app.api.inventory.validators import validate_adjustment_wont_go_negative
from app.repositories.product_repository import ProductRepository
from app.logging.audit import record_activity


class InventoryService:
    @staticmethod
    def apply_change(
        product_id: str,
        quantity_change: int,
        reason: InventoryChangeReason,
        order_id: str = None,
        changed_by_user_id: str = None,
        note: str = None,
        commit: bool = True,
    ):
        """
        THE single place stock_quantity changes. Every other module (orders
        on checkout/cancel, products' admin manual-adjustment endpoint)
        calls this instead of touching Product.stock_quantity directly, so
        there's exactly one atomic-update code path and exactly one place
        that writes the audit trail.

        quantity_change is signed: negative for a sale, positive for a
        restock/cancellation/manual increase. commit=False lets a caller
        (order checkout) batch several calls into one outer transaction
        that only commits once every item has succeeded.
        """
        product = ProductRepository.get_by_id(product_id)
        if not product:
            raise NotFoundError("Product not found.")

        if quantity_change < 0:
            ok = ProductRepository.try_decrement_stock(product_id, abs(quantity_change))
            if not ok:
                raise InsufficientStockError(f"'{product.name}' no longer has enough stock.")
        elif quantity_change > 0:
            db.session.execute(
                db.update(type(product))
                .where(type(product).id == product_id)
                .values(stock_quantity=type(product).stock_quantity + quantity_change)
            )
        else:
            raise ValidationError("quantity_change must not be zero.")

        # Read back the post-update value within the same transaction so the
        # log's stock_after is always accurate, regardless of ORM caching.
        db.session.refresh(product)

        from app.models.inventory import InventoryLog

        log_entry = InventoryLog(
            product_id=product_id,
            order_id=order_id,
            changed_by_user_id=changed_by_user_id,
            quantity_change=quantity_change,
            reason=reason,
            stock_after=product.stock_quantity,
            note=note,
        )
        db.session.add(log_entry)

        if commit:
            db.session.commit()
            record_activity(
                changed_by_user_id,
                f"inventory.{reason.value}",
                target_type="product",
                target_id=product_id,
                details={"quantity_change": quantity_change, "stock_after": product.stock_quantity},
            )

        return log_entry

    @staticmethod
    def manual_adjust(product_id: str, quantity_change: int, note: str, admin_user_id: str):
        product = ProductRepository.get_by_id(product_id)
        if not product:
            raise NotFoundError("Product not found.")
        validate_adjustment_wont_go_negative(product, quantity_change)

        return InventoryService.apply_change(
            product_id,
            quantity_change,
            InventoryChangeReason.MANUAL_ADJUSTMENT,
            changed_by_user_id=admin_user_id,
            note=note,
            commit=True,
        )

    @staticmethod
    def list_for_product(product_id: str, page=1, per_page=20):
        return InventoryLogRepository.list_for_product(product_id, page=page, per_page=per_page)

    @staticmethod
    def list_low_stock():
        from app.models.product import Product, ProductStatus
        from flask import current_app
        from sqlalchemy import func

        return Product.query.filter(
            Product.status == ProductStatus.PUBLISHED,
            Product.is_deleted.is_(False),
            Product.stock_quantity > 0,
            Product.stock_quantity <= func.coalesce(
                Product.low_stock_threshold, current_app.config.get("DEFAULT_LOW_STOCK_THRESHOLD", 5)
            ),
        ).all()

    @staticmethod
    def list_out_of_stock():
        from app.models.product import Product, ProductStatus

        return Product.query.filter(
            Product.status == ProductStatus.PUBLISHED,
            Product.is_deleted.is_(False),
            Product.stock_quantity == 0,
        ).all()
