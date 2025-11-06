from app.utils.matching import matching_stmt
from app.models.articles import Article
from app.models.deals import Deal 
from app.db.session import SessionDeals

def create_new_deal(article: Article) -> Deal:
    deal = Deal(
            target_company=article.target_company,
            deal_date_agg=article.deal_date,
            deal_type_agg=article.deal_type,
            sector_agg=article.sector,
            investors_agg=article.investors,
            vendors_agg=article.vendors,
            advisors_agg=article.advisors,
            revenue_agg=article.revenue_ca,
            valuation_agg=article.valuation,
            amount_agg=article.amount,
            deal_type_by_source={article.source: article.deal_type} if article.deal_type else {},
            revenue_ca_by_source={article.source: float(article.revenue_ca)} if article.revenue_ca else {},
            valuation_by_source={article.source: float(article.valuation)} if article.valuation else {},
            amount_by_source={article.source: float(article.amount)} if article.amount else {},
            investors_by_source={article.source: article.investors} if article.investors else {},
            vendors_by_source={article.source: article.vendors} if article.vendors else {},
            advisors_by_source={article.source: article.advisors} if article.advisors else {},
            deal_date_by_source={article.source: str(article.deal_date)} if article.deal_date else {},
            sector_by_source={article.source: article.sector} if article.sector else {},
            article_ids={article.source: article.id}
        )
    return deal


def update_existing_deal(deal: Deal, article: Article) -> Deal:
    # Update deal with new article information
    if article.deal_type:
        deal.deal_type_by_source[article.source] = article.deal_type
    if article.revenue_ca:
        deal.revenue_ca_by_source[article.source] = float(article.revenue_ca)
    if article.valuation:
        deal.valuation_by_source[article.source] = float(article.valuation)
    if article.amount:
        deal.amount_by_source[article.source] = float(article.amount)
    if article.investors:
        deal.investors_by_source[article.source] = article.investors
    if article.vendors:
        deal.vendors_by_source[article.source] = article.vendors
    if article.advisors:
        deal.advisors_by_source[article.source] = article.advisors
    if article.deal_date:
        deal.deal_date_by_source[article.source] = str(article.deal_date)
    if article.sector:
        deal.sector_by_source[article.source] = article.sector
    # Update source tracking
    deal.article_ids[article.source] = article.id

    # Update agregation fields
    
    return deal


def process_one_article(Session: SessionDeals ,article):
    deals_matched = matching_stmt(article)

    if deals_matched is None:
        # Créer un nouveau deal
        deal = Deal(
                target_company=article.target_company,
                deal_date_agg=article.deal_date,
                deal_type_agg=article.deal_type,
                sector_agg=article.sector,
                investors_agg=article.investors,
                vendors_agg=article.vendors,
                advisors_agg=article.advisors,
                revenue_agg=article.revenue_ca,
                valuation_agg=article.valuation,
                amount_agg=article.amount,
                deal_type_by_source={article.source: article.deal_type} if article.deal_type else {},
                revenue_ca_by_source={article.source: float(article.revenue_ca)} if article.revenue_ca else {},
                valuation_by_source={article.source: float(article.valuation)} if article.valuation else {},
                amount_by_source={article.source: float(article.amount)} if article.amount else {},
                investors_by_source={article.source: article.investors} if article.investors else {},
                vendors_by_source={article.source: article.vendors} if article.vendors else {},
                advisors_by_source={article.source: article.advisors} if article.advisors else {},
                deal_date_by_source={article.source: str(article.deal_date)} if article.deal_date else {},
                sector_by_source={article.source: article.sector} if article.sector else {},
                article_ids={article.source: article.id}
            )

    else:

        


