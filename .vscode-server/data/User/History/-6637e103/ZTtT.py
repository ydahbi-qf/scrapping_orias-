from app.models.deals import Deals
from app.models.articles import Article
from sqlalchemy import select, and_, func, text
from app.config import config
from app.db.session import SessionDeals

def matching_stmt(article: Article) -> list[Deals]:
    """
    Retourne un SELECT(Deals) pour les deals dont :
      - la société cible = celle de l'article
      - la date du deal est dans ± slack_days autour de article.deal_date
    """
    stmt = (
        select(Deals)
        .where(Deals.target_company == article.target_company)
    )

    if article.deal_date:
        stmt = stmt.where(
            and_(
                Deals.deal_date_agg >= article.deal_date - text(f"INTERVAL '{config.SLACK_DAYS} days'"),
                Deals.deal_date_agg <= article.deal_date + text(f"INTERVAL '{config.SLACK_DAYS} days'")
            )
        )

        
    return SessionDeals().execute(stmt).scalars().all()

