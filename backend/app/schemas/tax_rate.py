from pydantic import BaseModel


class TaxRateOut(BaseModel):
    id: int
    name: str
    rate_percent: float
    is_active: bool

    model_config = {"from_attributes": True}
