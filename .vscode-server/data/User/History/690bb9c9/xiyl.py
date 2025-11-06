# pagination.py
from typing import Optional, Tuple, List
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import Session
from datetime import date as DateType
from app.db.session import SessionArticles
from app.models.articles import Article
from collections.abc import Generator
# Article = ton modèle ORM de la base externe
# SessionArticles = session factory vers la base Articles

def fetch_articles_by_date_keyset(
    session: Session,
    date_from: DateType,
    last_cursor: Optional[Tuple[DateType, int]] = None,
    limit: int = 500,
) -> List[Article]:
    """
    Keyset pagination (date, id):
      - filtre: Article.date >= date_from
      - curseur: (last_date, last_id)
      - tri:    date ASC, id ASC
    """
    stmt = select(Article).where(Article.date >= date_from)

    if last_cursor is not None:
        last_date, last_id = last_cursor
        stmt = stmt.where(
            or_(
                Article.date > last_date,
                and_(Article.date == last_date, Article.id > last_id),
            )
        )

    stmt = stmt.order_by(Article.date.asc(), Article.id.asc()).limit(limit)
    return session.execute(stmt).scalars().all()


def iter_articles_from_date(
    date_from: DateType,
    batch_size: int = 500,
)-> Generator[Article, None, None]:
    """
    Générateur qui retourne tous les articles depuis date_from
    en parcourant par (date, id) croissants.
    """
    cursor: Optional[Tuple[DateType, int]] = None
    while True:
        with SessionArticles() as s:
            batch = fetch_articles_by_date_keyset(
                s, date_from=date_from, last_cursor=cursor, limit=batch_size
            )
        if not batch:
            break
        # yield un par un (ou tout le batch si tu préfères)
        for a in batch:
            yield a
        # avance le curseur au dernier élément
        last = batch[-1]
        cursor = (last.date, last.id)
