from app.models.deal import Deal
from app.models.article import Article

from app.config import config
from app.db.session import SessionDeals

from __future__ import annotations

from datetime import timedelta
from typing import Optional

from sqlalchemy import and_, func, select, bindparam
from sqlalchemy.orm import Session

def match_article_to_deal(session: Session, article: Article) -> Optional[Deal]:
    """
    Retourne le deal candidat le plus pertinent (même target_company, date dans ± SLACK_DAYS),
    trié par différence absolue à la date de l'article. None si aucun candidat.
    Return ORM object (Deal) or None.
    """
    if not getattr(article, "target_company", None) or not getattr(article, "deal_date", None):
        return None

    date_min = article.deal_date - timedelta(days=int(config.SLACK_DAYS))
    date_max = article.deal_date + timedelta(days=int(config.SLACK_DAYS))

    stmt = (
        select(Deal)
        .where(
            and_(
                Deal.target_company == article.target_company,
                Deal.deal_date_agg.is_not(None),
                Deal.deal_date_agg >= date_min,
                Deal.deal_date_agg <= date_max,
            )
        )
        .order_by(
            func.abs(
                func.extract(
                    "epoch",
                    Deal.deal_date_agg - bindparam("article_date", article.deal_date),
                )
            ).asc()
        )
        .limit(1)
    )

    return session.execute(stmt).scalars().first()



