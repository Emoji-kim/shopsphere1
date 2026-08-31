import click

from app.extensions import db
from app.models.business_setting import BusinessSetting


def get_or_create_business_settings() -> BusinessSetting:
    """The settings module's repository will call this too — kept here so
    both the CLI seed step and the app itself share one source of truth for
    what a 'default' settings row looks like."""
    settings = BusinessSetting.query.first()
    if settings:
        return settings

    settings = BusinessSetting(business_name="ShopSphere", currency="KES", default_delivery_fee=250)
    db.session.add(settings)
    db.session.commit()
    return settings


def register_seed_commands(app):
    @app.cli.command("seed-defaults")
    def seed_defaults():
        """Creates the default BusinessSetting row if one doesn't exist yet."""
        settings = get_or_create_business_settings()
        click.echo(f"Business settings ready: {settings.business_name}")
