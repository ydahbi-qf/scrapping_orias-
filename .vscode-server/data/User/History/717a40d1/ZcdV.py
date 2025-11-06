import logging
from typing import Optional, Tuple, Dict
from datetime import date
from src.db.session import SessionArticles, SessionDeals
from src.article_repo import get_articles 
from src.utils.utils_deals import create_new_deal,update_existing_deal
from src.matching import matching