from app.models.articles import Article
from app.db.session import SessionArticles

def get_articles(
    page_number: int,
    page_size: int,
) -> list[Article]:
    """Get a page of articles from the database."""
    stmt = select(Article).offset(page_number * page_size).limit(page_size)
    session = SessionArticles()
    try:
        return session.execute(stmt).scalars().all()
    finally:
        session.close()

