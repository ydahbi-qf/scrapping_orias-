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

        for i, article in enumerate(batch, start=1):
            deal = None
            info_deal_match = matching_stmt(sd, article)

            if info_deal_match is None:
                new_deal  = create_new_deal(article)
                # Inserer le deal directement dans la base de données
                upsert_new_deal(deal)

            else : 
                deal = DealDTO (
                    id = info_deal_match['id'],
                    target_company = info_deal_match['target_company'],
                    deal_date_by_source = info_deal_match['deal_date_by_source'].update({article.source: str(article.deal_date)}) if article.deal_date else info_deal_match['deal_date_by_source'],
                    sector_by_source = info_deal_match['sector_by_source'].update({article.source: article.sector}) if article.sector else info_deal_match['sector_by_source'],
                    deal_type_by_source = info_deal_match['deal_type_by_source'].update({article.source: article.deal_type}) if article.deal_type else info_deal_match['deal_type_by_source'],
                    amount_by_source = info_deal_match['amount_by_source'].update({article.source: float(article.amount)}) if article.amount else info_deal_match['amount_by_source'],
                    valuation_by_source = info_deal_match['valuation_by_source'].update({article.source: float(article.valuation)}) if article.valuation else info_deal_match['valuation_by_source'],
                    revenue_by_source = info_deal_match['revenue_by_source'].update({article.source: float(article.revenue_ca)}) if article.revenue_ca else info_deal_match['revenue_by_source'],
                    investors_by_source = info_deal_match['investors_by_source'].update({article.source: article.investors}) if article.investors else info_deal_match['investors_by_source'],
                    vendors_by_source = info_deal_match['vendors_by_source'].update({article.source: article.vendors}) if article.vendors else info_deal_match['vendors_by_source'],
                    advisors_by_source = info_deal_match['advisors_by_source'].update({article.source: article.advisors}) if article.advisors else info_deal_match['advisors_by_source'],
                    article_ids = info_deal_match['article_ids'].update({article.source: article.id}
                )
            
        
        
        
        



        
        


        with SessionDeals() as sd:
            try:
                for i, article in enumerate(batch, start=1):
                    deal = matching_stmt(sd, article)
                    if not deal:
                        new_deal = create_new_deal(article)
                        sd.add(new_deal)