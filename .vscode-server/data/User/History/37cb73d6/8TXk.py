# app/models/deal.py (SQLAlchemy, avec JSONB par source)
from sqlalchemy import Column, Integer, String, Date, Numeric
from sqlalchemy.dialects.postgresql import JSONB, ARRAY
from app.db.session import Base

class Deal(Base):
    __tablename__ = "deals"

    id = Column(Integer, primary_key=True, index=True)
    # Date of the deal
    deal_date = Column(Date, nullable=True)
    # Target company name
    target_company = Column(String, nullable=False)
    # Type of deal (e.g., acquisition, funding)
    deal_type = Column(String, nullable=True)
    # Sector of the target company
    sector = Column(String, nullable=True)
    # Investor names
    investor = Column(ARRAY, nullable=True)
    # Type of deal (e.g., acquisition, funding)
    deal_type = Column(String, nullable=True)
    # Advisors involved in the deal
    advisors = Column(ARRAY, nullable=True)

    # Financial metrics (standard values)
    revenue_ca = Column(Numeric(20, 2), nullable=True)
    valuation  = Column(Numeric(20, 2), nullable=True)
    amount     = Column(Numeric(20, 2), nullable=True)
    currency   = Column(String, nullable=True)

    # Financial metrics by source (JSONB fields)
    revenue_ca_by_source = Column(JSONB, nullable=False, default=dict)
    valuation_by_source  = Column(JSONB, nullable=False, default=dict)
    amount_by_source     = Column(JSONB, nullable=False, default=dict)
    currency_by_source   = Column(JSONB, nullable=False, default=dict)

    # Lists of investors and advisors by source (JSONB fields)
    investors_by_source = Column(JSONB, nullable=False, default=list)
    advisors_by_source  = Column(JSONB, nullable=False, default=list)
