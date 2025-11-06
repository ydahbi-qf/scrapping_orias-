
from app.utils.matching import matching_stmt
from app.models.article import Article
from app.db.session import SessionDeals
from .utils_aggregation import compute_agregation
from app.models.deal import Deal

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

def update_value_by_source(value_by_source: list, source: str, value) -> dict:
    if value is not None:
        value_by_source[source] = value
    return value_by_source

def update_deal_from_article(deal: "Deal", article: "Article") -> None:
    """
    Met à jour un Deal existant avec les infos d'un Article (écrase la valeur par source).
    Modifie l'objet in-place (pas de return).
    """
    # S'assurer que les dicts existent (au cas de données anciennes / migrations)
    if deal.deal_type_by_source is None:   deal.deal_type_by_source = {}
    if deal.revenue_ca_by_source is None:  deal.revenue_ca_by_source = {}
    if deal.valuation_by_source is None:   deal.valuation_by_source = {}
    if deal.amount_by_source is None:      deal.amount_by_source = {}
    if deal.investors_by_source is None:   deal.investors_by_source = {}
    if deal.vendors_by_source is None:     deal.vendors_by_source = {}
    if deal.advisors_by_source is None:    deal.advisors_by_source = {}
    if deal.deal_date_by_source is None:   deal.deal_date_by_source = {}
    if deal.sector_by_source is None:      deal.sector_by_source = {}
    if deal.article_ids is None:           deal.article_ids = {}

    src = article.id

    if getattr(article, "deal_type", None):
        deal.deal_type_by_source.update({src: article.deal_type})
    if getattr(article, "revenue_ca", None) is not None:
        deal.revenue_ca_by_source.update({src: float(article.revenue_ca)})
    if getattr(article, "valuation", None) is not None:
        deal.valuation_by_source.update({src: float(article.valuation)})
    if getattr(article, "amount", None) is not None:
        deal.amount_by_source.update({src: float(article.amount)})
    if getattr(article, "investors", None):
        deal.investors_by_source.update({src: article.investors})
    if getattr(article, "vendors", None):
        deal.vendors_by_source.update({src: article.vendors})
    if getattr(article, "advisors", None):
        deal.advisors_by_source.update({src: article.advisors})
    if getattr(article, "deal_date", None):
        deal.deal_date_by_source.update({src: article.deal_date.isoformat()})
    if getattr(article, "sector", None):
        deal.sector_by_source.update({src: article.sector})

    if getattr(article, "id", None) is not None:
        deal.article_ids.update({src: article.source})

    # Recalcule les champs *_agg si tu as une logique d'agrégation
    if "compute_aggregation" in globals():
        compute_aggregation(deal)
