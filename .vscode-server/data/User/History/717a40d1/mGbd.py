import logging
from typing import Optional, Tuple, Dict
from datetime import date
from src.db.session import SessionArticles, SessionDeals
from src.article_repo import get_articles 
from src.utils.utils_deals import create_new_deal,update_existing_deal
from src.matching import match_article_to_deal

logger = logging.getLogger(__name__)

def main():
    total_articles = 0
    new_deals = 0
    updated_deals = 0

    with SessionArticles() as article_session, SessionDeals() as deal_session:
        for article in get_articles(batch_size=500):
            total_articles += 1
            try:
                deal = match_article_to_deal(deal_session, article)
                if deal:
                    update_existing_deal(deal, article)
                    updated_deals += 1
                else:
                    create_new_deal(deal, article)
                    new_deals += 1

                deal_session.commit()

                if total_articles % 100 == 0:
                    logger.info(f"Processed {total_articles} articles: {new_deals} new deals, {updated_deals} updated deals.")

            except Exception:
                deal_session.rollback()
                logger.exception("Error processing article %s", getattr(article, "id", "<unknown>"))

        deal_session.commit()