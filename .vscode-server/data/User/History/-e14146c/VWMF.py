from app.utils.matching import matching_stmt

def process_one_article(article):
    deals_matched = matching_stmt(article)

    if deals_matched is None:
        
