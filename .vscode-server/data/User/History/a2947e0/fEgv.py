from app.utils import clean  
from statistics import fmean, median
from app.db.session import Session
from app.models.deal import Deal
from app.models.article import Article
from app.db.session import SessionDeals

# Rules of aggregation
def aggregate_numeric(value_by_source:dict, method: str) -> float | None:
    """Remove None values from an iterable."""
    value  = clean(value_by_source.values())
    if not value:
        return None
    if method == "max":
        return max(value)
    if method == "min":
        return min(value)
    if method == "mean":
        return fmean(value) 
    if method == "median":
        return median(value)


def aggregate_list(list_by_source:dict, method: str) -> list:
    """Aggregate lists from different sources into a unique list of unique items."""
    aggregated = set()
    if method == "union":
        for lst in list_by_source.values():
            aggregated.update(lst)
    
    if method == "intersection":
        lists = list(list_by_source.values())
        if not lists:
            return []
        aggregated = set(lists[0])
        for lst in lists[1:]:
            aggregated.intersection_update(lst)
    
    if method == "most_common":
        from collections import Counter
        counter = Counter()
        for lst in list_by_source.values():
            counter.update(lst)
        if not counter:
            return []
        max_count = max(counter.values())
        aggregated = {item for item, count in counter.items() if count == max_count}
        
    return list(aggregated)


def aggregate_date(date_by_source:dict) -> str | None:
    """Aggregate dates from different sources using the specified method."""
    dates = clean(date_by_source.values())
    if not dates:
        return None
    return min(dates)


# Main function to aggregate all fields of a deal
def compute_agregation(deal: Deal) -> Deal:
    """Recompute the canonical snapshot of a deal based on its sources."""
    if not deal:
        raise ValueError("Deal object is required")
    
    # Aggregate numeric values
    deal.revenue_ca = aggregate_numeric(deal.revenue_ca_by_source, method="mean")
    deal.valuation  = aggregate_numeric(deal.valuation_by_source, method="mean")
    deal.amount     = aggregate_numeric(deal.amount_by_source, method="mean")

    # Aggregate lists
    deal.investors  = aggregate_list(deal.investors_by_source)
    deal.advisors   = aggregate_list(deal.advisors_by_source)

    # Aggregate dates
    date_agg = aggregate_date(deal.deal_date_by_source)
    if date_agg:
        deal.deal_date_min = date_agg
    else:
        deal.deal_date_min = None

    return deal