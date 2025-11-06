from app.utils import clean  
from statistics import fmean, median
from app.db.session import Session
from app.models.deal import Deal
from app.models.article import Article
from app.db.session import SessionDeals
from collections import Counter
from typing import List,Any, Optional
from typing import Any, Optional
from datetime import date, datetime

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


def aggregate_list(
    list_by_source: dict[str, list[str]],
    method: str = "union",
    top_n: int = 3
) -> List[str]:
    """
    Agrège des listes à partir d'un dict {source: liste}.
      - union: union brute
      - intersection: intersection brute
      - most_common: top-N des éléments les plus fréquents
    Retourne une liste avec ordre déterministe.
    """
    if method not in {"union", "intersection", "most_common"}:
        raise ValueError(f"Unknown list aggregation method: {method}")

    if method == "union":
        bag = set()
        for lst in list_by_source.values():
            bag.update(x for x in (lst or []) if x)
        return sorted(bag)

    if method == "intersection":
        lists = [set(lst or []) for lst in list_by_source.values()]
        if not lists:
            return []
        inter = set.intersection(*lists) if lists else set()
        return sorted(inter)

    # most_common
    counter = Counter()
    for lst in list_by_source.values():
        counter.update(x for x in (lst or []) if x)
    if not counter:
        return []
    ranked = sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))
    top = min(top_n, len(ranked))
    return [item for item, _ in ranked[:top]]


def aggregate_date(date_by_source: dict[str, date], method: str = "min") -> Optional[date]:
    """
    Agrège des dates (date uniquement, pas de str/datetime) :
      - min (par défaut) : la plus ancienne
      - max : la plus récente
      - median : la médiane temporelle
      - mode_recent : la valeur la plus fréquente; tie-break = plus récente
    """
    dates = [d for d in date_by_source.values() if d is not None]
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
        deal.deal_date = date_agg
    else:
        deal.deal_date = None

    return deal