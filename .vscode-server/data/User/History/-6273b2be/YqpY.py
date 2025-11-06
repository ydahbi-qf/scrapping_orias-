from __future__ import annotations
from typing import Mapping, Iterable, Any, List, Dict, Optional, Tuple
from statistics import fmean, median
from decimal import Decimal
from datetime import date, datetime
import unicodedata, re

# -----------------------
# Helpers génériques
# -----------------------

def _to_float(x: Any) -> Optional[float]:
    if x is None:
        return None
    if isinstance(x, float):
        return x
    if isinstance(x, (int,)):
        return float(x)
    if isinstance(x, Decimal):
        return float(x)
    if isinstance(x, str):
        sx = x.strip().replace(" ", "")
        # accepte "1_000_000" ou "1,23" -> 1.23
        sx = sx.replace("_", "").replace(",", ".")
        try:
            return float(sx)
        except ValueError:
            return None
    return None

def _strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))

WS = re.compile(r"\s+")
PUNCT = re.compile(r"[^\w\s&-]")  # conserve & et -
LEGAL_SUFFIXES = {"sa","sas","sasu","sarl","eurl","inc","ltd","llc","gmbh","plc","spa","bv","nv","ag","oy"}

def normalize_name(x: str) -> str:
    s = _strip_accents((x or "").lower())
    s = PUNCT.sub(" ", s).replace("&", " and ")
    toks = WS.sub(" ", s).strip().split()
    while toks and toks[-1] in LEGAL_SUFFIXES:
        toks.pop()
    return " ".join(toks)

def clean_numeric(iterable: Iterable[Any]) -> List[float]:
    out: List[float] = []
    for v in iterable:
        fv = _to_float(v)
        if fv is not None:
            out.append(fv)
    return out

def _to_date(x: Any) -> Optional[date]:
    if x is None:
        return None
    if isinstance(x, date) and not isinstance(x, datetime):
        return x
    if isinstance(x, datetime):
        return x.date()
    if isinstance(x, str):
        s = x.strip()
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"):
            try:
                return datetime.strptime(s, fmt).date()
            except ValueError:
                continue
        return None
    return None

def clean_dates(iterable: Iterable[Any]) -> List[date]:
    out: List[date] = []
    for v in iterable:
        dv = _to_date(v)
        if dv is not None:
            out.append(dv)
    return out

# -----------------------
# Agrégations
# -----------------------

def aggregate_numeric(value_by_source: Mapping[str, Any], method: str = "median") -> Optional[float]:
    """
    Agrège des valeurs numériques: max|min|mean|median
    - Gère Decimal / str / int -> float
    """
    values = clean_numeric(value_by_source.values())
    if not values:
        return None
    if method == "max":
        return max(values)
    if method == "min":
        return min(values)
    if method == "mean":
        return fmean(values)
    if method == "median":
        return float(median(values))
    raise ValueError(f"Unknown numeric aggregation method: {method}")

from collections import Counter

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

# -----------------------
# Agrégation complète d'un deal (exemple)
# -----------------------

def compute_aggregation_from_sources(src: Dict[str, Any]) -> Dict[str, Any]:
    """
    src: dict contenant les champs *_by_source, ex:
      {
        "amount_by_source": {"art1": "400000000", "art2": 420000000},
        "valuation_by_source": {...},
        "investors_by_source": {"art1": ["BNP","Bpifrance"], "art2": ["BNP","Kepler"]},
        "vendors_by_source": {...},
        "advisors_by_source": {...},
        "deal_date_by_source": {"art1": "2025-09-12", "art2": "2025-09-14"},
        "currency_by_source": {"art1":"EUR", "art2":"EUR"},
      }
    Retourne les champs canoniques agrégés.
    """
    amount = aggregate_numeric(src.get("amount_by_source", {}), method="median")
    valuation = aggregate_numeric(src.get("valuation_by_source", {}), method="median")
    # currency: majority vote simple
    currency_counts = Counter(
        v for v in (src.get("currency_by_source") or {}).values() if v
    )
    currency = None
    if currency_counts:
        top = sorted(currency_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        currency = top[0][0]

    investors = aggregate_list(src.get("investors_by_source", {}), method="most_common", top_n=3)
    vendors   = aggregate_list(src.get("vendors_by_source", {}), method="most_common", top_n=3)
    advisors  = aggregate_list(src.get("advisors_by_source", {}), method="most_common", top_n=3)

    # date canonique = médiane (plus robuste que min/max)
    deal_date = aggregate_date(src.get("deal_date_by_source", {}), method="median")

    return {
        "amount": amount,
        "valuation": valuation,
        "currency": currency,
        "investors": investors,
        "vendors": vendors,
        "advisors": advisors,
        "deal_date": deal_date,
    }
