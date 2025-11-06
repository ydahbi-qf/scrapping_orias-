from app.models.deals import Deals
from app.models.articles import Article
from sqlalchemy import select

from sqlalchemy import select, and_, func, text

def matching(article: Article):
    """Find potential matching deals for a given article based on target company and deal date proximity (±30 jours)."""
    target_company = article.target_company
    date = article.deal_date

    stmt = (
        select(Deals)
        .where(Deals.target_company == target_company)
        .where(
            and_(
                Deals.deal_date_agg >= date - text("INTERVAL '30 days'"),
                Deals.deal_date_agg <= date + text("INTERVAL '30 days'")
            )
        )
    )
    return stmt
