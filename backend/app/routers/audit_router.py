from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.constants import UserRole
from app.core.database import get_db
from app.core.deps import require_roles
from app.crud.audit_log import list_audit_logs
from app.schemas.audit_log import AuditLogOut

router = APIRouter(
    prefix="/api/v1/audit-logs",
    tags=["Audit Logs"],
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)


@router.get("/", response_model=list[AuditLogOut])
def list_logs(
    user_id: int | None = None,
    entity_type: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
) -> list[AuditLogOut]:
    return list_audit_logs(db, user_id=user_id, entity_type=entity_type, skip=skip, limit=limit)
