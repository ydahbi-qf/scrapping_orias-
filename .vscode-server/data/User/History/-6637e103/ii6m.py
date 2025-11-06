from app.models.deals import Deals
from sqlalchemy import select

def matching(Article):
    stmt = select(Deals)
    target_company = Article.target_company
    date = Article.deal_date
    stmt = select(Deals).where(Deals.target_company == target_company and date - Deals.deal_date_agg <= 30 and date - Deals.deal_date_agg >= -30)

    pass

