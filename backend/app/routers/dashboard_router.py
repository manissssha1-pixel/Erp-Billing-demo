from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.dashboard import DashboardSummary, MonthlyRevenuePoint
from app.services.dashboard_service import get_dashboard_summary, get_monthly_revenue

router = APIRouter(prefix="/api/v1/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> DashboardSummary:
    return get_dashboard_summary(db)


@router.get("/monthly-revenue", response_model=list[MonthlyRevenuePoint])
def dashboard_monthly_revenue(
    months: int = 12, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> list[MonthlyRevenuePoint]:
    return get_monthly_revenue(db, months)
