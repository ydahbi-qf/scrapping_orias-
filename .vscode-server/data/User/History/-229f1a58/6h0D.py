from statistics import fmean, median

def clean(values):
    xs = []
    for v in values:
        if v is None: 
            continue
        if isinstance(v, str):
            v = v.replace(",", "").strip()
        else:
            v
        xs.append(v)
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
