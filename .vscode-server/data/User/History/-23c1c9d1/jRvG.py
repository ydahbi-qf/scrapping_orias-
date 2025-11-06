from app.models.deals import Deal
from app.models.articles import Article
from sqlalchemy import select, and_, func, text
from app.config import config
from app.db.session import SessionDeals

def matching_stmt(Session,article: Article) -> Deal | None:
    """
    Retourne le deal candidat le plus pertinent :
      - même target_company
      - date dans ± slack_days autour de article.deal_date
    Si aucun deal trouvé → None.
    Si plusieurs deals matchent, on garde celui avec la date la plus proche.
    """
    stmt = (
        select(Deal)
        .where(Deal.target_company == article.target_company)
    )

    if article.deal_date:
        stmt = stmt.where(
            and_(
                Deal.deal_date_agg >= article.deal_date - text(f"INTERVAL '{config.SLACK_DAYS} days'"),
                Deal.deal_date_agg <= article.deal_date + text(f"INTERVAL '{config.SLACK_DAYS} days'")
            )
        )

    with SessionDeals() as s:
        deals = s.execute(stmt).scalars().all()

    if not deals:
        return None

    if len(deals) == 1:
        return deals[0]

    # Plusieurs deals → garder celui avec la date la plus proche
    deals.sort(
        key=lambda d: abs((d.deal_date_agg - article.deal_date).days)
        if d.deal_date_agg and article.deal_date
        else float("inf")
    )
    return deals[0]


