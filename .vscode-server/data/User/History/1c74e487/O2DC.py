# app/db/articles_models.py
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Date, Numeric, JSON
from app.db.session import ArticlesBase


class Article(ArticlesBase):
    __tablename__ = "articles"  

    id             = Column(String, primary_key=False)
    # Core Deal
    target_company = Column(String, nullable=False)
    deal_date     = Column(Date, nullable=False)

    # Metadata Deal
    deal_type     = Column(String,nullable=True)
    sector        = Column(String,nullable=True)

    # Intervenants Deal
    investors     = Column(JSON, nullable=True, default=list)  # List of investors
    vendors       = Column(JSON, nullable=True, default=list)  # List of vendors
    advisors      = Column(JSON, nullable=True, default=list)  # List of advisors
    # financial metrics
    revenue_ca    = Column(Numeric(20, 2), nullable=True)
    valuation     = Column(Numeric(20, 2), nullable=True)
    amount        = Column(Numeric(20, 2), nullable=True)

    url          = Column(String, nullable=False)