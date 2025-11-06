from app.utils.utils_aggr import clean  
from statistics import fmean, median
from db.session import Session
from models.deals import Deal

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


def aggregate_list(list_by_source:dict) -> list:
    """Aggregate lists from different sources into a unique list of unique items."""
    aggregated = set()
    for lst in list_by_source.values():
        aggregated.update(lst)
    return list(aggregated)


def aggregate_date(date_by_source:dict) -> str | None:
    """Aggregate dates from different sources using the specified method."""
    dates = clean(date_by_source.values())
    if not dates:
        return None
    return min(dates), max(dates)

    

def recompute_snapshot(db: Session, id_deal: int):
    """Recompute the canonical snapshot of a deal based on its sources."""
    deal = db.query(Deal).filter(Deal.id == id_deal).first()
    if not deal:
        return None

    # Aggregate numeric values
    deal.revenue_ca = aggregate_numeric(deal.revenue_ca_by_source, method="max")
    deal.valuation  = aggregate_numeric(deal.valuation_by_source, method="max")
    deal.amount     = aggregate_numeric(deal.amount_by_source, method="max")
    deal.currency   = aggregate_numeric(deal.currency_by_source, method="max")

    # Aggregate lists
    deal.investors  = aggregate_list(deal.investors_by_source)
    deal.advisors   = aggregate_list(deal.advisors_by_source)

    # Aggregate dates
    date_agg = aggregate_date(deal.deal_date_by_source)
    if date_agg:
        deal.deal_date_min, deal.deal_date_max = date_agg
    else:
        deal.deal_date_min, deal.deal_date_max = None, None

    db.commit()
    db.refresh(deal)
    return deal