import logging
from typing import Optional, Tuple, Dict
from datetime import date
from src.db.session import SessionArticles, SessionDeals
from src.article_repo import get_articles 
from src.utils.utils_deals import create_new_deal,update_existing_deal
from src.matching import match_article_to_deal

logger = logging.getLogger(__name__)

def main():
    stats = {"processed": 0, "created": 0, "updated": 0, "batches": 0, "errors": 0}

    with SessionArticles() as article_session, SessionDeals() as deal_session:
        for article in get_articles(batch_size=500):
            total_articles += 1
            deal = match_article_to_deal(deal_session, article)
            if deal:
                update_existing_deal(deal_session, deal, article)
                updated_deals += 1
            else:
                create_new_deal(deal_session, article)
                new_deals += 1
            if total_articles % 100 == 0:
                logger.info(f"Processed {total_articles} articles: {new_deals} new deals, {updated_deals} updated deals.")
        deal_session.commit()