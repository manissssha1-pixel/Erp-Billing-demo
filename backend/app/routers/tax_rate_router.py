from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.crud.tax_rate import list_tax_rates
from app.models.user import User
from app.schemas.tax_rate import TaxRateOut

router = APIRouter(prefix="/api/v1/tax-rates", tags=["Tax Rates"])


@router.get("/", response_model=list[TaxRateOut])
def list_active_tax_rates(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> list[TaxRateOut]:
    return list_tax_rates(db, active_only=True)
