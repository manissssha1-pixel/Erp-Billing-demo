from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.crud.user import create_user, get_role_by_name, get_user_by_email
from app.schemas.auth import TokenResponse, UserInfo
from app.schemas.user import UserCreate
from app.services.exceptions import AuthenticationError, ConflictError, NotFoundError


def login_service(db: Session, email: str, password: str) -> TokenResponse:
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.password_hash):
        raise AuthenticationError("Invalid email or password")
    if not user.is_active:
        raise AuthenticationError("This account has been deactivated")

    token = create_access_token({"sub": str(user.id), "role": user.role.name})
    return TokenResponse(
        access_token=token,
        user=UserInfo(id=user.id, full_name=user.full_name, email=user.email, role=user.role.name),
    )


def register_user_service(db: Session, data: UserCreate):
    if get_user_by_email(db, data.email):
        raise ConflictError("A user with this email already exists")

    role = get_role_by_name(db, data.role)
    if role is None:
        raise NotFoundError(f"Unknown role: {data.role}")

    return create_user(
        db,
        full_name=data.full_name,
        email=data.email,
        password_hash=hash_password(data.password),
        role_id=role.id,
    )
