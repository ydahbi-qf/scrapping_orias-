from app.schemas.deal import Deal as DealDTO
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
        batch = stream_article(cursor, batch_size)

        if not batch:
            logger.info("✅ Plus aucun article à traiter.")
            break
        sd = SessionDeals() 

        info_deal_match = matching_stmt(sd, article)

        if info_deal_match is None:
            new_deal  = create_new_deal(article)
            # Inserer le deal directement dans la base de données
            upsert_new_deal(deal)
        
        deal = DealDTO(**info_deal_match)
            
        
        
        
        



        
        


        with SessionDeals() as sd:
            try:
                for i, article in enumerate(batch, start=1):
                    deal = matching_stmt(sd, article)
                    if not deal:
                        new_deal = create_new_deal(article)
                        sd.add(new_deal)