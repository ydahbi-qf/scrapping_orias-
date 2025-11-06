def numeric_aggregation(value_by_source: dict, type_agg :str) -> float | None:
    """Aggregate numeric values from different sources."""
    if type_agg == "max":
        try:
            return max(float(v) for v in value_by_source.values() if v is not None)
        except ValueError:
            return None
    elif type_agg == "min":
        try:
            return min(float(v) for v in value_by_source.values() if v is not None)
        except ValueError:
            return None
    elif type_agg == "avg":
        try:
            values = [float(v) for v in value_by_source.values() if v is not None]
            return sum(values) / len(values) if values else None
        except ValueError:
            return None
    elif type_agg == "median":
        try:
            values = sorted(float(v) for v in value_by_source.values() if v is not None)
            n = len(values)
            if n == 0:
                return None
            elif n % 2 == 1:
                return values[n // 2]
            else:
                return (values[n // 2 - 1] + values[n // 2]) / 2
        except ValueError:
            return None
    