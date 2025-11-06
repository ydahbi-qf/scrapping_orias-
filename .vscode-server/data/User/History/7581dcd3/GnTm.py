from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from app.config import settings

# Create SQLite database engine
engine_articles = create_engine(settings.ARTICLES_DB_URI, pool_pre_ping=True)
engine_deals    = create_engine(settings.DEALS_DB_URI,    pool_pre_ping=True)

# Create session factory
SessionArticles = sessionmaker(bind=engine_articles, autoflush=False, autocommit=False)
SessionDeals    = sessionmaker(bind=engine_deals,    autoflush=False, autocommit=False)

# Create base class for models
Base = declarative_base()


def create_tables():
    """Create all tables in the database."""
    Base.metadata.create_all(bind=engine)


def delete_tables():
    """Delete all tables in the database."""
    Base.metadata.drop_all(bind=engine)

# app/db/session.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

ARTICLES_DB_URI = "postgresql+psycopg://user:pwd@host:5432/articles_db"
DEALS_DB_URI    = "postgresql+psycopg://user:pwd@host:5432/deals_db"

engine_articles = create_engine(ARTICLES_DB_URI, pool_pre_ping=True)
engine_deals    = create_engine(DEALS_DB_URI,    pool_pre_ping=True)

SessionArticles = sessionmaker(bind=engine_articles, autoflush=False, autocommit=False)
SessionDeals    = sessionmaker(bind=engine_deals,    autoflush=False, autocommit=False)
