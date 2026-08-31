def register_blueprints(app):
    from app.api.auth.routes import auth_bp
    from app.api.users.routes import users_bp
    from app.api.health.routes import health_bp
    from app.api.categories.routes import category_bp, admin_category_bp
    from app.api.products.routes import product_bp, admin_product_bp
    from app.api.product_images.routes import product_image_bp, admin_image_bp
    from app.api.uploads.routes import upload_bp
    from app.api.cart.routes import cart_bp
    from app.api.orders.routes import order_bp, admin_order_bp
    from app.api.payments.routes import payment_bp
    from app.api.mpesa.routes import mpesa_bp
    from app.api.inventory.routes import inventory_bp
    from app.api.customers.routes import customer_bp
    from app.api.dashboard.routes import dashboard_bp
    from app.api.reports.routes import reports_bp
    from app.api.settings.routes import settings_bp, admin_settings_bp
    from app.api.banners.routes import banner_bp, admin_banner_bp
    from app.api.contact.routes import contact_bp, admin_contact_bp
    from app.api.notifications.routes import notification_bp
    from app.api.homepage.routes import homepage_bp
    from app.api.seo.routes import seo_bp
    from app.api.whatsapp.routes import whatsapp_bp
    from app.api.analytics.routes import analytics_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(admin_category_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(admin_product_bp)
    app.register_blueprint(product_image_bp)
    app.register_blueprint(admin_image_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(order_bp)
    app.register_blueprint(admin_order_bp)
    app.register_blueprint(payment_bp)
    app.register_blueprint(mpesa_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(admin_settings_bp)
    app.register_blueprint(banner_bp)
    app.register_blueprint(admin_banner_bp)
    app.register_blueprint(contact_bp)
    app.register_blueprint(admin_contact_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(homepage_bp)
    app.register_blueprint(seo_bp)
    app.register_blueprint(whatsapp_bp)
    app.register_blueprint(analytics_bp)
