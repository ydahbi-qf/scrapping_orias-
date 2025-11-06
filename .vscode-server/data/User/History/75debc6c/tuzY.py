from datetime import date
from typing import Optional, List, Dict
from pydantic import BaseModel, ConfigDict


# 🔹 Champs communs
class DealBase(BaseModel):
    deal_date: Optional[date] = None
    target_company: str
    deal_type: Optional[str] = None
    sector: Optional[str] = None

    # Listes canoniques
    investors: List[str] = []
    advisors: List[str] = []

    # Valeurs canoniques
    revenue_ca: Optional[float] = None
    valuation: Optional[float] = None
    amount: Optional[float] = None
    currency: Optional[str] = None

    # Traçabilité par source (article_id -> valeur)
    revenue_ca_by_source: Dict[str, float] = {}
    valuation_by_source: Dict[str, float] = {}
    amount_by_source: Dict[str, float] = {}
    currency_by_source: Dict[str, str] = {}

    # Traçabilité investisseurs / conseils (article_id -> liste de noms)
    investors_by_source: Dict[str, List[str]] = {}
    advisors_by_source: Dict[str, List[str]] = {}


# 🔹 Pour création (entrée)
class DealCreate(DealBase):
    pass


# 🔹 Pour mise à jour partielle (entrée)
class DealUpdate(BaseModel):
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


# 🔹 Pour lecture (sortie)
class DealOut(DealBase):
    id: int

    model_config = ConfigDict(from_attributes=True)  # autorise la conversion depuis un objet SQLAlchemy
