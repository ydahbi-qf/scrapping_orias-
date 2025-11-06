from app.schemas.deal import Deal as DealDTO
from typing import Optional, List, Dict, Tuple
from datetime import date
from app.db.session import SessionDeals
from app.service.article_repo import stream_articles
from app.service.matching import matching_stmt
from app.utils.utils_deal import create_new_deal
from app.service.aggreagtion import compute_agregation
from app.utils.utils_deals import add_article_value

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
                new_deal  =  DealDTO(
                                target_company=article.target_company,
                                deal_date_agg=article.deal_date,
                                deal_type_agg=article.deal_type,
                                sector_agg=article.sector,
                                investors_agg=article.investors,
                                vendors_agg=article.vendors,
                                advisors_agg=article.advisors,
                                revenue_agg=article.revenue_ca,
                                valuation_agg=article.valuation,
                                amount_agg=article.amount,
                                deal_type_by_source={article.source: article.deal_type} if article.deal_type else {},
                                revenue_ca_by_source={article.source: float(article.revenue_ca)} if article.revenue_ca else {},
                                valuation_by_source={article.source: float(article.valuation)} if article.valuation else {},
                                amount_by_source={article.source: float(article.amount)} if article.amount else {},
                                investors_by_source={article.source: article.investors} if article.investors else {},
                                vendors_by_source={article.source: article.vendors} if article.vendors else {},
                                advisors_by_source={article.source: article.advisors} if article.advisors else {},
                                deal_date_by_source={article.source: str(article.deal_date)} if article.deal_date else {},
                                sector_by_source={article.source: article.sector} if article.sector else {},
                                article_ids={article.source: article.id}
                            )
                
                deal = new_deal

            else : 
                update_deal = DealDTO(
                    target_company=info_deal_match.get("target_company"),
                    deal_type_by_source=add_article_value(info_deal_match.get("deal_type_by_source"), article, "deal_type"),
                    revenue_ca_by_source=add_article_value(info_deal_match.get("revenue_ca_by_source"), article, "revenue_ca"),
                    valuation_by_source=add_article_value(info_deal_match.get("valuation_by_source"), article, "valuation"),
                    amount_by_source=add_article_value(info_deal_match.get("amount_by_source"), article, "amount"),
                    investors_by_source=add_article_value(info_deal_match.get("investors_by_source"), article, "investors"),
                    vendors_by_source=add_article_value(info_deal_match.get("vendors_by_source"), article, "vendors"),
                    advisors_by_source=add_article_value(info_deal_match.get("advisors_by_source"), article, "advisors"),
                    deal_date_by_source=add_article_value(info_deal_match.get("deal_date_by_source"), article, "deal_date"),
                    sector_by_source=add_article_value(info_deal_match.get("sector_by_source"), article, "sector"),
                    article_ids=add_article_value(info_deal_match.get("article_ids"), article, "id"),
                    id=info_deal_match.get("id")

                )
                deal = compute_agregation(deal)
                deal = update_deal
            
            if deal:
                upsert_deal(sd,deal)

    finally:
    sd.close()
                

            

        
        
        
        
