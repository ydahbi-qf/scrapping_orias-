from sqlalchemy import Column, Integer, String, Date, Numeric, text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.ext.mutable import MutableDict
from app.db.session import Base

class Deal(Base):
    __tablename__ = "deals"

    id = Column(Integer, primary_key=True, index=True)

    # Core
    target_company = Column(String, nullable=False)
    deal_type = Column(Date, nullable=True)
    sector = Column(String, nullable=True)

    # Date
    deal_date_max = Column(String, nullable=True)
    deal_date_min = Column(String, nullable=True)
    # Lists (canonique, simple)
    investors = Column(ARRAY(String), nullable=False, server_default=text("'{}'::text[]"))
    vendors   = Column(ARRAY(String), nullable=True, server_default=text("'{}'::text[]"))
    advisors  = Column(ARRAY(String), nullable=True, server_default=text("'{}'::text[]"))

    # Financial metrics (snapshot canonique)
    revenue_ca = Column(Numeric(20, 2), nullable=True)
    valuation  = Column(Numeric(20, 2), nullable=True)
    amount     = Column(Numeric(20, 2), nullable=True)

    # Financial metrics by source (traçabilité) → map {article_id: valeur}
    revenue_ca_by_source = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    valuation_by_source  = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    amount_by_source     = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    currency_by_source   = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

    # Investors / Advisors by source → map {article_id: [names]}
    investors_by_source  = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    vendors_by_source    = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    advisors_by_source   = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

    # date by source
    deal_date_by_source  = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

class Dealcluster(Base):
    __tablename__ = "dealclusters"

    deal_id = Column(Integer, primary_key=True, index=True)
    target_company = Column(String, nullable=False)
    
    # date by source
    deal_date_by_source  = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

    # Financial metrics by source (traçabilité) → map {article_id: valeur}
    revenue_ca_by_source = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    valuation_by_source  = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    amount_by_source     = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    currency_by_source   = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

    # Investors / Advisors by source → map {article_id: [names]}
    investors_by_source  = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    vendors_by_source    = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    advisors_by_source   = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

