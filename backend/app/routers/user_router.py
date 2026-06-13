from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.constants import AuditAction, UserRole
from app.core.database import get_db
from app.core.deps import require_roles
from app.crud.user import get_role_by_name, get_user_by_id, list_users, update_user
from app.models.user import User
from app.schemas.user import UserCreate, UserOut, UserUpdate
from app.services.audit_service import log_action
from app.services.auth_service import register_user_service
from app.services.exceptions import NotFoundError

router = APIRouter(
    prefix="/api/v1/users",
    tags=["Users"],
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)


@router.get("/", response_model=list[UserOut])
def list_all_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)) -> list[UserOut]:
    return list_users(db, skip=skip, limit=limit)


@router.post("/", response_model=UserOut, status_code=201)
def create_user(
    data: UserCreate, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ADMIN))
) -> UserOut:
    user = register_user_service(db, data)
    log_action(db, user_id=current_user.id, action=AuditAction.CREATE_USER, entity_type="user", entity_id=user.id)
    return user


@router.patch("/{user_id}", response_model=UserOut)
def patch_user(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
) -> UserOut:
    user = get_user_by_id(db, user_id)
    if user is None:
        raise NotFoundError(f"User {user_id} not found")

    role_id = None
    if data.role is not None:
        role = get_role_by_name(db, data.role)
        if role is None:
            raise NotFoundError(f"Unknown role: {data.role}")
        role_id = role.id

    user = update_user(db, user, full_name=data.full_name, role_id=role_id, is_active=data.is_active)
    log_action(db, user_id=current_user.id, action=AuditAction.UPDATE_USER, entity_type="user", entity_id=user.id)
    return user
