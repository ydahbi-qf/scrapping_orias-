from datetime import date
from typing import Optional, List, Dict
from pydantic import BaseModel, ConfigDict


from datetime import date
from typing import Optional, List, Dict
from pydantic import BaseModel, ConfigDict


class DealBase(BaseModel):
    """Base schema with common fields for Deal."""
    deal_date: Optional[date] = None
    target_company: str
    deal_type: Optional[str] = None
    sector: Optional[str] = None

    # Canonical lists
    investors: List[str] = []
    advisors: List[str] = []

    # Canonical financial values
    revenue_ca: Optional[float] = None
    valuation: Optional[float] = None
    amount: Optional[float] = None
    currency: Optional[str] = None

    # Values by source (article_id -> value)
    revenue_ca_by_source: Dict[str, float] = {}
    valuation_by_source: Dict[str, float] = {}
    amount_by_source: Dict[str, float] = {}
    currency_by_source: Dict[str, str] = {}

    # Investors / advisors by source (article_id -> list of names)
    investors_by_source: Dict[str, List[str]] = {}
    advisors_by_source: Dict[str, List[str]] = {}


class DealCreate(DealBase):
    """Schema for creating a new deal."""
    pass


# Schema for partial update (input)
class DealUpdate(BaseModel):
    """Schema for updating an existing deal. All fields are optional."""
    deal_date: Optional[date] = None
    target_company: Optional[str] = None
    deal_type: Optional[str] = None
    sector: Optional[str] = None

    investors: Optional[List[str]] = None
    advisors: Optional[List[str]] = None

    revenue_ca: Optional[float] = None
    valuation: Optional[float] = None
    amount: Optional[float] = None
    currency: Optional[str] = None

    revenue_ca_by_source: Optional[Dict[str, float]] = None
    valuation_by_source: Optional[Dict[str, float]] = None
    amount_by_source: Optional[Dict[str, float]] = None
    currency_by_source: Optional[Dict[str, str]] = None

    investors_by_source: Optional[Dict[str, List[str]]] = None
    advisors_by_source: Optional[Dict[str, List[str]]] = None


# Schema for output (reading from DB)
class DealOut(DealBase):
    id: int

    # Allows conversion directly from a SQLAlchemy object
    model_config = ConfigDict(from_attributes=True)
