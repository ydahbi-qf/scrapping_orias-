from app.utils.utils_aggregation import aggregate_list, aggregate_numeric, aggregate_date
from app.schemas.deal import DealDTO

def compute_agregation(deal: Deal) -> Deal:
    """Recompute the canonical snapshot of a deal based on its sources."""
    if not deal:
        raise ValueError("Deal object is required")
    
    # Aggregate numeric values
    deal.revenue_ca = aggregate_numeric(deal.revenue_ca_by_source, method="mean")
    deal.valuation  = aggregate_numeric(deal.valuation_by_source, method="mean")
    deal.amount     = aggregate_numeric(deal.amount_by_source, method="mean")

    # Aggregate lists
    deal.investors  = aggregate_list(deal.investors_by_source,method="top_n", top_n=5)
    deal.advisors   = aggregate_list(deal.advisors_by_source,method="top_n", top_n=5)
    deal.vendors    = aggregate_list(deal.vendors_by_source,method="top_n", top_n=5)
    deal.sector_agg = aggregate_list(deal.sector_by_source, method="mode_recent", top_n=1)[0] if deal.sector_by_source else None
    deal.deal_type_agg = aggregate_list(deal.deal_type_by_source, method="mode_recent", top_n=1)[0] if deal.deal_type_by_source else None

    # Aggregate dates
    date_agg = aggregate_date(deal.deal_date_by_source, method="mode_recent")
    if date_agg:
        deal.deal_date = date_agg
    else:
        deal.deal_date = None

    return deal