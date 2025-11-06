from app.schemas.deal import Deal as DealDTO
from typing import Optional, List, Dict, Tuple
from datetime import date
from app.db.session import SessionDeals
from app.service.article_repo import stream_articles
from app.service.matching import matching_stmt
from app.utils.utils_deal import create_new_deal
from app.service.aggreagtion import compute_agregation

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
        batch = stream_articles(cursor, batch_size)

        if not batch:
            logger.info("✅ Plus aucun article à traiter.")
            break
        sd = SessionDeals() 

        for i, article in enumerate(batch, start=1):
            deal = None
            info_deal_match = matching_stmt(sd, article)

            if info_deal_match is None:
                new_deal  = create_new_deal(article)

            else : 
                deal = make_deal_dto(info_deal_match,article)
                deal = compute_agregation(deal)

            
            
        
        
        
        
