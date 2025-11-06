# app/db/articles_models.py
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Date, Numeric, JSON
from app.db.session import ArticlesBase


class Article(ArticlesBase):
    __tablename__ = "articles"  
    id             = Column(String, primary_key=True)
    title          = Column(String)
    date           = Column(Date)
    target_company = Column(String)
    investors      = Column(JSON)     
    deal_type      = Column(String)
    amount         = Column(Numeric(20, 2))
    currency       = Column(String)
    source         = Column(String)
    url            = Column(String)
    extracted_at   = Column(Date)
