from sqlalchemy.orm import Session
from app.schemas.deal import Deal


def insert_deal(session: Session, deal: Deal) -> None:

    session.add(deal)
    session.commit()
