import click

from app.extensions import db
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository


def register_commands(app):
    @app.cli.command("seed-admin")
    @click.option("--name", prompt=True)
    @click.option("--email", prompt=True)
    @click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
    def seed_admin(name, email, password):
        """Create the single business-owner admin account. There is no public
        admin registration endpoint by design — this is the only way in."""
        if UserRepository.get_by_email(email):
            click.echo(f"A user with email {email} already exists.")
            return

        admin = User(name=name, email=email, role=UserRole.ADMIN, email_verified=True)
        admin.set_password(password)
        UserRepository.create(admin)
        click.echo(f"Admin account created for {email}.")

    @app.cli.command("reset-db")
    def reset_db():
        """Danger: drops and recreates all tables. Dev/testing only."""
        if not app.debug:
            click.echo("Refusing to run reset-db outside DEBUG mode.")
            return
        db.drop_all()
        db.create_all()
        click.echo("Database reset.")
