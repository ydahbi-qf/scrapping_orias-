from datetime import date
from typing import Optional, List, Dict
from pydantic import BaseModel, ConfigDict, Field

class Deals(BaseModel):
    """Schema for Deal entity."""
    deal_id: str = Field(description="Unique identifier for the deal")