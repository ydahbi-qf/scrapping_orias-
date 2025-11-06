from app.utils.utils_aggr import clean  

def aggregate_numeric(value_by_source:dict, ):
    """Remove None values from an iterable."""
    return [v for v in values if v is not None]

