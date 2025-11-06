from datetime import date
from typing import Optional, List, Dict
from pydantic import BaseModel, ConfigDict, Field

class Deals(BaseModel):
    """Schema for Deal entity."""
    deal_id: str = Field(description="Unique identifier for the deal")
    target_company: str = Field(description="Name of the target company")
    deal_type: str | None = Field(None, description="Type of the deal")
    sector: str | None  = Field(None, description="Sector of the target company")
