from datetime import date
from typing import Optional, List, Dict
from pydantic import BaseModel, ConfigDict, Field

class Deal(BaseModel):
    """Schema for Deal entity."""

    target_company: str = Field(description="Name of the target company")
    deal_type_agg: str = Field(None, description="Type of the deal")
    sector_agg: str | None  = Field(None, description="Sector of the target company")

    deal_date_agg:Optional[date] = Field(None, description="date of the deal")


    investors_agg: List[str] = Field(default_factory=list, description="List of investors involved in the deal")
    vendors_agg:   List[str] = Field(default_factory=list, description="List of vendors involved in the deal")
    advisors:  List[str] = Field(default_factory=list, description="List of advisors involved in the deal")

    revenue_ca_agg: float | None = Field(None, description="Revenue/CA associated with the deal")
    valuation_agg:  float | None = Field(None, description="Valuation associated with the deal")
    amount_agg:     float | None = Field(None, description="Amount associated with the deal")

    deal_type_by_source: Dict[str, str] = Field(default_factory=dict, description="Deal type by source")


    revenue_ca_by_source: Dict[str, float] = Field(default_factory=dict, description="Revenue/CA by source")
    valuation_by_source:  Dict[str, float] = Field(default_factory=dict, description="Valuation by source")
    amount_by_source:     Dict[str, float] = Field(default_factory=dict, description="Amount by source")


    # Investors / Advisors by source → map {article_id: [names]}
    investors_by_source: Dict[str, List[str]] = Field(default_factory=dict, description="Investors by source")
    vendors_by_source:   Dict[str, List[str]] = Field(default_factory=dict, description="Vendors by source")
    advisors_by_source:  Dict[str, List[str]] = Field(default_factory=dict, description="Advisors by source")


    # deal type by source
    deal_date_by_source: Dict[str, date] = Field(default_factory=dict, description="Deal date by source")

    # sector by source
    sector_by_source: Dict[str, str] = Field(default_factory=dict, description="Sector by source")

    # Source tracking
    article_ids: Dict[str, str] = Field(default_factory=dict, description="Mapping of source to article ID")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True, str_strip_whitespace=True)


class DealUpdt(BaseModel):
    """Schema for updating Deal entity."""

    target_company: Optional[str] = Field(None, description="Name of the target company")

    deal_type_by_source: Optional[Dict[str, str]] = Field(None, description="Deal type by source")

    revenue_ca_by_source: Optional[Dict[str, float]] = Field(None, description="Revenue/CA by source")
    valuation_by_source:  Optional[Dict[str, float]] = Field(None, description="Valuation by source")
    amount_by_source:     Optional[Dict[str, float]] = Field(None, description="Amount by source")


    # Investors / Advisors by source → map {article_id: [names]}
    investors_by_source: Optional[Dict[str, List[str]]] = Field(None, description="Investors by source")
    vendors_by_source:   Optional[Dict[str, List[str]]] = Field(None, description="Vendors by source")
    advisors_by_source:  Optional[Dict[str, List[str]]] = Field(None, description="Advisors by source")


    # deal type by source
    deal_date_by_source: Optional[Dict[str, date]] = Field(None, description="Deal date by source")

    # sector by source
    sector_by_source: Optional[Dict[str, str]] = Field(None, description="Sector by source")

    # Source tracking
    article_ids: Optional[Dict[str, str]] = Field(None, description="Mapping of