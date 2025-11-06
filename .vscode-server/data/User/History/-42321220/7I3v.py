
from app.utils.matching import matching_stmt
from app.models.article import Article
from app.db.session import SessionDeals
from .utils_aggregation import compute_agregation
from app.models.deal import Deal
from app.schemas.deal import Deal as DealDTO

def create_new_deal(article: Article) -> Deal:
    """
    Crée un nouvel objet Deal à partir des informations d'un Article,
    en remplissant les champs agrégés et les champs par source.
    """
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
    deal = compute_agregation(deal=deal)
    
    return deal


def make_deal_dto_from_match(info_deal_match: dict, article: "Article") -> "DealDTO":
    """Construit un DealDTO en ajoutant les valeurs issues de l'article aux infos extraites."""
    src = article.source

    deal_date_by_source = dict(info_deal_match.get("deal_date_by_source") or {})
    sector_by_source    = dict(info_deal_match.get("sector_by_source") or {})
    deal_type_by_source = dict(info_deal_match.get("deal_type_by_source") or {})
    amount_by_source    = dict(info_deal_match.get("amount_by_source") or {})
    valuation_by_source = dict(info_deal_match.get("valuation_by_source") or {})
    revenue_by_source   = dict(info_deal_match.get("revenue_by_source") or {})
    investors_by_source = dict(info_deal_match.get("investors_by_source") or {})
    vendors_by_source   = dict(info_deal_match.get("vendors_by_source") or {})
    advisors_by_source  = dict(info_deal_match.get("advisors_by_source") or {})
    article_ids         = dict(info_deal_match.get("article_ids") or {})

    if article.deal_date:
        deal_date_by_source[src] = article.deal_date.isoformat()
    if article.sector:
        sector_by_source[src] = article.sector
    if getattr(article, "deal_type", None):
        deal_type_by_source[src] = article.deal_type
    if getattr(article, "amount", None) is not None:
        amount_by_source[src] = float(article.amount)
    if getattr(article, "valuation", None) is not None:
        valuation_by_source[src] = float(article.valuation)
    if getattr(article, "revenue_ca", None) is not None:
        revenue_by_source[src] = float(article.revenue_ca)
    if getattr(article, "investors", None):
        investors_by_source[src] = article.investors
    if getattr(article, "vendors", None):
        vendors_by_source[src] = article.vendors
    if getattr(article, "advisors", None):
        advisors_by_source[src] = article.advisors
    if getattr(article, "id", None) is not None:
        article_ids[src] = article.id

    return DealDTO(
        id=info_deal_match["id"],
        target_company=info_deal_match["target_company"],
        deal_date_by_source=deal_date_by_source,
        sector_by_source=sector_by_source,
        deal_type_by_source=deal_type_by_source,
        amount_by_source=amount_by_source,
        valuation_by_source=valuation_by_source,
        revenue_by_source=revenue_by_source,
        investors_by_source=investors_by_source,
        vendors_by_source=vendors_by_source,
        advisors_by_source=advisors_by_source,
        article_ids=article_ids,
    )
