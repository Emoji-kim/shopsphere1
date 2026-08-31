from app.repositories.user_repository import UserRepository

# The users module doesn't need queries beyond what the shared repository
# already provides — re-exported here so api/users/service.py imports from
# its own module rather than reaching into app/repositories directly,
# keeping the module's internal dependency graph consistent.
__all__ = ["UserRepository"]
