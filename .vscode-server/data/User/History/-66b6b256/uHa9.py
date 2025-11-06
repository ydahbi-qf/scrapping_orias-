from app.schemas.deals import Deals
from app.db.session import SessionDeals
from app.models.deals import Deals
def insert_deals_batch(deals_data: list[Deals]) -> None:
    """
    Insert a batch of deals into the database.

    Args:
        deals_data (list[DealsCreate]): A list of DealsCreate objects containing deal data.

    Returns:
        None
    """


