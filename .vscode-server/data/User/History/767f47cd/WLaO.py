from src.utils.utils_aggregation import aggregate_list, aggregate_numeric, aggregate_date
from src.models.deal import Deal

def aggregate_deal_fields(deal: Deal) -> Deal:
    """Recompute the canonical snapshot of a deal based on its sources."""
    if not deal:
        raise ValueError("Deal object is required")
    
    # Aggregate numeric values
    deal.revenue_agg = aggregate_numeric(deal.revenue_ca_by_source, method="mean")
    deal.valuation_agg = aggregate_numeric(deal.valuation_by_source, method="mean")
    deal.amount_agg  = aggregate_numeric(deal.amount_by_source, method="mean")

    # Aggregate lists
    deal.investors_agg  = aggregate_list(deal.investors_by_source)
    deal.advisors_agg   = aggregate_list(deal.advisors_by_source)
    deal.vendors_agg    = aggregate_list(deal.vendors_by_source)

    # Aggregate dates
    date_agg = aggregate_date(deal.deal_date_by_source)
    if date_agg:
        deal.deal_date_agg = date_agg
    else:
        deal.deal_date_agg = None

    return deal