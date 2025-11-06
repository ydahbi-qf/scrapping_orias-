from app.utils.matching import matching_stmt
from app.models.articles import Article
from app.models.deals import Deal 
from sqlalchemy.orm import Session
from app.utils.utils_deal import create_new_deal, update_existing_deal

def process_one_article(session: Session ,article: Article):
    deals_matched = matching_stmt(session,article)

    if not deals_matched:
        return create_new_deal(article)

    if deals_matched:
        return update_existing_deal(deals_matched,article)


        


