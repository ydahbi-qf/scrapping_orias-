from typing import Optional, Tuple, List, Generator
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import Session
from app.db.session import SessionArticles
from datetime import date
from pydantic import TypeAdapter
from app.models.article import Article as ArticleORM
from app.schemas.article import Article as ArticleDTO

def fetch_article_batch(
    session: Session,
    last_cursor: Optional[Tuple[Optional[date], int]] = None,
    batch_size: int = 500,
) -> List[ArticleDTO]:
    """
    Keyset pagination (deal_date NULLS FIRST, id ASC).
    - last_cursor = (last_date, last_id)
    - tri: deal_date ASC NULLS FIRST, id ASC
    Retourne une liste d'objets Pydantic (ArticleDTO).
    """
    stmt = select(ArticleORM)

    if last_cursor is not None:
        last_date, last_id = last_cursor
        stmt = stmt.where(
            or_(
                ArticleORM.deal_date > last_date,
                and_(ArticleORM.deal_date == last_date, ArticleORM.id > last_id),
            )
        )

    stmt = stmt.order_by(
        ArticleORM.deal_date.asc().nullsfirst(),
        ArticleORM.id.asc()
    ).limit(batch_size)

    rows = session.execute(stmt).scalars().all()
    return TypeAdapter(List[ArticleDTO]).validate_python(rows, from_attributes=True)


def stream_articles(
    batch_size: int = 500,
) -> Generator[ArticleDTO, None, None]:
    """
    Générateur: parcourt tous les articles par (date NULLS FIRST, id ASC).
    Reprend là où s'arrête last_cursor.
    """
    cursor: Optional[Tuple[Optional["date"], int]] = None
    while True:
        with SessionArticles() as s:
            batch = fetch_article_batch(s,cursor, batch_size)
        if not batch:
            break
        for a in batch:
            yield a
        
        # Récupère le dernier article du batch pour mettre à jour le curseur
        last = batch[-1]
        cursor = (last.date, last.id)
