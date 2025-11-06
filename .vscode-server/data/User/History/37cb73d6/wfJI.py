# app/models/deal.py (SQLAlchemy, avec JSONB par source)
from sqlalchemy import Column, Integer, String, Date, Numeric
from sqlalchemy.dialects.postgresql import JSONB
from app.db.session import Base

class Deal(Base):
    __tablename__ = "deals"

    id = Column(Integer, primary_key=True, index=True)
    deal_date = Column(Date, nullable=True)

    target_company = Column(String, nullable=False)
    sector = Column(String, nullable=True)
    buyer_investor = Column(String, nullable=True)
    deal_type = Column(String, nullable=True)
    advisors = Column(String, nullable=True)

    # Champs canoniques (optionnels)
    revenue_ca = Column(Numeric(20, 2), nullable=True)
    valuation  = Column(Numeric(20, 2), nullable=True)
    amount     = Column(Numeric(20, 2), nullable=True)
    currency   = Column(String, nullable=True)

    # Valeurs "par source" (clé = article_id ou URL, valeur = nombre/texte)
    
    revenue_ca_by_source = Column(JSONB, nullable=False, default=dict)
    valuation_by_source  = Column(JSONB, nullable=False, default=dict)
    amount_by_source     = Column(JSONB, nullable=False, default=dict)
    currency_by_source   = Column(JSONB, nullable=False, default=dict)
    investors_by_source = Column(JSONB, nullable=False, default=list)
    advisors_by_source  = Column(JSONB, nullable=False, default=list)
