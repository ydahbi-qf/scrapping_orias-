from datetime import date
from typing import Optional, Dict
from pydantic import BaseModel, ConfigDict

class DealBase(BaseModel):
    deal_date: Optional[date] = None
    target_company: str
    sector: Optional[str] = None
    buyer_investor: Optional[str] = None
    deal_type: Optional[str] = None
    advisors: Optional[str] = None
    revenue_ca: Optional[float] = None
    valuation: Optional[float] = None
    amount: Optional[float] = None
    currency: Optional[str] = None

    # Champs JSON par source
    revenue_ca_by_source: Optional[Dict[str, float]] = None
    valuation_by_source: Optional[Dict[str, float]] = None
    amount_by_source: Optional[Dict[str, float]] = None
    currency_by_source: Optional[Dict[str, str]] = None
    investors_by_source: Optional[Dict[str, list]] = None
    advisors_by_source: Optional[Dict[str, list]] = None

class DealCreate(DealBase):
    """Schéma pour créer un deal"""
    pass

class DealUpdate(DealBase):
    """Schéma pour mettre à jour un deal"""
    pass

class DealOut(DealBase):
    """Schéma de sortie (lecture depuis DB)"""
    id: int

    model_config = ConfigDict(from_attributes=True)  # autorise conversion depuis un objet SQLAlchemy
