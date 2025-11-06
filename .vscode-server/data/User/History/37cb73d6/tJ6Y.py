from sqlalchemy import Column, Integer, String, Date, Numeric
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

    revenue_ca = Column(Numeric(20, 2), nullable=True)
    valuation  = Column(Numeric(20, 2), nullable=True)
    amount     = Column(Numeric(20, 2), nullable=True)
    currency   = Column(String, nullable=True)
