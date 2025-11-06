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
    deals = []
    while True:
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
                    session.add(new_deal)
                    stats["created"] += 1
                
                
                

                