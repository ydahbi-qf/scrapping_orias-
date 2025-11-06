from typing import Optional, Tuple, List, Generator
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import Session
from app.db.session import SessionArticles
from app.models.article import Article
from app.models.article import Article
from datetime import date


def fetch_articles_by_cursor(
    session: Session,
    last_cursor: Optional[Tuple[Optional[date], int]] = None,
    batch_size: int = 500,
) -> List[Article]:
    """
    Keyset pagination (date NULLS FIRST, id ASC).
    - last_cursor = (last_date, last_id)
    - tri: date ASC NULLS FIRST, id ASC
    """
    stmt = select(Article)

    if last_cursor is not None:
        last_date, last_id = last_cursor
        stmt = stmt.where(
            or_(
                Article.date > last_date,
                and_(Article.date == last_date, Article.id > last_id),
                # si last_date est None, tu peux décider de tout baser sur l'id
            )
        )

    stmt = stmt.order_by(Article.date.asc().nullsfirst(), Article.id.asc()).limit(batch_size)
    artciles = session.execute(stmt).scalars().all()
    return session.execute(stmt).scalars().all()


def iter_articles_from_cursor(
    batch_size: int = 500,
) -> Generator[Article, None, None]:
    """
    Générateur: parcourt tous les articles par (date NULLS FIRST, id ASC).
    Reprend là où s'arrête last_cursor.
    """
    cursor: Optional[Tuple[Optional["date"], int]] = None
    while True:
        with SessionArticles() as s:
            batch = fetch_articles_by_cursor(s, last_cursor=cursor, limit=batch_size)
        if not batch:
            break
        for a in batch:
            yield a
        
        # Récupère le dernier article du batch pour mettre à jour le curseur
        last = batch[-1]
        cursor = (last.date, last.id)
