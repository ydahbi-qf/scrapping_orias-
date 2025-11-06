from sqlalchemy import Column, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.mutable import MutableDict
from app.db.session import Base

class DealCSluster(Base):
    __tablename__ = "dealclusters"

    deal_id = Column(Integer, primary_key=True, index=True)
    target_company = Column(String, nullable=False)

    # date by source
    deal_date_by_source  = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

    # Financial metrics by source (traçabilité) → map {article_id: valeur}
    revenue_ca_by_source = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    valuation_by_source  = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    amount_by_source     = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

    # Investors / Advisors by source → map {article_id: [names]}
    investors_by_source  = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    vendors_by_source    = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    advisors_by_source   = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

    # Source tracking
    article_ids = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)  # map {source: article_id}
    sources     = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)  # map {source: url}
