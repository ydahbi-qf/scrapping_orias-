from datetime import date
from typing import Optional, List, Dict
from pydantic import BaseModel, ConfigDict, Field

class DealCluster(BaseModel):
    """Schema for DealCluster entity."""
    deal_id: int = Field(description="Unique identifier for the deal")
    target_company: str = Field(description="Name of the target company")

    # date by source
    deal_date_by_source: Dict[str, str] = Field(default_factory=dict, description="Mapping of source to deal date")

    # Financial metrics by source (traçabilité) → map {article_id: valeur}
    revenue_ca_by_source: Dict[str, float] = Field(default_factory=dict, description="Mapping of source to revenue/CA")
    valuation_by_source: Dict[str, float]  = Field(default_factory=dict, description="Mapping of source to valuation")
    amount_by_source: Dict[str, float]     = Field(default_factory=dict, description="Mapping of source to amount")

    # Investors / Advisors by source → map {article_id: [names]}
    investors_by_source: Dict[str, List[str]] = Field(default_factory=dict, description="Mapping of source to list of investors")
    vendors_by_source: Dict[str, List[str]]   = Field(default_factory=dict, description="Mapping of source to list of vendors")
    advisors_by_source: Dict[str, List[str]]  = Field(default_factory=dict, description="Mapping of source to list of advisors")

    # Source tracking
    article_ids: Dict[str, str] = Field(default_factory=dict, description="Mapping of source to article ID")
    sources: Dict[str, str]     = Field(default_factory=dict, description="Mapping of source to URL")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True, str_strip_whitespace=True)