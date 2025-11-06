from sqlalchemy import Column, Integer, String, Date, Numeric, text, JSONB
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.ext.mutable import MutableDict
from app.db.session import DealsBase


class Deal(DealsBase):
    __tablename__ = "deals"

    # deal_id: identifiant unique auto-incrémenté
    deal_id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Core
    target_company = Column(String, nullable=False)
    deal_date_agg = Column(Date, nullable=True)

    # Info types (canonique, simple)
    deal_type_agg = Column(String, nullable=False)
    sector_agg = Column(String, nullable=True)

    # Lists (canonique, simple)
    investors_agg = Column(ARRAY(String), nullable=False, server_default=text("'{}'::text[]"))
    vendors_agg   = Column(ARRAY(String), nullable=True, server_default=text("'{}'::text[]"))
    advisors_agg  = Column(ARRAY(String), nullable=True, server_default=text("'{}'::text[]"))

    # Financial metrics (snapshot canonique)
    revenue_agg = Column(Numeric(20, 2), nullable=True)
    valuation_agg  = Column(Numeric(20, 2), nullable=True)
    amount_agg     = Column(Numeric(20, 2), nullable=True)

    # Financial metrics by source (traçabilité) → map {article_id: valeur}
    revenue_ca_by_source = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    valuation_by_source  = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    amount_by_source     = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

    # Investors / Advisors by source → map {article_id: [names]}
    investors_by_source  = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    vendors_by_source    = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)
    advisors_by_source   = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

    # Deal type by source
    deal_type_by_source  = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

    # Deal date by source
    deal_date_by_source  = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

    # Sector by source
    sector_by_source     = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)

    # Source tracking
    article_ids = Column(MutableDict.as_mutable(JSONB), nullable=False, default=dict)  # map {source: article_id}


    




    

