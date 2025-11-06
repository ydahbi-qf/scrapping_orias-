from app.models.deals import Deals
from app.models.articles import Article
from sqlalchemy import select
from sqlalchemy import select, and_, func, text
from app.config as config

def matching_stmt(article, slack_days: int = 30):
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
                Deals.deal_date_agg >= article.deal_date - text(f"INTERVAL '{config.slack_days} days'"),
                Deals.deal_date_agg <= article.deal_date + text(f"INTERVAL '{config.slack_days} days'")
            )
        )

    return stmt
