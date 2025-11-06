from app.utils.matching import matching_stmt
from app.models.articles import Article
from app.models.deals import Deal 
from sqlalchemy.orm import Session
from app.utils.utils_deal import create_new_deal, update_existing_deal

from typing import Optional, Tuple, Dict
from datetime import date

def process_articles_in_batches(batch_size: int = 500) -> Dict[str, int]:
    """
    Traite les articles par batch :
    - match → update_existing_deal
    - pas de match → create_new_deal (+ add)
    Commit par batch.
    Retourne des stats.
    """
    cursor: Optional[Tuple[Optional[date], int]] = None
    stats = {"processed": 0, "created": 0, "updated": 0, "batches": 0, "errors": 0}

    while True:
        with SessionArticles() as sa:
            batch = fetch_articles_by_cursor(sa, last_cursor=cursor, limit=batch_size)

        if not batch:
            break

        with SessionDeals() as sd:
            try:
                for article in batch:
                    deal = matching_stmt(sd, article)
                    if not deal:
                        new_deal = create_new_deal(article)
                        sd.add(new_deal)
                        stats["created"] += 1
                    else:
                        update_existing_deal(deal, article)
                        stats["updated"] += 1
                    stats["processed"] += 1

                sd.commit()
            except Exception:
                sd.rollback()
                stats["errors"] += 1
                raise

        last = batch[-1]
        cursor = (last.date, last.id)
        stats["batches"] += 1

    return stats



