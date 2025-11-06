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

        deal_info_match = matching_stmt(sd, article)

        if deal_info is None:
            deal  = create_new_deal(article)
            # Inserer le deal directement dans la base de données
            upsert
        
        deal = Deal(
            id=deal_info_match['id'],
            amount_by_source=deal_info_match['amount_by_source'].append(article.amount) if article.amount else deal_info_match['amount_by_source'],
            valuation_by_source=deal_info_match['valuation_by_source'].append(article.valuation) if article.valuation else deal_info_match['valuation_by_source'],
            revenue_by_source=deal_info_match['revenue_by_source'].append(article.revenue_ca) if article.revenue_ca else deal_info_match['revenue_by_source'],
            investors_by_source=deal_info_match['investors_by_source'].append(article.investors) if article.investors else deal_info_match['investors_by_source'],
            vendors_by_source=deal_info_match['vendors_by_source'].append(article.vendors) if article.vendors else deal_info_match['vendors_by_source'],
            advisors_by_source=deal_info_match['advisors_by_source'].append(article.advisors) if article.advisors else deal_info_match['advisors_by_source'],
            deal_date_by_source=deal_info_match['deal_date_by_source'].append(article.deal_date) if article.deal_date else deal_info_match['deal_date_by_source'],

        )

        
        


        with SessionDeals() as sd:
            try:
                for i, article in enumerate(batch, start=1):
                    deal = matching_stmt(sd, article)
                    if not deal:
                        new_deal = create_new_deal(article)
                        sd.add(new_deal)