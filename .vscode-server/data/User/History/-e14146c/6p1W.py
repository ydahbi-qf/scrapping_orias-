from app.utils.matching import matching_stmt
from app.schemas.deals import DealCreate
def process_one_article(article):
    deals_matched = matching_stmt(article)

    if deals_matched is None:
        # Créer un nouveau deal
        



