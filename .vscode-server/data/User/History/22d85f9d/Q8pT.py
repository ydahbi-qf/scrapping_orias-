from pydanytic import BaseModel, Field
from pydantic import ConfigDict
from typing import Optional, List
from datetime import date

class Article(BaseModel):
    """Schema for Article entity."""

    id: str = Field(description="Unique identifier for the article")
    target_company: str = Field(description="Name of the target company")
    deal_date: Optional[date] = Field(None, description="Date of the deal")

    deal_type: Optional[str] = Field(None, description="Type of the deal")
    sector: Optional[str] = Field(None, description="Sector of the target company")

    investors: List[str] = Field(default_factory=list, description="List of investors involved in the deal")
    vendors: List[str] = Field(default_factory=list, description="List of vendors involved in the deal")
    advisors: List[str] = Field(default_factory=list, description="List of advisors involved in the deal")

    revenue_ca: Optional[float] = Field(None, description="Revenue/CA associated with the deal")
    valuation: Optional[float] = Field(None, description="Valuation associated with the deal")
    amount: Optional[float] = Field(None, description="Amount associated with the deal")

    url: str = Field(description="URL of the article")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True, str_strip_whitespace=True)