from app.models.deals import Deals


def matching(Article):
    stmt = seelct(Deals)
    target_company = Article.target_company
    date = Article.deal_date
    stmt = seelct(Deals).where(Deals.target_company == target_company)

    pass

