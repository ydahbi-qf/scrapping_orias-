# app/db/articles_models.py
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Date, Numeric, JSON

ArticlesBase = declarative_base()

class Article(ArticlesBase):
    __tablename__ = "articles"  # nom de table côté base externe
    id             = Column(Integer, primary_key=True)
    title          = Column(String)
    date           = Column(Date)
    target_company = Column(String)
    investors      = Column(JSON)     # ou TEXT/ARRAY selon ta structure réelle
    deal_type      = Column(String)
    amount         = Column(Numeric(20, 2))
    currency       = Column(String)
    source         = Column(String)
    url            = Column(String)
    extracted_at   = Column(Date)
