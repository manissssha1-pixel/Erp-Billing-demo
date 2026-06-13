"""
One-time seed script: creates a default Admin user so the system can be
logged into immediately after running migrations.

Usage (from backend/, with the virtualenv active and DATABASE_URL configured):
    python -m app.seed
"""
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.crud.user import create_user, get_role_by_name, get_user_by_email

DEFAULT_ADMIN_EMAIL = "admin@example.com"
DEFAULT_ADMIN_PASSWORD = "Admin@123"
DEFAULT_ADMIN_NAME = "System Administrator"


def seed_admin_user() -> None:
    db = SessionLocal()
    try:
        if get_user_by_email(db, DEFAULT_ADMIN_EMAIL):
            print(f"Admin user '{DEFAULT_ADMIN_EMAIL}' already exists, skipping.")
            return

        role = get_role_by_name(db, "Admin")
        if role is None:
            raise RuntimeError("Admin role not found. Run `alembic upgrade head` first.")

        create_user(
            db,
            full_name=DEFAULT_ADMIN_NAME,
            email=DEFAULT_ADMIN_EMAIL,
            password_hash=hash_password(DEFAULT_ADMIN_PASSWORD),
            role_id=role.id,
        )
        print(f"Created default admin user: {DEFAULT_ADMIN_EMAIL} / {DEFAULT_ADMIN_PASSWORD}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_admin_user()
