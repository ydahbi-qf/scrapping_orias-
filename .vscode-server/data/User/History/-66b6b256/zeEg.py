from app.schemas.deals import Deal
from app.db.session import SessionDeals
from app.models.deals import Deal

def insert_new_deals_batch(newdeals_data: list[Deal]) -> None:
    """
    Insert a batch of deals into the database.

    Args:
        deals_data (list[DealsCreate]): A list of DealsCreate objects containing deal data.

    Returns:
        None
    """

    session = SessionDeals()
    try:
        session.add_all([Deal(**deal.dict()) for deal in newdeals_data])
        


