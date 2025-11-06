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
        return sum(value) / len(value)
    if method == 

from statistics import fmean, median

def clean(values):
    xs = []
    for v in values:
        if v is None: 
            continue
        if isinstance(v, str):
            v = float(v.replace(",", "").strip())
        xs.append(float(v))
    return xs

def agg(values_by_source: dict, how: str):
    xs = clean(values_by_source.values())
    if not xs:
        return None
    if how == "max":   return max(xs)
    if how == "min":   return min(xs)
    if how == "avg":   return fmean(xs)
    if how == "median":return median(xs)
    raise ValueError("how must be one of: max|min|avg|median")

