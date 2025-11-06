from app.utils import clean  
from statistics import fmean, median
from app.db.session import Session
from app.models.deal import Deal
from app.models.article import Article
from app.db.session import SessionDeals
from collections import Counter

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
    raise ValueError(f"Unknown numeric aggregation method: {method}")

def aggregate_list(list_by_source:dict, method: str, top_n) -> list[str]:
    """Agrège des listes: 
      - union: union normalisée
      - intersection: intersection normalisée
      - most_common: top-N des éléments les plus fréquents (normalisés)
    Retourne une liste avec ordre déterministe.
    """
    if method not in {"union","intersection","most_common"}:
    raise ValueError(f"Unknown list aggregation method: {method}")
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
            
    return list(aggregated)


def aggregate_date(date_by_source:dict) -> str | None:
    """Aggregate dates from different sources using the specified method."""
    dates = clean(date_by_source.values())
    if not dates:
        return None
    return min(dates)




def aggregate_list(
    list_by_source: Mapping[str, Iterable[str]],
    method: str = "union",
    top_n: int = 3
) -> List[str]:
    """
    Agrège des listes: 
      - union: union normalisée
      - intersection: intersection normalisée
      - most_common: top-N des éléments les plus fréquents (normalisés)
    Retourne une liste avec ordre déterministe.
    """
    if method not in {"union","intersection","most_common"}:
        raise ValueError(f"Unknown list aggregation method: {method}")

    if method == "union":
        bag = set()
        for lst in list_by_source.values():
            bag.update(normalize_name(x) for x in (lst or []) if x)
        return sorted(bag)

    if method == "intersection":
        lists = [set(normalize_name(x) for x in (lst or []) if x) for lst in list_by_source.values()]
        if not lists:
            return []
        inter = set.intersection(*lists) if lists else set()
        return sorted(inter)

    # most_common
    counter = Counter()
    for lst in list_by_source.values():
        counter.update(normalize_name(x) for x in (lst or []) if x)
    if not counter:
        return []
    # tri stable: (-count, nom) pour déterminisme
    ranked = sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))
    return [item for item, _ in ranked[:top_n]]

def aggregate_date(date_by_source: Mapping[str, Any], method: str = "min") -> Optional[date]:
    """
    Agrège des dates (str/date/datetime acceptés) :
      - min (par défaut) : la plus ancienne
      - max : la plus récente
      - median : la médiane temporelle
      - mode_recent : la valeur la plus fréquente; tie-break = plus récente
    """
    dates = clean_dates(date_by_source.values())
    if not dates:
        return None
    dates.sort()
    if method == "min":
        return dates[0]
    if method == "max":
        return dates[-1]
    if method == "median":
        n = len(dates)
        mid = n // 2
        return dates[mid] if n % 2 else dates[mid - 1]
    if method == "mode_recent":
        c = Counter(dates).most_common()
        top_freq = c[0][1]
        candidates = [d for d, cnt in c if cnt == top_freq]
        return max(candidates)
    raise ValueError(f"Unknown date aggregation method: {method}")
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