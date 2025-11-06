from datetime import date
from typing import Optional, List, Dict
from pydantic import BaseModel, ConfigDict, Field

class DealBase(BaseModel):
    """Base schema with common fields for Deal."""
    deal_date_max: Optional[date] = Field(description="Latest deal date mentioned across sources")
    deal_date_min: Optional[date] = Field(description="Earliest deal date mentioned across sources.")
    target_company: str = Field(description="Name of the target company")
    deal_type: str = Field(description="Type of the deal (e.g., acquisition, funding)")
    sector: str | None  = Field(description="Sector of the target company")

    # Canonical lists
    investors: List[str] = Field(default=[], description="List of investors")
    vendors: List[str] | None = Field(default=[], description="List of vendors")
    advisors: List[str] | None = Field(default=[], description="List of advisors")

    # Canonical financial values
    revenue_ca: float | None  = Field(default= None,description="Revenue or CA of the target company")
    valuation: float | None = Field(default= None,description="Valuation of the target company")   
    amount: float | None = Field(default= None, description="Amount involved in the deal")

    # Values by source (article_id -> value)
    revenue_ca_by_source: Dict[str, float] | None = Field(default= {},description="Revenue or CA by source")
    valuation_by_source: Dict[str, float] | None = Field(default= {},description="Valuation by source")
    amount_by_source: Dict[str, float] | None = Field(default= {},description="Amount by source")
    currency_by_source: Dict[str, str] | None = Field(default= {},description="Currency by source")

    # Investors / advisors by source (article_id -> list of names)
    investors_by_source: Dict[str, List[str]] = Field(default= {},description="Investors by source")
    vendors_by_source: Dict[str, List[str]] | None = Field(default= {},description="Vendors by source")
    advisors_by_source: Dict[str, List[str]] | None = Field(default= {},description="Advisors by source")

    # Date by source (article_id -> date)
    deal_date_by_source: Dict[str, date] | None = Field(default= {},description="Deal date by source")


class DealCreate(DealBase):
    """Schema for creating a new deal."""
    pass


class DealUpdate(BaseModel):
    """Schema for updating an existing deal. All fields are optional."""
    deal_date: Optional[date] = None
    target_company: Optional[str] = None
    deal_type: Optional[str] = None
    sector: Optional[str] = None

    investors: Optional[List[str]] = None
    vendors: Optional[List[str]] = None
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
    vendors_by_source: Optional[Dict[str, List[str]]] = None
    advisors_by_source: Optional[Dict[str, List[str]]] = None


class DealOut(DealBase):
    """Schema for reading a deal, includes the ID."""
    id: int

    # Allows conversion directly from a SQLAlchemy object
    model_config = ConfigDict(from_attributes=True)

