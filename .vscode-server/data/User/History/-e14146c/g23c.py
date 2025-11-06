import logging
from typing import Optional, Tuple, Dict
from datetime import date
from app.db.session import SessionArticles, SessionDeals
from app.utils.service.article_repo import stream_article
from app.utils.utils_deal import create_new_deal, update_existing_deal
from app.service.matching import matching_stmt

logger = logging.getLogger(__name__)

def update_deals_from_articles(batch_size: int = 500) -> Dict[str, int]:
    """
    Traite les articles par batch :
    - match → update_existing_deal
    - pas de match → create_new_deal (+ add)
    Flush périodique pour gros volumes, commit par batch.
    Retourne des stats.
    """
    cursor: Optional[Tuple[Optional[date], int]] = None
    stats = {"processed": 0, "created": 0, "updated": 0, "batches": 0, "errors": 0}

    while True:
        with SessionArticles() as sa:
            batch = stream_article(sa, cursor, batch_size)

        if not batch:
            logger.info("✅ Plus aucun article à traiter.")
            break

        session = SessionDeals()

        try: 
            session.begin()
        except Exception as e:
            stats["errors"] += 1
            logger.error(" Impossible de démarrer une transaction pour le batch %d : %s", stats["batches"] + 1, e)
            raise
        try :
            for article in batch:
                deal_info = matching_stmt(session, article)
                if not deal_info:
                    new_deal = create_new_deal(article)
                    stats["created"] += 1
        with SessionDeals() as sd:
            try:
                for i, article in enumerate(batch, start=1):
                    deal = matching_stmt(sd, article)
                    if not deal:
                        new_deal = create_new_deal(article)
                        sd.add(new_deal)
                        stats["created"] += 1
                    else:
                        update_existing_deal(deal, article)
                        stats["updated"] += 1
                    stats["processed"] += 1

                    if i % 1000 == 0:
                        sd.flush()
                        logger.debug("🔄 Flush intermédiaire après %d articles dans ce batch.", i)

                sd.commit()
                logger.info(
                    "📦 Batch %d traité → %d articles (créés=%d, mis à jour=%d, total=%d)",
                    stats["batches"] + 1,
                    len(batch),
                    stats["created"],
                    stats["updated"],
                    stats["processed"],
                )
            except Exception as e:
                sd.rollback()
                stats["errors"] += 1
                logger.error("❌ Erreur dans le batch %d : %s", stats["batches"] + 1, e)
                raise

        last = batch[-1]
        cursor = (last.date, last.id)
        stats["batches"] += 1

    logger.info("🏁 Terminé : %s", stats)
    return stats

