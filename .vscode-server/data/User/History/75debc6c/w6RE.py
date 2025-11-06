from datetime import date
from typing import Optional, List, Dict
from pydantic import BaseModel, ConfigDict, Field

class Deals(BaseModel):
    """Schema for Deal entity."""
    deal_id: str = Field(description="Unique identifier for the deal")
    target_company: str = Field(description="Name of the target company")
    deal_type_agg: str = Field(None, description="Type of the deal")
    sector_agg: str | None  = Field(None, description="Sector of the target company")

    deal_date_min:Optional[date] = Field(None, description="Earliest date of the deal")
    deal_date_max:Optional[date] = Field(None, description="Latest date of the deal")

    investors_agg: List[str] = Field(default_factory=list, description="List of investors involved in the deal")
    vendors_agg:   List[str] = Field(default_factory=list, description="List of vendors involved in the deal")
    advisors:  List[str] = Field(default_factory=list, description="List of advisors involved in the deal")

    revenue_ca_agg: float | None = Field(None, description="Revenue/CA associated with the deal")
    valuation_agg:  float | None = Field(None, description="Valuation associated with the deal")
    amount_agg:     float | None = Field(None, description="Amount associated with the deal")

    deal_type_

    model_config = ConfigDict(from_attributes=True, populate_by_name=True, str_strip_whitespace=True)
