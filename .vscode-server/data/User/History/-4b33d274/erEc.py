from app.utils.utils_aggr import clean  
from statistics import fmean, median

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

def aggregate_date(date_by_source:dict, method: str) -> str | None:
    """Aggregate dates from different sources using the specified method."""
    dates = clean(date_by_source.values())
    if not dates:
        return None
    if method == "max":
        return max(dates)
    if method == "min":
        return min(dates)
    if method in ["mean", "median"]:
        raise NotImplementedError(f"Method '{method}' not implemented for date aggregation.")
        

