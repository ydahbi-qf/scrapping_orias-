from app.schemas.article import Article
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


def add_source_value(deal: Deal, field: str, source: str, value) -> None:
    """
    Add a value to a *_by_source JSONB field of a Deal.
    """
    column_name = f"{field}_by_source"
    if not hasattr(deal, column_name):
        raise AttributeError(f"{column_name} does not exist on Deal")

    if value is not None:
        getattr(deal, column_name)[source] = value


def add_from_article(deal: Deal, article: Article) -> None:
    """
    Update a Deal's *_by_source JSONB fields from an Article in one call.
    """
    source = str(article.id)

    # Scalars
    add_source_value(deal, "deal_type", source, getattr(article, "deal_type", None))
    add_source_value(deal, "deal_date", source, getattr(article, "deal_date", None))
    add_source_value(deal, "sector", source, getattr(article, "sector", None))
    add_source_value(deal, "amount", source, getattr(article, "amount", None))
    add_source_value(deal, "valuation", source, getattr(article, "valuation", None))
    add_source_value(deal, "revenue", source, getattr(article, "revenue", None))

    # Lists (dedupe avec dict.fromkeys pour garder l'ordre)
    if getattr(article, "investors", None):
        add_source_value(deal, "investors", source, list(dict.fromkeys(article.investors)))
    if getattr(article, "vendors", None):
        add_source_value(deal, "vendors", source, list(dict.fromkeys(article.vendors)))
    if getattr(article, "advisors", None):
        add_source_value(deal, "advisors", source, list(dict.fromkeys(article.advisors)))

    # Source tracking
    add_source_value(deal, "article_ids", source, article.id)


def update_existing_deal(deal: Deal, article: Article) -> Deal:
    """ 
    Met à jour un objet Deal existant avec les informations d'un nouvel Article.
    Agrège les informations et met à jour les champs par source.
    """

    