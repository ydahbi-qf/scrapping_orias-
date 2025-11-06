from app.models.deal import Deal
from app.models.article import Article

from app.config import config
from app.db.session import SessionDeals

from __future__ import annotations

from datetime import timedelta
from typing import Optional

from sqlalchemy import and_, func, select, bindparam
from sqlalchemy.orm import Session


def matching_stmt(session: Session, article: Article) -> Optional[dict]:
    """
    Retourne un dict avec id + *_by_source pour le deal matché :
      - même target_company
      - date agrégée dans ±SLACK_DAYS autour de article.deal_date
      - trié par écart absolu à la date de l'article

    Retourne None si aucun deal n'est trouvé.
    """
    if not getattr(article, "target_company", None) or not getattr(article, "deal_date", None):
        return None

    dmin = article.deal_date - timedelta(days=int(config.SLACK_DAYS))
    dmax = article.deal_date + timedelta(days=int(config.SLACK_DAYS))

    stmt = (
        select(
            Deal.id,

            Deal.target_company,
            Deal.deal_date_by_source,

            Deal.sector_by_source,
            Deal.deal_type_by_source,

            Deal.amount_by_source,
            Deal.valuation_by_source,
            Deal.revenue_by_source,

            Deal.investors_by_source,
            Deal.vendors_by_source,
            Deal.advisors_by_source,

            Deal.article_ids
        )
        .where(
            and_(
                Deal.target_company == article.target_company,
                Deal.deal_date_agg.is_not(None),
                Deal.deal_date_agg.between(dmin, dmax),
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

    row = session.execute(stmt).first()
    return dict(row._mapping) if row else None


