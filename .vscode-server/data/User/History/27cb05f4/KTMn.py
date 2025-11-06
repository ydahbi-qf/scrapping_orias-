from src.schemas.article import Article
from src.models.deal import Deal
from src.aggregation import aggregate_deal_fields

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

    fields = [
        "deal_type",
        "deal_date",
        "sector",
        "amount",
        "valuation",
        "revenue",
        "investors",
        "vendors",
        "advisors",
    ]

    for field in fields:
        value = getattr(article, field, None)
        if value is not None:
            add_source_value(deal, field, source, value)

    # Add source tracking
    add_source_value(deal, "article_ids", source, article.url)


def update_existing_deal(deal: Deal, article: Article) -> Deal:
    """ 
    Met à jour un objet Deal existant avec les informations d'un nouvel Article.
    Agrège les informations et met à jour les champs par source.
    """

    # 1) Update per-source fields
    add_from_article(deal, article)

    # 2) Recalculate aggregated fields
    aggregate_deal_fields(deal)
    return aggregate_deal_fields(deal)

    