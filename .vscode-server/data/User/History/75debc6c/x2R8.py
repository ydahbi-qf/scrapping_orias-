from datetime import date
from typing import Optional, List, Dict
from pydantic import BaseModel, ConfigDict, Field

class Deals(BaseModel):
    """Schema for Deal entity."""
    deal_id: str = Field(description="Unique identifier for the deal")
    target_company: str = Field(description="Name of the target company")
    deal_type: str = Field(None, description="Type of the deal")
    sector: str | None  = Field(None, description="Sector of the target company")

    deal_date_min:Optional[date] = Field(None, description="Earliest date of the deal")
    deal_date_max:Optional[date] = Field(None, description="Latest date of the deal")

    investors: List[str] = Field(default_factory=list, description="List of investors involved in the deal")
    vendors:   List[str] = Field(default_factory=list, description="List of vendors involved in the deal")
    advisors:  List[str] = Field(default_factory=list, description="List of advisors involved in the deal")

    revenue_ca: float | None = Field(None, description="Revenue/CA associated with the deal")
    valuation:  float | None = Field(None, description="Valuation associated with the deal")
    amount:     float | None = Field(None, description="Amount associated with the deal")

    

    model_config = ConfigDict(from_attributes=True, populate_by_name=True, str_strip_whitespace=True)
